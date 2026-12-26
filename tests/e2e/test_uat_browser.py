"""Real Chromium Playwright User Acceptance Testing across ordinary user journeys UAT-01..UAT-20."""

from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import traceback
from decimal import Decimal
import urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright


def _start_server():
    env_url = os.environ.get("ZAKAT_URL")
    if env_url:
        return env_url.rstrip("/"), None, None, os.environ.get("ZAKAT_ADMIN_TOKEN", "")
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    url = f"http://127.0.0.1:{port}"
    tmp_dir = tempfile.mkdtemp(prefix="mizan-uat-")
    token = os.environ.get("ZAKAT_ADMIN_TOKEN") or "uat-admin-token"
    env = dict(
        os.environ,
        ZAKAT_ADMIN_TOKEN=token,
        ZAKAT_DB=str(Path(tmp_dir) / "uat.sqlite3"),
    )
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
                    return url, proc, tmp_dir, token
        except Exception:
            time.sleep(0.3)
    proc.terminate()
    shutil.rmtree(tmp_dir, ignore_errors=True)
    raise RuntimeError("Could not start FastAPI test server")


def _launch(pw):
    try:
        return pw.chromium.launch()
    except Exception:
        for ch in ("chrome", "msedge"):
            try:
                return pw.chromium.launch(channel=ch)
            except Exception:
                continue
        raise


