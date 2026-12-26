"""End-to-end Playwright verification across desktop and mobile viewports against live FastAPI + Pellet."""

from playwright.sync_api import sync_playwright
from pathlib import Path
import json
import atexit
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request


def _ensure_server():
    env_url = os.environ.get("ZAKAT_URL")
    if env_url:
        return env_url.rstrip("/"), None
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()
    url = f"http://127.0.0.1:{port}"
    tmp_dir = tempfile.mkdtemp(prefix="mizan-be2e-")
    atexit.register(shutil.rmtree, tmp_dir, ignore_errors=True)
    env = dict(os.environ, ZAKAT_DB=str(Path(tmp_dir) / "be2e.sqlite3"))
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "zakat.api:APP", "--host", "127.0.0.1", "--port", str(port)],
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    deadline = time.time() + 30
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url + "/v1/health", timeout=2) as r:
                if r.status == 200:
                    return url, proc
        except Exception:
            time.sleep(0.3)
    proc.terminate()
    raise RuntimeError("FastAPI server failed to start for browser_e2e")


def check_stock_explanations(browser, base_url, target):
    for width, intent in [(1366, "TRADING"), (390, "UNKNOWN")]:
        page = browser.new_page(viewport={"width": width, "height": 860})
        page.set_default_timeout(90000)
        page.goto(base_url + "/#penilaian/MON")
        page.get_by_label("Tanggal penilaian (WIB)").fill("2026-12-15")
        page.get_by_label("Instrumen").select_option("SHARE")
        page.get_by_label("Nilai bagian yang dimiliki (Rp)").fill("100000000")
        page.get_by_label("Jumlah lembar").fill("150")
        page.get_by_label("Harga emas acuan saat penilaian (Rp/gram)").fill("1500000")
        page.get_by_label("Mulai dimiliki sejak tanggal").fill("2026-12-01")
        purpose = page.get_by_label("Tujuan surat berharga")
        profit = page.get_by_label("Laba bersih / dividen", exact=False)
        purpose.select_option("LONG_TERM")
        page.get_by_label("Sektor usaha emiten saham").select_option("TRADE")
        assert profit.count() == 0
        page.get_by_label("Sektor usaha emiten saham").select_option("INDUSTRY")
        assert profit.is_visible()
        purpose.select_option(intent)
        assert profit.count() == 0
        page.get_by_label("Emiten sudah menunaikan", exact=False).select_option("FALSE")
        with page.expect_response(lambda r: r.url.endswith("/v1/tasks/T3")) as pending:
            page.get_by_role("button", name="Jalankan penilaian").click()
        response = pending.value
        assert response.ok, response.text()
        result = response.json()
        page.locator("section.result").first.wait_for()
        text = page.locator("main").inner_text()
        if intent == "TRADING":
            assert all(x in text for x in ("Rp127.500.000", "Rp27.500.000", "78,43%", "14 hari", "belum genap"))
            assert not result["follow_up_questions"] and "saldo pernah turun" not in text
            page.get_by_text("Dasar keputusan dan rujukan", exact=True).first.click()
            assert page.locator("article.source:visible").count()
            page.get_by_text("Syarat yang diperiksa", exact=True).first.click()
            assert "Belum terpenuhi" in page.locator("section.result").inner_text()
        else:
            assert not result["assessments"][0]["category_policy_id"] and "Rp0" not in text
            assert "Apakah saham ini untuk jual beli atau investasi jangka panjang?" in text
            assert "laba bersih" not in text
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        (target / f"stock-{intent}.json").write_text(json.dumps(
            {"request": response.request.post_data_json, "result": result, "visible": text}, ensure_ascii=False, indent=1), encoding="utf-8")
        page.screenshot(path=target / f"stock-{intent}.jpg", full_page=True)
        page.close()


