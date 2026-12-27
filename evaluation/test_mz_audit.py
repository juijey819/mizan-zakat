"""Lean targeted regression checks for MZ-01..MZ-12 and new UI/UX bugs."""

from __future__ import annotations

import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

from playwright.sync_api import sync_playwright
from zakat.forms import convert, modules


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


def _start_seeded_server():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    url = f"http://127.0.0.1:{port}"
    tmp_dir = tempfile.mkdtemp(prefix="mizan-mz-")
    db_path = Path(tmp_dir) / "mz.sqlite3"
    env = dict(os.environ, ZAKAT_ADMIN_TOKEN="mz-token", ZAKAT_DB=str(db_path))
    subprocess.run(
        [sys.executable, "-m", "scripts.seed_prices", "--if-empty"],
        env=env,
        check=True,
        stdout=subprocess.DEVNULL,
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
                    return url, proc, tmp_dir
        except Exception:
            time.sleep(0.3)
    proc.terminate()
    shutil.rmtree(tmp_dir, ignore_errors=True)
    raise RuntimeError("Could not start MZ test server")


def test_targeted_backend():
    # MZ-03: entity_zakat_settled label must NOT conflate "sudah/akan"
    corp_settled = next(f for f in modules["CORP"]["fields"] if f["key"] == "entity_zakat_settled")
    assert "sudah/akan" not in corp_settled["label"].lower(), corp_settled["label"]

    # NEW-5: INC period_mode=YEAR builds full-year period cleanly
    c = convert(
        {
            "date": "2026-12-27",
            "profile": "profile_ID_MAIN_v1",
            "items": [
                {
                    "module": "INC",
                    "kind": "SALARY",
                    "amount": "100000000",
                    "received": "2026-12-27",
                    "receipt_status": "RECEIVED",
                    "period_mode": "YEAR",
                    "lawful": "LAWFUL",
                    "complete": "TRUE",
                }
            ],
        }
    )
    assert c["context"]["period"]["start"].startswith("2026-01-01")
    assert c["context"]["period"]["end"].startswith("2027-01-01")

    # NEW-7: separate CSS rules for ::-ms-expand and ::picker-icon
    css = Path("web/style.css").read_text(encoding="utf-8")
    assert "select::-ms-expand,\nselect::picker-icon" not in css
    assert "select::-ms-expand" in css and "select::picker-icon" in css


def test_targeted_browser():
    url, proc, tmp_dir = _start_seeded_server()
    shots = Path(os.environ["MZ_SHOTS"]) if os.environ.get("MZ_SHOTS") else None
    if shots:
        shots.mkdir(parents=True, exist_ok=True)
    try:
        with sync_playwright() as pw:
            b = _launch_browser(pw)
            p = b.new_page(viewport={"width": 1280, "height": 900})
            p.set_default_timeout(25000)

            # MZ-05: Home direct CTA to triage checklist
            p.goto(url)
            p.get_by_role("button", name="Mulai dari kondisi saya").click()
            p.locator("#mulai-kondisi").wait_for()

            # MZ-06 & NEW-1: Fitrah sidebar readiness + kg placeholder
            p.goto(url + "/#penilaian/FIT")
            side = p.locator("aside.summary").inner_text()
            assert "Lokasi belum dipilih" in side and "Asumsi: Sebelum Ramadan" in side, side
            p.locator("#item-1 details.form-details > summary").click()
            assert "10.000.000" not in (p.locator('#item-1 [data-field="stock"]').get_attribute("placeholder") or "")

            # MZ-02: Fitrah original unit (10 kg) appears BEFORE Rp estimate
            p.locator('#item-1 [data-field="dependents"]').fill("3")
            p.locator('#item-1 [data-field="location"]').select_option("JKT_1447")
            p.locator('#item-1 [data-field="surplus_declared"]').select_option("TRUE")
            with p.expect_response(lambda r: r.url.endswith("/v1/tasks/T3"), timeout=60000):
                p.get_by_role("button", name="Jalankan penilaian").click()
            p.locator(".totals-box").wait_for()
            dom_order = p.evaluate(
                """() => {
                  const t = document.querySelector('.totals-box');
                  const m = document.querySelector('.money-total-card');
                  return !!(t && m && (t.compareDocumentPosition(m) & Node.DOCUMENT_POSITION_FOLLOWING));
                }"""
            )
            assert dom_order, "Original unit .totals-box must precede .money-total-card!"
            if shots:
                p.screenshot(path=str(shots / "mz02-fitrah.png"))

            # MZ-01: Manual gold price Rp1.500.000/g vs market spot in multi-asset INC + MON
            p.goto(url + "/#penilaian/INC")
            p.locator('#item-1 [data-field="received"]').fill("2026-12-27")
            p.locator('#item-1 [data-field="amount"]').fill("10000000")
            p.get_by_role("button", name="Tambah harta atau penghasilan").click()
            # NEW-3: Modal title "Tambahkan harta" stays single-line at 1280x900
            h_lines = p.evaluate(
                """() => {
                  const h = document.querySelector('dialog .picker h2');
                  const r = document.createRange(); r.selectNodeContents(h);
                  return r.getClientRects().length;
                }"""
            )
            assert h_lines == 1, f"Modal title wrapped to {h_lines} lines"
            p.locator("dialog").get_by_role("button", name="Uang & investasi").click()
            p.locator('#item-2 [data-field="kind"]').select_option("BANK_BALANCE")
            p.locator('#item-2 [data-field="amount"]').fill("190000000")
            p.locator('#item-2 [data-field="held"]').fill("2025-01-01")
            p.locator('#item-2 [data-field="price"]').fill("1500000")
            # MZ-07: Custody > saldo inline warning before submit
            p.locator('#item-2 [data-field="custody_amount"]').fill("300000000")
            cus_el = p.locator('#item-2 [data-field="custody_amount"]')
            assert cus_el.get_attribute("aria-invalid") == "true"
            desc_id = cus_el.get_attribute("aria-describedby")
            assert desc_id and "melebihi saldo" in p.locator(f"#{desc_id}").inner_text()
            p.locator('#item-2 [data-field="custody_amount"]').fill("")
            assert cus_el.get_attribute("aria-describedby") is None
            with p.expect_response(lambda r: r.url.endswith("/v1/tasks/T3"), timeout=60000):
                p.get_by_role("button", name="Jalankan penilaian").click()
            p.locator(".obligation-summary").wait_for()
            mz01_txt = p.locator(".obligation-summary").inner_text()
            assert "127.500.000" in mz01_txt and "yang Anda isi" in mz01_txt, mz01_txt
            if shots:
                p.screenshot(path=str(shots / "mz01-manual-nisab.png"))

            # MZ-10: Saved example keeps example heading & summary
            p.goto(url + "/#contoh/T3")
            p.locator(".executive-summary").wait_for()
            ex_txt = p.locator("main").inner_text()
            assert "Contoh hasil penilaian" in ex_txt and "Berdasarkan data contoh" in ex_txt

            # MZ-11: History list distinguishes runs by category/date/status
            p.goto(url + "/#riwayat")
            p.locator("main .row strong").first.wait_for()
            hist_txt = p.locator("main").inner_text()
            assert "Wajib ditetapkan" in hist_txt and "Fitrah" in hist_txt, hist_txt[:300]

            # MZ-08: Mobile 390px keyboard nav + Escape + >=44px tab tap target
            pm = b.new_page(viewport={"width": 390, "height": 844})
            pm.set_default_timeout(20000)
            pm.goto(url + "/#penilaian/MET")
            menu_btn = pm.get_by_role("button", name="Menu")
            assert menu_btn.get_attribute("aria-expanded") == "false"
            menu_btn.focus()
            pm.keyboard.press("Enter")
            assert menu_btn.get_attribute("aria-expanded") == "true"
            pm.wait_for_function("() => document.activeElement?.getAttribute('href') === '#beranda'", timeout=3000)
            active_href = pm.evaluate("() => document.activeElement?.getAttribute('href')")
            assert active_href == "#beranda", f"Expected focus on #beranda after opening menu, got {active_href}"
            pm.keyboard.press("Escape")
            assert menu_btn.get_attribute("aria-expanded") == "false"
            pm.wait_for_function("() => document.activeElement?.getAttribute('aria-label') === 'Menu'", timeout=3000)
            assert pm.evaluate("() => document.activeElement?.getAttribute('aria-label')") == "Menu"
            # Check Karat lainnya wrapped in .select
            assert pm.locator(".purity-chips .select select").count() == 1
            if shots:
                pm.screenshot(path=str(shots / "mz08-karat-mobile.png"))

            # Result tabs >=44px height
            pm.goto(url + "/#contoh/T3")
            pm.locator(".tabs button").first.wait_for()
            tab_h = pm.evaluate("() => document.querySelector('.tabs button').getBoundingClientRect().height")
            assert tab_h >= 44, f"Tab button height {tab_h} < 44px"

            pm.close()
            p.close()
            b.close()
    finally:
        proc.terminate()
        proc.wait(timeout=10)
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    test_targeted_backend()
    test_targeted_browser()
    print("PASS test_mz_audit")