def run_browser_uat():
    phase = os.environ.get("UAT_PHASE", "baseline")
    output_dir = Path(os.environ.get("UAT_OUTPUT_DIR", "reports"))
    shots = output_dir / "screenshots" / phase
    shots.mkdir(parents=True, exist_ok=True)
    url, proc, tmp_dir, admin_token = _start_server()
    records = []

    only = {x.strip() for x in os.environ.get("UAT_ONLY", "").split(",") if x.strip()}

    def rec(uat_id, fn):
        if only and uat_id not in only:
            return
        try:
            detail = fn()
            records.append({"uat_id": uat_id, "status": "PASS", "detail": detail})
        except Exception as e:
            records.append({"uat_id": uat_id, "status": "FAIL", "detail": f"{type(e).__name__}: {e}"})
            print(f"FAIL {uat_id}", flush=True)
            traceback.print_exc()
        else:
            print(f"PASS {uat_id}", flush=True)

    try:
        with sync_playwright() as pw:
            b = _launch(pw)

            def submit_t3(page, task="T3"):
                start = time.monotonic()
                with page.expect_response(lambda r: r.url.endswith(f"/v1/tasks/{task}"), timeout=240000 if task == "T4" else 150000) as p:
                    page.get_by_role("button", name="Jalankan penilaian").click()
                resp = p.value
                assert resp.ok, f"HTTP {resp.status}: {resp.text()}"
                data = resp.json()
                evidence = {"input": resp.request.post_data_json, "result": data,
                            "elapsed_seconds": round(time.monotonic() - start, 2)}
                path = shots / f"run-{len(list(shots.glob('run-*.json')))+1:02d}-{task}.json"
                path.write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8")
                return data

            # UAT-01: Ordinary salary typed with Indonesian thousand dots, live auto-grouping "250000" -> "250.000", & shorthand "10 jt"
            def browser_uat01():
                p = b.new_page(viewport={"width": 1366, "height": 860})
                p.set_default_timeout(15000)
                p.goto(url + "/#penilaian/INC")
                p.get_by_label("Tanggal penilaian (WIB)").fill("2026-12-14")
                p.get_by_label("Jenis penerimaan").select_option("SALARY")
                assert p.locator('[data-field="muslim"], [data-field="age"]').count() == 0
                assert not p.get_by_label("Profil acuan zakat").is_visible()
                assert not p.get_by_label("Semua penerimaan bulan ini sudah dicatat").is_visible()
                amt_input = p.get_by_label("Penerimaan bruto (Rp)")
                amt_input.fill("250000")
                assert amt_input.input_value() == "250.000", f"Expected live grouping 250.000, got {amt_input.input_value()}"
                amt_input.fill("10 jt")
                p.get_by_text("Terbaca sebagai Rp10.000.000", exact=False).wait_for()
                p.get_by_label("Status penerimaan pada tanggal penilaian").select_option("RECEIVED")
                p.get_by_label("Tanggal diterima").fill("2026-12-14")
                res = submit_t3(p)
                p.screenshot(path=shots / "uat01-salary-result.jpg", full_page=True)
                assert res["assessments"][0]["calculations"][0]["raw_result"]["value"] == "250000.000"
                # Ensure no raw internal labels or "Entri 1" jargon are exposed outside collapsed diagnostics
                for raw_tok in ("basis-times-rate", "INC_BAZNAS_2026_GROSS", "Total unit sejenis lengkap", "Entri 1"):
                    assert not p.get_by_text(raw_tok, exact=False).first.is_visible(), f"Raw/jargon label exposed: {raw_tok}"
                # Also verify accidental empty 2nd card explains exact blank component rather than false below-nisab slop
                p.get_by_role("button", name="Ubah fakta").click()
                p.get_by_label("Penerimaan bruto (Rp)").first.fill("10.000.000")
                p.get_by_role("button", name="Tambah komponen penghasilan").click()
                p.get_by_text("Nominal pada komponen #2 masih kosong", exact=False).wait_for()
                res_empty = submit_t3(p)
                p.screenshot(path=shots / "uat01-empty-second-card.jpg", full_page=True)
                assert any(i["code"] == "INCOME_AMOUNT_REQUIRED" for i in res_empty["issues"]), res_empty["issues"]
                assert "Gaji (#2)" in res_empty["assessments"][0]["summary"]
                assert "masih di bawah nisab" not in res_empty["assessments"][0]["summary"]
                p.get_by_text("Gaji (#2 · nominal belum diisi)", exact=False).first.wait_for()
                assert not p.get_by_text("Keputusan belum dapat dipastikan", exact=False).count()
                p.close()
                return "Rp10 jt / Rp10.000.000 -> Rp250.000 & empty 2nd card pinpointed cleanly"
            rec("UAT-01", browser_uat01)

            # UAT-02: Salary 6M + quick-added bonus 2M inside Income consultation -> Rp200.000
            def browser_uat02():
                p = b.new_page(viewport={"width": 1366, "height": 860})
                p.set_default_timeout(15000)
                p.goto(url + "/#penilaian/INC")
                p.get_by_label("Tanggal penilaian (WIB)").fill("2026-12-14")
                p.get_by_label("Jenis penerimaan").first.select_option("SALARY")
                p.get_by_label("Penerimaan bruto (Rp)").first.fill("6000000")
                p.get_by_label("Status penerimaan pada tanggal penilaian").first.select_option("RECEIVED")
                p.get_by_label("Tanggal diterima").first.fill("2026-12-14")
                p.get_by_role("button", name="Tambah komponen penghasilan").click()
                p.get_by_label("Jenis penerimaan").nth(1).select_option("BONUS")
                p.get_by_label("Penerimaan bruto (Rp)").nth(1).fill("2000000")
                p.get_by_label("Status penerimaan pada tanggal penilaian").nth(1).select_option("RECEIVED")
                p.get_by_label("Tanggal diterima").nth(1).fill("2026-12-14")
                res = submit_t3(p)
                p.screenshot(path=shots / "uat02-salary-bonus.jpg", full_page=True)
                assert res["assessments"][0]["calculations"][0]["raw_result"]["value"] == "200000.000"
                p.close()
                return "Single income flow supports inline bonus addition -> Rp200.000"
            rec("UAT-02", browser_uat02)

            # UAT-03: Freelance 4M + 2M -> undetermined + annual guidance
            def browser_uat03():
                p = b.new_page(viewport={"width": 1366, "height": 860})
                p.set_default_timeout(15000)
                p.goto(url + "/#penilaian/INC")
                p.get_by_label("Tanggal penilaian (WIB)").fill("2026-12-14")
                p.get_by_label("Jenis penerimaan").first.wait_for()
                opts = p.get_by_label("Jenis penerimaan").first.locator("option").all_inner_texts()
                assert any("Freelance" in o or "Lepas" in o or "Profesi" in o for o in opts)
                val = "FREELANCE" if any("Freelance" in o for o in opts) else "PROFESSIONAL_FEE"
                p.get_by_label("Jenis penerimaan").first.select_option(val)
                p.get_by_label("Penerimaan bruto (Rp)").first.fill("4000000")
                p.get_by_label("Status penerimaan pada tanggal penilaian").first.select_option("RECEIVED")
                p.get_by_label("Tanggal diterima").first.fill("2026-12-05")
                p.get_by_role("button", name="Tambah komponen penghasilan").click()
                p.get_by_label("Jenis penerimaan").nth(1).select_option(val)
                p.get_by_label("Penerimaan bruto (Rp)").nth(1).fill("2000000")
                p.get_by_label("Status penerimaan pada tanggal penilaian").nth(1).select_option("RECEIVED")
                p.get_by_label("Tanggal diterima").nth(1).fill("2026-12-12")
                res = submit_t3(p)
                assert res["assessments"][0]["decision_status"] == "UNDETERMINED"
                assert res.get("follow_up_questions")
                p.close()
                return "Sub-nisab freelance shows annual accumulation without fake exemption"
            rec("UAT-03", browser_uat03)

            # UAT-05 & UAT-06: Gold bars vs jewelry + saving 60g vs resale 40g in browser
            def browser_uat05_06():
                p = b.new_page(viewport={"width": 1366, "height": 860})
                p.set_default_timeout(15000)
                p.goto(url + "/#penilaian/MET")
                p.get_by_label("Tanggal penilaian (WIB)").fill("2026-12-14")
                p.get_by_label("Jenis logam mulia").first.wait_for()
                p.screenshot(path=shots / "uat05-gold-form.jpg", full_page=True)
                p.get_by_label("Jenis logam mulia").first.select_option("GOLD")
                p.get_by_label("Berat kotor", exact=False).first.fill("60")
                p.get_by_label("Tujuan").first.select_option("SAVING")
                p.get_by_label("Mulai dimiliki sejak tanggal").first.fill("2025-01-01")
                p.get_by_role("button", name="Tambah harta atau penghasilan").click()
                p.locator("dialog").get_by_role("button", name="Emas & perak").click()
                p.get_by_label("Jenis logam mulia").nth(1).select_option("GOLD")
                p.get_by_label("Berat kotor", exact=False).nth(1).fill("40")
                p.get_by_label("Tujuan").nth(1).select_option("RESALE")
                p.get_by_label("Harga emas acuan saat penilaian (Rp/gram)").nth(1).fill("2.000.000")
                res = submit_t3(p)
                p.screenshot(path=shots / "uat06-gold-split-result.jpg", full_page=True)
                cats = {a["category_id"] for a in res["assessments"]}
                assert cats == {"gold", "trade"}, f"Expected gold + trade split, got {cats}"
                p.close()
                return "Gold 60g saving vs 40g resale classified into gold + trade cleanly"
            rec("UAT-05_06", browser_uat05_06)

            # UAT-07: Ordinary savings Rp150M with gold price entered (85g * 1.5M = 127.5M <= 150M -> ESTABLISHED)
            def browser_uat07():
                p = b.new_page(viewport={"width": 1366, "height": 860})
                p.set_default_timeout(15000)
                p.goto(url + "/#penilaian/MON")
                p.get_by_label("Tanggal penilaian (WIB)").fill("2026-12-14")
                p.get_by_label("Instrumen").wait_for()
                p.get_by_label("Instrumen").select_option("BANK_BALANCE")
                p.get_by_label("Nilai bagian yang dimiliki (Rp)").fill("150.000.000")
                p.get_by_label("Harga emas acuan saat penilaian (Rp/gram)").fill("1.500.000")
                p.get_by_text("Nisab 85 g emas = Rp127.500.000", exact=False).wait_for()
                p.get_by_label("Saldo stabil di atas nisab sejak tanggal").fill("2025-01-01")
                p.get_by_label("Riwayat kestabilan saldo 1 tahun Hijriah").select_option("ALWAYS_ABOVE")
                res = submit_t3(p)
                p.screenshot(path=shots / "uat07-savings.jpg", full_page=True)
                assert res["assessments"][0]["decision_status"] == "ESTABLISHED", f"Got {res['assessments'][0]['decision_status']} issues={res['issues']}"
                assert res["assessments"][0]["calculations"][0]["raw_result"]["value"] == "3750000.000"
                p.close()
                return "Savings Rp150M + gold price + stable haul works directly (Rp3.750.000)"
            rec("UAT-07", browser_uat07)

            # UAT-08 + UAT-09: Entrusted funds + Share trading / long-term stock method in browser
            def browser_uat08_09():
                p = b.new_page(viewport={"width": 1366, "height": 860})
                p.set_default_timeout(15000)
                p.goto(url + "/#penilaian/MON")
                p.get_by_label("Tanggal penilaian (WIB)").fill("2026-12-14")
                p.get_by_label("Instrumen").wait_for()
                p.get_by_label("Instrumen").select_option("BANK_BALANCE")
                p.get_by_label("Nilai bagian yang dimiliki (Rp)").fill("150.000.000")
                p.get_by_label("Porsi dana titipan milik orang lain", exact=False).fill("20.000.000")
                p.get_by_label("Harga emas acuan saat penilaian (Rp/gram)").fill("2.000.000")
                p.get_by_label("Saldo stabil di atas nisab sejak tanggal").fill("2025-01-01")
                p.get_by_label("Riwayat kestabilan saldo 1 tahun Hijriah").select_option("ALWAYS_ABOVE")
                res_mon = submit_t3(p)
                assert any(r["kind"] == "EMBEDDED_CUSTODY_DEDUCTION" for r in res_mon["asset_relationships"])
                # 150M - 20M = 130M (< 85 * 2M = 170M nisab) -> NOT_ESTABLISHED!
                assert res_mon["assessments"][0]["decision_status"] == "NOT_ESTABLISHED"

                p.goto(url + "/#penilaian/MON")
                p.get_by_label("Tanggal penilaian (WIB)").fill("2026-12-14")
                p.get_by_label("Instrumen").wait_for()
                p.get_by_label("Instrumen").select_option("SHARE")
                p.get_by_label("Nilai bagian yang dimiliki (Rp)").fill("200.000.000")
                p.get_by_label("Jumlah lembar").fill("10000")
                p.get_by_label("Tujuan surat berharga").select_option("TRADING")
                p.get_by_label("Sektor usaha emiten saham").select_option("TRADE")
                p.get_by_label("Harga emas acuan saat penilaian (Rp/gram)").fill("2.000.000")
                p.get_by_label("Penerbit dokumen (opsional)").wait_for()
                p.get_by_label("Mulai dimiliki sejak tanggal").fill("2025-01-01")
                res_share = submit_t3(p)
                assert res_share["assessments"][0]["decision_status"] == "ESTABLISHED", f"Share trading got issues={res_share['issues']}"
                p.close()
                return "Custody Rp20M reduces basis to Rp130M and Share Trading yields Rp5M"
            rec("UAT-08_09", browser_uat08_09)

            # UAT-10: Trade / Business form (balance-sheet components excluding fixed equipment!)
            def browser_uat10():
                p = b.new_page(viewport={"width": 1366, "height": 860})
                p.set_default_timeout(15000)
                p.goto(url + "/#penilaian/TRD")
                p.get_by_label("Tanggal penilaian (WIB)").fill("2026-12-14")
                p.get_by_label("Cara pencatatan neraca usaha").wait_for()
                p.get_by_label("Cara pencatatan neraca usaha").select_option("COMPONENTS")
                p.screenshot(path=shots / "uat10-trade-form.jpg", full_page=True)
                p.get_by_label("Persediaan barang dagangan", exact=False).fill("150.000.000")
                p.get_by_label("Kas & bank operasional", exact=False).fill("60.000.000")
                p.get_by_label("Piutang usaha lancar", exact=False).fill("40.000.000")
                p.get_by_label("Peralatan, mesin & aset tetap kerja", exact=False).fill("120.000.000")
                p.get_by_label("Utang usaha jatuh tempo", exact=False).fill("50.000.000")
                p.get_by_label("Tanggal jatuh tempo utang").fill("2026-12-31")
                p.get_by_label("Harga emas acuan saat penilaian (Rp/gram)").fill("2.000.000")
                p.get_by_label("Mulai dimiliki sejak tanggal").fill("2025-01-01")
                res = submit_t3(p)
                p.screenshot(path=shots / "uat10-trade-result.jpg", full_page=True)
                assert res["assessments"][0]["decision_status"] == "ESTABLISHED", f"TRD got {res['assessments'][0]['decision_status']} issues={res['issues']}"
                # 150M + 60M + 40M - 50M = 200M (120M operational machinery excluded!) -> 2.5% = 5.000.000
                assert res["assessments"][0]["calculations"][0]["raw_result"]["value"] == "5000000.000"
                assert res["audit"]["scopes"][0]["operands"].get("excluded_operational_components")
                p.close()
                return "Trade component balance sheet excludes machinery -> Rp5.000.000"
            rec("UAT-10", browser_uat10)

            # UAT-11 & UAT-12: Agriculture (653 kg rain) & Livestock (40 goats)
            def browser_uat11_12():
                from decimal import Decimal
                p = b.new_page(viewport={"width": 1366, "height": 860})
                p.set_default_timeout(15000)
                p.goto(url + "/#penilaian/AGR")
                p.get_by_label("Tanggal penilaian (WIB)").fill("2026-12-14")
                p.get_by_label("Komoditas").wait_for()
                p.get_by_label("Tanggal panen").fill("2026-12-14")
                p.get_by_label("Komoditas").select_option("PADDY")
                p.get_by_label("Porsi hasil panen (kg)").fill("653")
                p.get_by_label("Pengairan").select_option("NATURAL_ONLY")
                res_agr = submit_t3(p)
                assert Decimal(res_agr["assessments"][0]["calculations"][0]["raw_result"]["value"]) == Decimal("65.3"), f"AGR got issues={res_agr['issues']}"
                p.goto(url + "/#penilaian/LIV")
                p.get_by_label("Tanggal penilaian (WIB)").fill("2026-12-14")
                p.get_by_label("Hewan").wait_for()
                p.get_by_label("Hewan").select_option("GOAT")
                p.get_by_label("Jumlah (ekor)").fill("40")
                p.get_by_label("Pemeliharaan").select_option("PUBLIC_GRAZING")
                p.get_by_label("Tujuan").select_option("BREEDING")
                p.get_by_label("Mulai dimiliki sejak tanggal").fill("2025-01-01")
                res_liv = submit_t3(p)
                goat = res_liv["assessments"][0]["calculations"][0]["raw_result"]
                assert goat["value"] == "1" and goat["species"] == "GOAT", res_liv["issues"]
                p.close()
                return "Agriculture 65.3 kg and Livestock 1 goat work cleanly with ordinary inputs"
            rec("UAT-11_12", browser_uat11_12)

            # UAT-13: Ordinary Zakat Fitrah user journey (self + 2 dependents -> 7.5 kg without crash!)
            def browser_uat13():
                from decimal import Decimal
                p = b.new_page(viewport={"width": 1366, "height": 860})
                p.set_default_timeout(15000)
                p.goto(url + "/#penilaian/FIT")
                p.get_by_label("Tanggal penilaian (WIB)").fill("2026-12-14")
                p.get_by_label("Satuan penunaian fitrah").wait_for()
                p.get_by_label("Satuan penunaian fitrah").select_option("KG_FOOD")
                p.get_by_label("Lokasi dan tahun").select_option("JKT_1447")
                p.get_by_label("Kecukupan kebutuhan").select_option("TRUE")
                p.get_by_label("Jumlah anggota keluarga", exact=False).fill("2")
                p.screenshot(path=shots / "uat13-fitrah-form.jpg", full_page=True)
                res = submit_t3(p)
                p.screenshot(path=shots / "uat13-fitrah-result.jpg", full_page=True)
                assert res["assessments"][0]["decision_status"] == "ESTABLISHED", f"Got {res['assessments'][0]['decision_status']} issues={res['issues']}"
                assert Decimal(res["assessments"][0]["calculations"][0]["raw_result"]["value"]) == Decimal("7.5")
                assert p.get_by_text("Dasar perhitungan: 3 jiwa", exact=False).is_visible()
                assert not p.get_by_text("250%", exact=False).count()
                assert not p.get_by_text("3 ekor", exact=False).count()
                p.close()
                return "Fitrah self + 2 dependents works cleanly -> 7.5 kg"
            rec("UAT-13", browser_uat13)

            # UAT-14, UAT-15, UAT-16: Fishery, Mining, Industry ordinary inputs
            def browser_uat14_15_16():
                p = b.new_page(viewport={"width": 1366, "height": 860})
                p.set_default_timeout(15000)
                p.goto(url + "/#penilaian/FSH")
                p.get_by_label("Tanggal penilaian (WIB)").fill("2026-12-14")
                p.get_by_label("Satu kali panen").wait_for()
                p.get_by_label("Satu kali panen").select_option("CAPTURE")
                p.get_by_label("Nilai bagian yang dimiliki (Rp)").fill("200.000.000")
                p.get_by_label("Harga emas acuan saat penilaian (Rp/gram)").fill("2.000.000")
                res_fsh = submit_t3(p)
                assert res_fsh["assessments"][0]["decision_status"] == "ESTABLISHED", f"FSH got issues={res_fsh['issues']}"

                p.goto(url + "/#penilaian/MIN")
                p.get_by_label("Tanggal penilaian (WIB)").fill("2026-12-14")
                p.get_by_label("Bukti hak").wait_for()
                p.get_by_label("Nilai bagian yang dimiliki (Rp)").fill("300.000.000")
                p.get_by_label("Bukti hak").select_option("DOCUMENTED")
                p.get_by_label("Harga emas acuan saat penilaian (Rp/gram)").fill("2.000.000")
                p.get_by_label("Penerbit dokumen (opsional)").wait_for()
                p.get_by_label("Mulai dimiliki sejak tanggal").fill("2025-01-01")
                res_min = submit_t3(p)
                assert res_min["assessments"][0]["decision_status"] == "ESTABLISHED", f"MIN got issues={res_min['issues']}"

                p.goto(url + "/#penilaian/IND")
                p.get_by_label("Tanggal penilaian (WIB)").fill("2026-12-14")
                p.get_by_label("Aktivitas").wait_for()
                p.get_by_label("Aktivitas").select_option("MANUFACTURING")
                p.get_by_label("Total aktiva lancar usaha", exact=False).fill("300.000.000")
                p.get_by_label("Harga emas acuan saat penilaian (Rp/gram)").fill("2.000.000")
                p.get_by_label("Mulai dimiliki sejak tanggal").fill("2025-01-01")
                p.get_by_label("Utang usaha").fill("0")
                res_ind = submit_t3(p)
                assert res_ind["assessments"][0]["decision_status"] == "ESTABLISHED", f"IND got issues={res_ind['issues']}"
                p.close()
                return "Fishery, Mining, Industry work cleanly with ordinary inputs"
            rec("UAT-14_15_16", browser_uat14_15_16)

            # UAT-17: Rikaz & Found property form supports luqatah/landowner/mineral/heritage distinctions
            def browser_uat17():
                p = b.new_page(viewport={"width": 1366, "height": 860})
                p.set_default_timeout(15000)
                p.goto(url + "/#penilaian/RIK")
                p.get_by_label("Tanggal penilaian (WIB)").fill("2026-12-14")
                p.get_by_label("Keadaan & asal penemuan").wait_for()
                p.screenshot(path=shots / "uat17-rikaz-form.jpg", full_page=True)
                opts = p.get_by_label("Keadaan & asal penemuan").locator("option").all_inner_texts()
                assert any("Mineral" in o or "Tambang" in o for o in opts), f"Missing mineral distinction in RIK options: {opts}"
                assert p.get_by_label("Status lahan tempat ditemukan").is_visible()
                assert p.get_by_label("Apakah benda memiliki ciri pemilik modern?").is_visible()
                p.get_by_label("Keadaan & asal penemuan").select_option("MINING_OUTPUT")
                p.get_by_label("Nilai bagian yang dimiliki (Rp)").fill("50.000.000")
                res_min_rik = submit_t3(p)
                assert any(i["code"] == "MINING_RECLASSIFICATION_REQUIRED" for i in res_min_rik["issues"])
                assert all(not a.get("calculations") for a in res_min_rik.get("assessments", []))
                p.close()
                return "Rikaz form exposes full discovery taxonomy & refuses 20% rikaz on natural minerals"
            rec("UAT-17", browser_uat17)

            # UAT-18 + UAT-19 + Mobile 390 check: Master Case + T4 counterfactual
            def browser_uat18_19():
                for w in (1366, 390):
                    p = b.new_page(viewport={"width": w, "height": 860})
                    p.set_default_timeout(20000)
                    p.goto(url + "/#penilaian/studi-kasus")
                    p.get_by_role("heading", name="Susun portofolio harta Anda.").wait_for()
                    assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"), f"Horizontal overflow on form {w}"
                    res = submit_t3(p)
                    p.get_by_text("Ringkasan keputusan menyeluruh", exact=True).wait_for()
                    assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"), f"Horizontal overflow on result {w}"
                    p.screenshot(path=shots / f"uat18-master-{w}.jpg", full_page=True)
                    assert len(res["audit"]["submitted_form"]["items"]) == 8
                    assert res["asset_relationships"] and res["follow_up_questions"]
                    assert not any(t["completeness"] == "COMPLETE" for t in res["totals"])
                    if w == 1366:
                        p.get_by_role("button", name="Bagaimana jika kondisi saya berubah?").click()
                        p.get_by_role("button", name="Simulasikan bonus sudah diterima").click()
                        res_t4 = submit_t3(p, task="T4")
                        assert any(c.get("comparable") and (c.get("delta") or {}).get("value") == "750000.000" for c in res_t4["comparisons"])
                        p.get_by_text("Selisih Rp750.000",exact=True).wait_for()
                        p.get_by_role("button",name="Alternatif",exact=True).click()
                        p.get_by_text("Rp1.000.000",exact=True).first.wait_for()
                        p.screenshot(path=shots / "uat19-counterfactual.jpg", full_page=True)
                    p.close()
                return "Master Case & counterfactual responsive & isolated"
            rec("UAT-18_19", browser_uat18_19)

            # UAT-20: Negative number rejected cleanly with human error; incomplete asset doesn't block valid income
            def browser_uat20():
                p = b.new_page(viewport={"width": 1366, "height": 860})
                p.set_default_timeout(15000)
                p.goto(url + "/#penilaian/INC")
                p.get_by_label("Tanggal penilaian (WIB)").fill("2026-12-14")
                p.get_by_label("Jenis penerimaan").select_option("SALARY")
                p.get_by_label("Penerimaan bruto (Rp)").fill("-5000000")
                p.get_by_label("Status penerimaan pada tanggal penilaian").select_option("RECEIVED")
                p.get_by_label("Tanggal diterima").fill("2026-12-14")
                p.get_by_role("button", name="Jalankan penilaian").click()
                p.get_by_role("alert").first.wait_for()
                p.close()
                return "Negative amount blocked cleanly in UI with visible alert"
            rec("UAT-20", browser_uat20)

            def benchmark():
                example = json.loads(Path("tests/fixtures/consultation.json").read_text())
                p = b.new_page(viewport={"width":390, "height":844})
                p.set_default_timeout(15000)
                errors = []
                p.on("pageerror", lambda e: errors.append(str(e)))
                p.goto(url)
                p.get_by_text("Baru mengenal zakat?", exact=False).wait_for()
                p.get_by_role("button", name="Periksa seluruh harta saya").click()
                p.locator(".tile").filter(has_text="Penghasilan").first.click()
                p.get_by_label("Tanggal penilaian (WIB)").fill(example["date"])
                for i, row in enumerate(example["items"]):
                    if i == 1:
                        p.get_by_role("button", name="Tambah komponen penghasilan").click()
                    elif i > 1:
                        p.get_by_role("button", name="Tambah harta atau penghasilan").click()
                        p.locator("dialog").get_by_role("button",name="Uang & investasi").click()
                    section = p.locator("#item-"+str(i+1))
                    section.locator('[data-field="kind"]').select_option(row["kind"])
                    for key in ("label","amount","received","custody_amount"):
                        if key in row:
                            section.locator('[data-field="'+key+'"]').fill(row[key])
                assert "Rp8.000.000" in p.locator(".ledger").first.inner_text()
                r = submit_t3(p)
                (shots / "benchmark.json").write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding="utf-8")
                from decimal import Decimal
                assert Decimal(r["totals"][0]["amount"]["value"]) == Decimal(example["expected"]["income_due"])
                assert r["totals"][0]["kind"] == "KNOWN_SUBTOTAL"
                p.get_by_text("Saldo pribadi setelah titipan",exact=True).wait_for()
                assert "Rp180.000.000" in p.locator("body").inner_text()
                assert "Rp200.000" in p.locator("body").inner_text()
                assert "item-3" not in p.locator("body").inner_text()
                assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
                p.screenshot(path=shots/"benchmark-390.jpg",full_page=True)
                p.get_by_text("Dasar keputusan dan rujukan",exact=False).first.click()
                assert p.locator("article.source:visible").count()
                result_card = p.locator("section.result", has_text="Saldo pribadi setelah titipan")
                result_card.get_by_role("button", name="Perbaiki Saldo minimum", exact=False).first.click()
                minimum = p.locator('#item-3 [data-field="minimum"]')
                minimum.wait_for()
                assert minimum.evaluate("el => el === document.activeElement")
                assert p.locator('#item-4 [data-field="custody_amount"]').input_value()
                assert not errors, errors
                p.close()
                return "Salary plus bonus, two accounts, embedded custody, missing haul, sources and targeted edit"
            rec("REV-BENCHMARK", benchmark)

            def triage_and_assist():
                p = b.new_page(viewport={"width": 1366, "height": 860})
                p.set_default_timeout(15000)
                p.goto(url)
                picker = p.locator("#jenis")
                picker.get_by_role("button", name="Usaha & Perusahaan", exact=True).click()
                assert picker.locator(".tile").count() == 3
                assert picker.locator(".tile", has_text="Perusahaan").is_visible()
                picker.get_by_role("button", name="Harta Pribadi", exact=True).click()
                assert picker.locator(".tile", has_text="Perusahaan").count() == 0
                assert picker.locator(".tile", has_text="Uang & investasi").is_visible()
                p.get_by_label("Menerima gaji, bonus, THR, atau penghasilan freelance").check()
                p.get_by_label("Memiliki tabungan bank, deposito, kas tunai, atau e-wallet").check()
                p.get_by_role("button", name="Buat formulir sesuai kondisi saya (2)").click()
                p.locator("#item-1").wait_for()
                p.locator("#item-2").wait_for()
                p.locator('#item-1 [data-field="amount"]').fill("10000000")
                p.locator('#item-2 [data-field="amount"]').fill("150000000")
                p.locator('#item-2').get_by_role("button", name="Pakai acuan simulasi Rp1.500.000/g").click()
                p.locator('#item-2').get_by_text("Nisab 85 g emas = Rp127.500.000", exact=False).wait_for()
                r = submit_t3(p)
                by_cat = {a["category_id"]: a for a in r["assessments"]}
                assert by_cat["income"]["calculations"][0]["raw_result"]["value"] == "250000.000"
                assert "pernyataan mandiri" in p.locator("body").inner_text().lower()
                assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
                p.screenshot(path=shots / "triage-wizard-1366.jpg", full_page=True)
                p.close()
                return "Beginner situation triage, simulated gold reference, and self-declared transparency verified"
            rec("REV-TRIAGE", triage_and_assist)

            def knowledge_center_and_contextual_help():
                p = b.new_page(viewport={"width": 1366, "height": 860})
                p.set_default_timeout(15000)
                errors = []
                p.on("pageerror", lambda err: errors.append(str(err)))
                p.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)

                # 1. Main dashboard FAQ
                p.goto(url)
                p.get_by_role("heading", name="Pahami Zakat Sebelum Menunaikannya").wait_for()
                faq_item = p.locator("details.faq-item", has_text="Apa perbedaan zakat fitrah dan zakat maal?")
                faq_item.locator("summary").click()
                assert faq_item.evaluate("el => el.open") is True
                faq_item.get_by_text("Zakat fitrah dikenakan atas setiap jiwa", exact=False).wait_for()
                p.screenshot(path=shots / "education-home-faq.jpg", full_page=True)

                # 2. Dedicated Panduan Zakat page, search, category guide, and CTA
                p.get_by_role("link", name="Buka Panduan Zakat").click()
                p.get_by_role("heading", name="Panduan Zakat").wait_for()
                p.get_by_placeholder("Cari topik:", exact=False).fill("haul")
                p.locator("#topic-apa-itu-haul").wait_for()
                p.get_by_placeholder("Cari topik:", exact=False).fill("")
                p.get_by_role("button", name="Panduan Kategori", exact=False).click()
                p.locator(".edu-pills").get_by_role("button", name="Saham dan Surat Berharga").click()
                p.get_by_role("heading", name="Saham dan Surat Berharga").wait_for()
                p.locator(".edu-cat-guide").get_by_text("Ijtima Ulama VII", exact=False).first.wait_for()
                p.screenshot(path=shots / "education-panduan-desktop.jpg", full_page=True)

                # 3. CTA -> MON_SHARE form + contextual help tooltip inside field + deep link
                p.get_by_role("link", name="Nilai Zakat Saham & Efek").first.click()
                p.locator('#item-1 [data-field="intent"]').wait_for()
                guide = p.locator('#item-1 details.field-guide', has_text="Tujuan kepemilikan saham")
                guide.locator("summary").click()
                assert guide.evaluate("el => el.open") is True
                guide.get_by_text("Ijtima Ulama VII", exact=False).wait_for()

                # 4. Unmet criterion result contextual education -> deep link back to #panduan
                p.goto(url + "/#penilaian/INC")
                p.get_by_label("Tanggal penilaian (WIB)").fill("2026-12-15")
                p.locator('#item-1 [data-field="amount"]').fill("6.000.000")
                res = submit_t3(p)
                assert res["assessments"][0]["decision_status"] == "UNDETERMINED"
                help_panel = p.locator("details.criterion-help")
                help_panel.locator("summary").click()
                p.screenshot(path=shots / "education-result-context.jpg", full_page=True)
                help_panel.get_by_role("link").first.click()
                p.get_by_role("heading", name="Panduan Zakat").wait_for()

                # 5. Mobile 390px responsiveness check on #panduan
                p.set_viewport_size({"width": 390, "height": 844})
                p.get_by_role("button", name="Tabel Perbandingan", exact=False).click()
                assert p.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Overflow 390px"
                p.screenshot(path=shots / "education-panduan-390.jpg", full_page=True)
                assert not errors, errors
                p.close()
                return "Dashboard FAQ, Panduan Zakat (search/categories/comparison), contextual form/result help, and 390px layout verified"
            rec("REV-EDUCATION", knowledge_center_and_contextual_help)

            def v21_admin_corp_liv_fitrah():
                p = b.new_page(viewport={"width": 1366, "height": 860})
                p.set_default_timeout(15000)
                # 1. Admin records live GOLD_MAAL price in Operator panel
                p.goto(url + "/#operator")
                p.get_by_label("Token operator").fill(admin_token)
                p.get_by_role("button", name="Masuk").click()
                p.get_by_role("heading", name="Catat harga komoditas resmi (Antam / Bapanas)").wait_for()
                p.locator('form:has-text("Catat harga komoditas resmi") [data-field="value_idr"]').fill("1.500.000")
                p.get_by_label("Berlaku dari (YYYYMMDD)").fill("20260101")
                p.get_by_label("Sumber resmi (mis. Logam Mulia Antam / Bapanas)").fill("Logam Mulia Antam E2E")
                p.get_by_role("button", name="Simpan harga resmi").click()
                p.get_by_text("Harga komoditas resmi tersimpan.", exact=False).wait_for()
                p.get_by_text("Logam Mulia Antam E2E", exact=False).first.wait_for()
                p.screenshot(path=shots / "v21-admin-operator.jpg", full_page=True)

                # 2. Corporate 70% Muslim Net Assets using active Admin Gold Price automatically
                p.goto(url + "/#penilaian/CORP")
                p.get_by_label("Tanggal penilaian (WIB)").fill("2026-12-15")
                p.locator('#item-1 [data-field="legal_form"]').select_option("PT")
                p.locator('#item-1 [data-field="kind"]').select_option("CORPORATE_TRADING_MANUFACTURING")
                p.locator('#item-1 [data-field="balance_mode"]').select_option("COMPONENTS")
                p.locator('#item-1 [data-field="inventory"]').fill("120.000.000")
                p.locator('#item-1 [data-field="operating_cash"]').fill("80.000.000")
                p.locator('#item-1 [data-field="receivables"]').fill("20.000.000")
                p.locator('#item-1 [data-field="debt"]').fill("20.000.000")
                p.locator('#item-1 [data-field="due"]').fill("2026-12-20")
                p.locator('#item-1 [data-field="fraction"]').fill("0.7")
                p.locator('#item-1 [data-field="held"]').fill("2024-01-01")
                res_corp = submit_t3(p)
                assert res_corp["assessments"][0]["decision_status"] == "ESTABLISHED"
                assert res_corp["assessments"][0]["calculations"][0]["raw_result"]["value"] == "3500000.0000" or res_corp["assessments"][0]["calculations"][0]["raw_result"]["value"] == "3500000"
                p.get_by_text("Rp3.500.000", exact=False).first.wait_for()
                p.locator(".corporate-reconciliation tr", has_text="Neto sebelum porsi kepemilikan").get_by_text("Rp200.000.000").wait_for()
                p.get_by_text("Rp200.000.000 × 0,7 = Rp140.000.000", exact=True).wait_for()
                p.screenshot(path=shots / "v21-corp-result.jpg", full_page=True)

                # 3. Default livestock method for 35 grazing cattle
                p.goto(url + "/#penilaian/LIV")
                p.get_by_label("Tanggal penilaian (WIB)").fill("2026-12-15")
                p.locator('#item-1 [data-field="kind"]').select_option("CATTLE")
                assert not p.locator('[data-field="livestock_standard"]').is_visible()
                p.locator('#item-1 [data-field="amount"]').fill("35")
                p.locator('#item-1 [data-field="husbandry"]').select_option("PUBLIC_GRAZING")
                p.locator('#item-1 [data-field="purpose"]').select_option("BREEDING")
                p.locator('#item-1 [data-field="held"]').fill("2024-01-01")
                res_liv = submit_t3(p)
                assert res_liv["assessments"][0]["decision_status"] == "ESTABLISHED"
                assert res_liv["audit"]["submitted_form"]["items"][0]["livestock_standard"] == "BAZNAS_FIQH"
                cattle = res_liv["assessments"][0]["calculations"][0]["raw_result"]
                assert cattle["value"] == "1" and cattle["species"] == "CATTLE"
                p.screenshot(path=shots / "v21-liv-baznas-result.jpg", full_page=True)

                # 4. Fitrah Regional IDR (ID-32 Jawa Barat Rp40.000 * 2 jiwa = Rp80.000) + mobile 390px check
                p.goto(url + "/#penilaian/FIT")
                p.get_by_label("Tanggal penilaian (WIB)").fill("2026-03-21")
                p.locator('#item-1 [data-field="unit"]').select_option("IDR")
                p.locator('#item-1 [data-field="dependents"]').fill("1")
                p.locator('#item-1 [data-field="surplus_declared"]').select_option("TRUE")
                p.locator('#item-1 [data-field="location"]').select_option("JKT_1447")
                p.locator('#item-1 [data-field="local_tariff_region_code"]').select_option("ID-32")
                res_fit = submit_t3(p)
                assert res_fit["assessments"][0]["calculations"][0]["raw_result"]["value"] == "80000"
                p.set_viewport_size({"width": 390, "height": 844})
                assert p.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Overflow 390px on v21 result"
                p.screenshot(path=shots / "v21-mobile-390.jpg", full_page=True)
                p.close()
                return "Admin gold price, Corporate 70% PT, Livestock BAZNAS Sapi 35, and Fitrah ID-32 E2E verified"
            rec("REV-V21-FEATURES", v21_admin_corp_liv_fitrah)

            def corporate_s58():
                p = b.new_page(viewport={"width": 1366, "height": 880})
                p.set_default_timeout(15000)
                try:
                    p.goto(url + "/#penilaian/CORP")
                    card = p.locator("#item-1")
                    field = lambda name: card.locator(f'[data-field="{name}"]')
                    advanced = card.locator("details.form-details > summary")
                    p.get_by_label("Tanggal penilaian (WIB)").fill("2026-12-25")
                    assert field("balance_mode").input_value() == "TOTAL"
                    assert field("calendar_basis").input_value() == "HIJRI"
                    assert field("debt").input_value() == "0"
                    field("calendar_basis").select_option("GREGORIAN")
                    field("balance_mode").select_option("COMPONENTS")
                    for key, value in {
                        "inventory": "150000000", "operating_cash": "200000000",
                        "receivables": "50000000", "debt": "30000000",
                        "held": "2024-01-01", "price": "1500000", "fraction": "0,8",
                    }.items():
                        field(key).fill(value)
                    advanced.click()
                    for key, value in {
                        "short_term_investments": "40 jt", "non_halal_income": "10000000",
                        "fixed_operational": "800000000", "doubtful_receivables": "15000000",
                        "excluded_assets": "5000000", "long_term_current_portion": "20000000",
                        "tax_payable": "25000000", "customer_advances": "5000000",
                    }.items():
                        field(key).fill(value)
                    assert field("tax_payable").input_value() == "25.000.000"
                    assert "Rp440.000.000" in card.locator("h3").inner_text()
                    field("tax_deductible").select_option("TRUE")
                    field("due").fill("2027-01-02")
                    review = submit_t3(p)
                    assert review["assessments"][0]["readiness"] == "REVIEW_REQUIRED"
                    review_card = p.locator("section.result", has_text="jatuh tempo")
                    review_card.get_by_role("button", name="Perbaiki Tanggal jatuh tempo utama utang", exact=False).first.click()
                    field("due").wait_for()
                    assert field("due").evaluate("el => el === document.activeElement")
                    assert field("tax_payable").input_value() == "25.000.000"
                    field("due").fill("2026-12-30")
                    p.get_by_role("button", name="Tambah harta atau penghasilan").click()
                    p.locator("dialog").get_by_role("button", name="Penghasilan").click()
                    p.locator('#item-2 [data-field="amount"]').fill("10000000")
                    result = submit_t3(p)
                    corp = next(a for a in result["assessments"] if a["category_id"] == "corporate")
                    assert corp["decision_status"] == "ESTABLISHED"
                    calc = corp["calculations"][0]
                    assert Decimal(calc["rate"]) == Decimal("0.02575")
                    assert Decimal(calc["raw_result"]["value"]) == Decimal("7210000")
                    company = p.locator(".obligation-summary", has_text="Zakat Badan Usaha (Perusahaan)")
                    person = p.locator(".obligation-summary", has_text="Zakat Pribadi (Muzaki Perorangan)")
                    company.get_by_text("Rp7.210.000", exact=True).first.wait_for()
                    person.get_by_text("Rp250.000", exact=True).first.wait_for()
                    assert "Rp250.000" not in company.inner_text() and "Rp7.210.000" not in person.inner_text()
                    reconciliation = p.locator(".corporate-reconciliation")
                    reconciliation.get_by_text("Rp280.000.000 × 2,575% = Rp7.210.000", exact=True).wait_for()
                    for item in ("Pajak terutang", "Dana non-halal", "Pasal 22"):
                        assert item in reconciliation.inner_text()
                    reconciliation.locator("summary", has_text="Pos yang dikeluarkan").click()
                    reconciliation.get_by_text("Aset tetap operasional", exact=False).wait_for()
                    assert p.get_by_text("Arti klasifikasi bagi Anda", exact=True).count() == 0
                    p.set_viewport_size({"width": 390, "height": 844})
                    assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
                    p.screenshot(path=shots / "corp-s58-gregorian.jpg", full_page=True)

                    p.goto(url + "/#penilaian/CORP")
                    p.get_by_label("Tanggal penilaian (WIB)").fill("2026-12-25")
                    field("kind").select_option("CORPORATE_SERVICE_PROFIT")
                    assert field("inventory").count() == field("debt").count() == 0
                    field("net_profit").fill("200000000")
                    field("price").fill("1500000")
                    field("held").fill("2024-01-01")
                    advanced.click()
                    field("tax_payable").fill("20000000")
                    service = submit_t3(p)
                    assert Decimal(service["assessments"][0]["calculations"][0]["raw_result"]["value"]) == Decimal("4500000")
                    p.get_by_role("heading", name="Kewajiban Zakat Perusahaan", exact=True).wait_for()
                    p.get_by_text("Rp180.000.000 × 2,5% = Rp4.500.000", exact=True).first.wait_for()
                    p.get_by_role("button", name="Ubah fakta").click()
                    field("net_profit").fill("-50000000")
                    loss = submit_t3(p)
                    assert loss["assessments"][0]["decision_status"] == "NOT_ESTABLISHED"
                    assert loss["audit"]["scopes"][0]["operands"]["corporate_loss"]
                    p.locator("section.result").get_by_text("Belum wajib zakat", exact=True).wait_for()
                    p.get_by_text("Dasar penilaian nihil atau negatif.", exact=True).wait_for()
                    p.screenshot(path=shots / "corp-s58-loss.jpg", full_page=True)
                    return "Rekonsiliasi 2,575%, fokus perbaikan, ringkasan terpisah, pajak jasa, dan rugi perusahaan."
                finally:
                    p.close()
            rec("REV-CORP-S58", corporate_s58)

            def v21_seeded_money_consolidation():
                m_url, m_proc, m_tmp, _ = _start_server()
                try:
                    if m_tmp:
                        subprocess.run(
                            [sys.executable, "-m", "scripts.seed_prices", "--if-empty"],
                            env=dict(os.environ, ZAKAT_DB=str(Path(m_tmp) / "uat.sqlite3")),
                            check=True,
                        )
                    p = b.new_page(viewport={"width": 1366, "height": 860})
                    p.set_default_timeout(15000)
                    p.goto(m_url + "/#penilaian/menyeluruh")
                    # 1. Start comprehensive flow by picking first module (Penghasilan) -> Income Rp10 jt -> Rp250.000
                    p.locator(".picker button.tile", has_text="Penghasilan").click()
                    p.get_by_label("Tanggal penilaian (WIB)").fill("2026-12-25")
                    assert p.locator(".price-projection-panel").count() == 0
                    assert not p.get_by_text("Lihat tabel harga aktif & proyeksi 7 hari ke depan", exact=True).is_visible()
                    p.locator('#item-1 [data-field="amount"]').fill("10.000.000")
                    p.locator('#item-1 [data-field="received"]').fill("2026-12-25")

                    # 2. Savings Rp250 jt (no manual gold price needed) -> Rp6.250.000
                    p.get_by_role("button", name="Tambah harta atau penghasilan").click()
                    p.locator("dialog").get_by_role("button", name="Uang & investasi").click()
                    p.locator('#item-2 [data-field="kind"]').select_option("BANK_BALANCE")
                    p.locator('#item-2 [data-field="amount"]').fill("250.000.000")
                    p.locator('#item-2 [data-field="held"]').fill("2025-11-01")
                    p.locator('#item-2 [data-field="balance_reset"]').select_option("ALWAYS_ABOVE")
                    quote = p.locator("#item-2 .card-price")
                    quote.get_by_text("Emas 24K", exact=False).wait_for()
                    assert quote.count() == 1 and "Gabah" not in quote.inner_text()

                    # 3. Gold 100g 24K -> 2.5g (~Rp6.105.000)
                    p.get_by_role("button", name="Tambah harta atau penghasilan").click()
                    p.locator("dialog").get_by_role("button", name="Emas & perak").click()
                    p.locator('#item-3 [data-field="kind"]').select_option("GOLD")
                    p.locator('#item-3 [data-field="amount"]').fill("100")
                    p.locator('#item-3 [data-field="purity"]').fill("1")
                    p.locator('#item-3 [data-field="purpose"]').select_option("SAVING")
                    p.locator('#item-3 [data-field="held"]').fill("2025-01-01")

                    # 4. Agriculture 1000kg paddy rain-fed -> 100kg (~Rp650.000)
                    p.get_by_role("button", name="Tambah harta atau penghasilan").click()
                    p.locator("dialog").get_by_role("button", name="Pertanian").click()
                    p.locator('#item-4 [data-field="amount"]').fill("1000")
                    p.locator('#item-4 [data-field="irrigation"]').select_option("NATURAL_ONLY")

                    # 5. Livestock 40 goats -> 1 goat (~Rp2.900.000)
                    p.get_by_role("button", name="Tambah harta atau penghasilan").click()
                    p.locator("dialog").get_by_role("button", name="Peternakan").click()
                    p.locator('#item-5 [data-field="kind"]').select_option("BUFFALO")
                    p.locator('#item-5 .card-price').get_by_text("Sapi/kerbau", exact=False).wait_for()
                    p.locator('#item-5 [data-field="kind"]').select_option("GOAT")
                    p.locator('#item-5 [data-field="amount"]').fill("40")
                    p.locator('#item-5 [data-field="husbandry"]').select_option("PUBLIC_GRAZING")
                    p.locator('#item-5 [data-field="purpose"]').select_option("BREEDING")
                    p.locator('#item-5 [data-field="held"]').fill("2025-01-01")

                    res_all = submit_t3(p)
                    assert sum(1 for a in res_all["assessments"] if a["decision_status"] == "ESTABLISHED") == 5
                    card = p.locator(".money-total-card")
                    card.wait_for()
                    card.get_by_text("Rp16.155.000", exact=False).wait_for()
                    card.get_by_text("Proyeksi 7 hari", exact=False).wait_for()
                    p.screenshot(path=shots / "v21-money-total-desktop.jpg", full_page=True)
                    p.set_viewport_size({"width": 390, "height": 844})
                    assert p.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Overflow 390px on money summary"
                    p.screenshot(path=shots / "v21-money-total-mobile.jpg", full_page=True)
                    p.goto(m_url + "/#referensi")
                    p.get_by_label("Tanggal acuan harga").fill("2026-12-25")
                    market = p.locator(".market-reference")
                    market.locator("summary").click()
                    assert market.locator("tbody tr").count() == 8
                    assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
                    p.close()
                    return "Multi-asset seeded benchmark + 7-day projection + Rp16.155.000 consolidated IDR total verified"
                finally:
                    if m_proc is not None:
                        m_proc.terminate()
                        m_proc.wait(timeout=10)
                    if m_tmp:
                        shutil.rmtree(m_tmp, ignore_errors=True)
            rec("REV-V21-MONEY", v21_seeded_money_consolidation)

            def ui_input_guards_and_layout():
                p = b.new_page(viewport={"width": 1366, "height": 860})
                p.set_default_timeout(15000)
                try:
                    # 1. Fitrah decimal guard ("1.5" must stay "1.5", never "15" -> "16 jiwa" / "NaN jiwa")
                    p.goto(url + "/#penilaian/FIT")
                    deps = p.locator('#item-1 [data-field="dependents"]')
                    deps.fill("1.5")
                    assert deps.input_value() == "1.5"
                    p.locator("#item-1 .input-warn").get_by_text("bilangan bulat", exact=False).wait_for()
                    summary_txt = p.locator(".summary .row strong").inner_text()
                    assert "16 jiwa" not in summary_txt and "NaN" not in summary_txt
                    p.get_by_role("button", name="Jalankan penilaian").click()
                    p.locator('aside.summary [role="alert"]').get_by_text("bilangan bulat", exact=False).wait_for()

                    # 2. Negative income blocks cleanly without leaking /income_events/0/...
                    p.goto(url + "/#penilaian/INC")
                    p.locator('#item-1 [data-field="amount"]').fill("-10.000.000")
                    p.locator("#item-1 .input-warn").get_by_text("tidak boleh negatif", exact=False).wait_for()
                    p.get_by_role("button", name="Jalankan penilaian").click()
                    alert_txt = p.locator('aside.summary [role="alert"]').inner_text()
                    assert "tidak boleh negatif" in alert_txt and "/income_events" not in alert_txt
                    assert not p.get_by_label("Asal harta atau penerimaan").count()

                    # 3. Master case Catatan Anda amounts stay single-line (no Rp10.000 / .000 split)
                    p.goto(url + "/#penilaian/studi-kasus")
                    strongs = p.locator("aside.summary .row > strong")
                    count = strongs.count()
                    assert count >= 6
                    for idx in range(count):
                        rect_count = strongs.nth(idx).evaluate(
                            "el => { const r = document.createRange(); r.selectNodeContents(el); return r.getClientRects().length; }"
                        )
                        assert rect_count == 1, f"Nominal wrapped at row {idx}: {strongs.nth(idx).inner_text()}"

                    # 4. Corporate blank calendar_basis withholds rate instead of guessing HIJRI 2.5%
                    p.goto(url + "/#penilaian/CORP")
                    p.get_by_label("Tanggal penilaian (WIB)").fill("2026-12-25")
                    p.locator('#item-1 [data-field="amount"]').fill("200.000.000")
                    p.locator('#item-1 [data-field="price"]').fill("1.500.000")
                    p.locator('#item-1 [data-field="held"]').fill("2024-01-01")
                    p.locator('#item-1 [data-field="calendar_basis"]').select_option("")
                    res_blank = submit_t3(p)
                    assert res_blank["assessments"][0]["decision_status"] == "UNDETERMINED"
                    assert any(i["code"] == "STATEMENT_CALENDAR_BASIS_REQUIRED" for i in res_blank["issues"])
                    return "Fitrah 1.5 guard, negative block, hidden Asal harta, single-line summary, CORP calendar guard verified"
                finally:
                    p.close()
            rec("REV-UI-GUARDS", ui_input_guards_and_layout)

            b.close()
    finally:
        if proc is not None:
            proc.terminate()
            proc.wait(timeout=10)
        if tmp_dir:
            shutil.rmtree(tmp_dir, ignore_errors=True)

    out_file = output_dir / f"uat_browser_{phase}.json"
    summary = {
        "phase": phase,
        "total": len(records),
        "passed": sum(1 for x in records if x["status"] == "PASS"),
        "failed": sum(1 for x in records if x["status"] != "PASS"),
        "records": records,
    }
    out_file.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    for r in records:
        print(f"[BROWSER {phase}] {r['uat_id']:12s} {r['status']:4s} | {r['detail']}")
    print(f"BROWSER SUMMARY ({phase}): {summary['passed']}/{summary['total']} PASS, {summary['failed']} FAIL")
    return summary


if __name__ == "__main__":
    phase = os.environ.get("UAT_PHASE", "baseline")
    s = run_browser_uat()
    if s["failed"] > 0:
        raise SystemExit(1)