def check_income_form(browser, base_url, target):
    page = browser.new_page(viewport={"width": 1366, "height": 860})
    page.set_default_timeout(25000)
    page.goto(base_url + "/#penilaian/INC")
    confirmation = page.get_by_role("checkbox", name="Penilaian ini untuk Muslim dewasa")
    page.get_by_text("Konteks bawaan", exact=False).wait_for()
    assert not confirmation.count()

    assessment_date = page.get_by_label("Tanggal penilaian (WIB)")
    assert assessment_date.input_value() == page.evaluate('new Intl.DateTimeFormat("sv-SE",{timeZone:"Asia/Jakarta"}).format(new Date())')
    assessment_date.fill("2026-12-14")
    page.get_by_label("Jenis penerimaan").select_option("SALARY")
    page.get_by_label("Penerimaan bruto (Rp)").fill("10000000")
    page.get_by_label("Status penerimaan pada tanggal penilaian").select_option("RECEIVED")
    page.get_by_label("Tanggal diterima").fill("2026-12-14")
    page.get_by_text("Rincian lanjutan (penghasilan)").click()
    page.get_by_label("Semua penerimaan bulan ini sudah dicatat").select_option("TRUE")

    def evaluate():
        with page.expect_response(lambda response: response.url.endswith("/v1/tasks/T3"), timeout=90000) as pending:
            page.get_by_role("button", name="Jalankan penilaian").click()
        response = pending.value
        assert response.ok, response.text()
        return response.json()

    immediate = evaluate()
    page.get_by_text("Rp250.000", exact=True).first.wait_for()
    assert not any(i["code"] == "INCOME_PERIOD_REQUIRED" for i in immediate["issues"])
    assert immediate["assessments"][0]["calculations"][0]["raw_result"]["value"] == "250000.000"
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.screenshot(path=target / "1366-penghasilan-sk15-2026.jpg", full_page=True)

    # Now check period mismatch (missing receipt date on closed month) triggers actionable warning cleanly
    page.get_by_role("button", name="Ubah fakta").click()
    page.get_by_text("Rincian lanjutan (penghasilan)").click()
    page.get_by_label("Tanggal diterima").fill("2026-12-14")
    page.get_by_label("Bulan penerimaan yang dinilai").fill("2026-11")
    page.get_by_label("Semua penerimaan bulan ini sudah dicatat").select_option("")
    blocked = evaluate()
    page.get_by_text("Tanggal penerimaan harus termasuk interval periode yang dinilai.", exact=True).wait_for()
    assert not page.get_by_text("INCOME_LEDGER_SCOPE", exact=False).is_visible()
    assert not blocked["assessments"][0]["calculations"]
    page.get_by_role("button", name="Klasifikasi & Aset", exact=True).click()
    page.get_by_role("button", name="Lihat dasar klasifikasi").click()
    page.get_by_role("heading", name="Dasar klasifikasi", exact=True).wait_for()
    page.get_by_role("button", name="Hasil", exact=True).click()
    page.get_by_role("button", name="Perbaiki Bulan penerimaan yang dinilai", exact=False).first.click()
    page.get_by_label("Semua penerimaan bulan ini sudah dicatat").wait_for()
    (target / "penghasilan-periode.json").write_text(
        json.dumps({"immediate_2026_12_14": immediate, "blocked": blocked}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    page.close()


def check_livestock_form(browser, base_url, target):
    page = browser.new_page(viewport={"width": 1366, "height": 860})
    page.set_default_timeout(25000)
    page.goto(base_url + "/#penilaian/LIV")
    confirmation = page.get_by_role("checkbox", name="Penilaian ini untuk Muslim dewasa")
    subject = page.get_by_text("Kondisi khusus, anak atau perwalian", exact=True)
    advanced_box = page.get_by_text("Rincian lanjutan (peternakan)", exact=True)
    religion = page.get_by_label("Pemilik beragama Islam")
    age = page.get_by_label("Status pemilik")
    origin = page.get_by_label("Asal harta atau penerimaan")
    advanced_box.wait_for()
    assert not confirmation.count()
    assert not subject.count() and not religion.count() and not age.count()
    assert not origin.count()
    assert not page.get_by_label("Hak atas harta").is_visible()
    advanced_box.click()
    assert not origin.count()
    page.get_by_text("Mode akademik", exact=True).click()
    page.get_by_role("button", name="Klasifikasi harta", exact=True).click()
    page.get_by_role("button", name="Perhitungan zakat", exact=True).click()
    page.get_by_role("button", name="Isi contoh sintetis").click()

    def evaluate():
        with page.expect_response(lambda response: response.url.endswith("/v1/tasks/T3"), timeout=90000) as pending:
            page.get_by_role("button", name="Jalankan penilaian").click()
        response = pending.value
        assert response.ok, response.text()
        page.get_by_role("button", name="Ubah fakta").wait_for()
        return response.json()

    known = evaluate()
    calculation = known["assessments"][0]["calculations"][0]["raw_result"]
    assert calculation["value"] == "1" and calculation["unit"] == "HEAD"
    assert known["audit"]["raw"]["herds"][0]["source_facts"]["declared_lawfulness"] == "LAWFUL"

    # Keep backend/Pellet lawfulness UNKNOWN verification via API without exposing the redundant dropdown in public UI
    unknown_resp = page.request.post(
        base_url + "/v1/tasks/T3",
        data={
            "guided": {
                "date": "2026-12-14",
                "muslim": "TRUE",
                "age": "ADULT",
                "items": [
                    {
                        "module": "LIV",
                        "kind": "GOAT",
                        "husbandry": "PUBLIC_GRAZING",
                        "purpose": "BREEDING",
                        "amount": "40",
                        "held": "2025-01-01",
                        "continuous": "TRUE",
                        "owner": "OWN",
                        "lawful": "UNKNOWN",
                        "complete": "TRUE",
                    }
                ],
            }
        },
    )
    assert unknown_resp.ok, unknown_resp.text()
    unknown = unknown_resp.json()
    raw = unknown["audit"]["raw"]
    assert raw["subjects"][0]["muslim_status"] == "TRUE" and raw["subjects"][0]["age_role"] == "ADULT"
    assert raw["herds"][0]["source_facts"]["declared_lawfulness"] == "UNKNOWN"
    assessment = unknown["assessments"][0]
    assert assessment["decision_status"] == "UNDETERMINED" and not assessment["calculations"]
    (target / "peternakan-rincian.json").write_text(
        json.dumps({"known": known, "unknown": unknown}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    page.close()


def check_master_case_and_matrix(browser, base_url, target):
    for width in (1366, 390):
        page = browser.new_page(viewport={"width": width, "height": 860})
        page.set_default_timeout(25000)
        page.goto(base_url)
        page.get_by_role("button", name="Muat Studi Kasus Utama").first.click()
        page.get_by_role("heading", name="Susun portofolio harta Anda.").wait_for()
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), f"overflow at {width} form"
        with page.expect_response(lambda r: r.url.endswith("/v1/tasks/T3"), timeout=90000) as pending:
            page.get_by_role("button", name="Jalankan penilaian").click()
        res_t3 = pending.value.json()
        page.get_by_text("Ringkasan keputusan menyeluruh", exact=True).wait_for()
        page.get_by_text("Yang perlu diperiksa", exact=True).first.wait_for()
        page.get_by_text("Hubungan & interaksi antarharta", exact=True).wait_for()
        page.get_by_text("Rp250.000", exact=True).first.wait_for()
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), f"overflow at {width} master result"
        page.screenshot(path=target / f"{width}-master-hasil.jpg", full_page=True)

        if width == 1366:
            page.get_by_role("button", name="Klasifikasi & Aset", exact=True).click()
            page.get_by_role("heading", name="Klasifikasi entri & konsekuensi perhitungan (T1)").wait_for()
            page.get_by_role("button", name="Hasil", exact=True).click()

            page.get_by_role("button", name="Bagaimana jika kondisi saya berubah?").click()
            page.get_by_role("button", name="Simulasikan bonus sudah diterima").click()
            with page.expect_response(lambda r: r.url.endswith("/v1/tasks/T4"), timeout=240000) as pending_t4:
                page.get_by_role("button", name="Jalankan penilaian").click()
            res_t4 = pending_t4.value.json()
            assert any(c.get("comparable") and (c.get("delta") or {}).get("value") == "750000.000" for c in res_t4["comparisons"])
            page.get_by_text("Selisih Rp750.000", exact=True).wait_for()
            page.get_by_role("button", name="Alternatif", exact=True).click()
            page.get_by_text("Rp1.000.000", exact=True).first.wait_for()
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            page.screenshot(path=target / "1366-master-t4.jpg", full_page=True)

            page.goto(base_url + "/#referensi")
            page.get_by_role("button", name="Matriks kompetensi", exact=False).click()
            page.get_by_text("Emas, Perak", exact=False).first.click()
            page.get_by_text("CQ-MET-01", exact=False).first.wait_for()
            (target / "master-case-browser.json").write_text(
                json.dumps({"t3": res_t3, "t4": res_t4}, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        page.close()


def _launch_browser(pw):
    try:
        return pw.chromium.launch()
    except Exception:
        for ch in ("chrome", "msedge"):
            try:
                return pw.chromium.launch(channel=ch)
            except Exception:
                continue
        raise


def run():
    target = Path("evaluation/browser-replay")
    target.mkdir(exist_ok=True)
    base_url, proc = _ensure_server()
    try:
        with sync_playwright() as pw:
            b = _launch_browser(pw)
            version = b.version
            for width in [1366, 390]:
                page = b.new_page(viewport={"width": width, "height": 860})
                page.set_default_timeout(120000)
                page.goto(base_url)

                def pic(k):
                    page.evaluate("document.fonts.ready")
                    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), f"overflow on {width}-{k}"
                    page.screenshot(path=target / f"{width}-{k}.jpg", full_page=True)

                def click(name):
                    page.get_by_role("button", name=name).click()

                page.get_by_text("Pilih jenis zakat").wait_for()
                pic("beranda")
                click("Pertanian Panen")
                click("Isi contoh sintetis")
                click("Jalankan penilaian")
                page.get_by_text("65,3 kg gabah", exact=True).first.wait_for()
                pic("hasil")
                click("Penalaran")
                page.get_by_text("SW_R035", exact=True).first.wait_for()
                click("Fakta & mesin")
                page.get_by_text("Eksekusi Pellet").wait_for()
                click("Ubah fakta")
                page.get_by_text("Mode akademik", exact=True).click()
                click("Perbandingan skenario")
                click("Salin dan ubah")
                page.get_by_label("Porsi hasil panen").fill("652")
                click("Jalankan penilaian")
                page.get_by_text("Selisih -65,3 kg gabah").first.wait_for()
                click("Alternatif")
                page.get_by_text("0 kg gabah", exact=True).first.wait_for()
                pic("skenario")
                page.close()
            check_stock_explanations(b, base_url, target)
            check_livestock_form(b, base_url, target)
            check_income_form(b, base_url, target)
            check_master_case_and_matrix(b, base_url, target)
            b.close()
        (target / "report.json").write_text(
            json.dumps(
                {
                    "status": "PASS",
                    "browser": "Chromium",
                    "version": version,
                    "widths": [1366, 390],
                    "checks": [
                        "Saham trading 78,43% dan 14 hari, tujuan belum diketahui tanpa asumsi trading",
                        "beranda dual entry points (menyeluruh + langsung)",
                        "65.3 kg gabah + SW_R035 + audit Pellet + T4 delta -65.3 kg",
                        "tanpa horizontal overflow pada 1366 dan 390",
                        "default konteks Muslim dewasa + override menjadi UNKNOWN -> UNDETERMINED",
                        "penghasilan SK 15/2026 tanggal 2026-12-14 langsung Rp250.000",
                        "bulan tertutup belum lengkap menampilkan peringatan terarah & tombol perbaikan",
                        "Studi Kasus Utama 8 entri -> hasil parsial Rp250.000 + follow-up + relasi + counterfactual bonus -> Rp1.000.000 (selisih Rp750.000)",
                        "inspektor Matriks Kompetensi (CQ-MET-01) pada halaman Referensi",
                    ],
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        print("PASS browser desktop + mobile viewport, T3/T4, Master Case, SK 15/2026, livestock, and matrix")
    finally:
        if proc is not None:
            proc.terminate()
            proc.wait(timeout=10)


if __name__ == "__main__":
    run()
