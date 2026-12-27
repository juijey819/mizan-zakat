"""TDD regression suite for QA summary round (B1-B7, U1-U5)."""

from __future__ import annotations

from decimal import Decimal
import json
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
from zakat.service import execute_task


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
    tmp_dir = tempfile.mkdtemp(prefix="mizan-qa-")
    db_path = Path(tmp_dir) / "qa.sqlite3"
    token = "qa-round-token"
    env = dict(os.environ, ZAKAT_ADMIN_TOKEN=token, ZAKAT_DB=str(db_path))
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
                    return url, proc, tmp_dir, token
        except Exception:
            time.sleep(0.3)
    proc.terminate()
    shutil.rmtree(tmp_dir, ignore_errors=True)
    raise RuntimeError("Could not start QA test server")


def test_backend_contracts_and_wording():
    # B4: TRACE_INCOMPLETE wording must not leak internal "engine Pellet" jargon
    reasoner_src = Path("zakat/reasoner.py").read_text(encoding="utf-8")
    assert "tidak teramati di engine Pellet" not in reasoner_src, "Internal Pellet wording still leaks in reasoner.py"
    assert "tidak teramati di engine." not in reasoner_src, "Internal engine wording still leaks in reasoner.py"

    # B5: FSH label & concise CORP sector option labels
    from zakat.forms import modules

    fsh_kind = next(f for f in modules["FSH"]["fields"] if f["key"] == "kind")
    assert fsh_kind["label"] == "Jenis usaha perikanan", fsh_kind["label"]
    corp_kind = next(f for f in modules["CORP"]["fields"] if f["key"] == "kind")
    for _val, lbl in corp_kind["options"]:
        assert len(lbl) <= 60, f"CORP option too long ({len(lbl)}): {lbl}"

    # B3: AGR RICE uses KG_FOOD and P41 official conversion records (default PMA 52/2014 524 kg, opt-in BPS 64.02%, MANUAL_REVIEW keeps guard)
    def _rice_case(amount_s, rice_std=None):
        item = {
            "module": "AGR",
            "kind": "RICE",
            "amount": amount_s,
            "harvest_unit": "KG",
            "harvested_on": "2026-12-27",
            "irrigation": "NATURAL_ONLY",
            "costs": "NONE",
            "owner": "OWN",
            "lawful": "LAWFUL",
            "quality": "TRUE",
            "complete": "TRUE",
        }
        if rice_std:
            item["rice_standard"] = rice_std
        return execute_task(
            "T3",
            {
                "guided": {
                    "date": "2026-12-27",
                    "profile": "profile_ID_MAIN_v1",
                    "use_admin_price": True,
                    "items": [item],
                }
            },
        )

    res_rice = _rice_case("500")
    assert res_rice["audit"]["raw"]["harvests"][0]["quantity"]["unit"] == "KG_FOOD"
    assert res_rice["assessments"][0]["decision_status"] == "NOT_ESTABLISHED"
    assert res_rice["audit"]["raw"]["conversion_records"][0]["conversion_record_id"] == "conv-pma52-rice-524"
    res_rice_600 = _rice_case("600")
    assert res_rice_600["assessments"][0]["decision_status"] == "ESTABLISHED"
    assert Decimal(res_rice_600["assessments"][0]["calculations"][0]["basis"]["value"]) > Decimal("747")
    res_rice_bps = _rice_case("500", "BPS_SKGB_6402")
    assert res_rice_bps["assessments"][0]["decision_status"] == "ESTABLISHED"
    assert Decimal(res_rice_bps["assessments"][0]["calculations"][0]["basis"]["value"]) > Decimal("780")
    res_rice_manual = _rice_case("500", "MANUAL_REVIEW")
    assert res_rice_manual["assessments"][0]["decision_status"] == "UNDETERMINED"
    assert any(i["code"] == "PADDY_CONVERSION_REVIEW" for i in res_rice_manual["issues"])

    # U2 CSS hardening checks
    css_src = Path("web/style.css").read_text(encoding="utf-8")
    for needle in ("-webkit-appearance: none", "-moz-appearance: none", "::-ms-expand", "::picker-icon"):
        assert needle in css_src, f"Missing CSS rule {needle} in web/style.css"

    # U5: No redundant T2_criteria_T3_parameters JVM phase on standard IND scope
    # Seed an isolated temp DB so ADMIN_OFFICIAL price works even when scripts.test_native uses a blank suite DB.
    from unittest.mock import patch
    import zakat.api as api_mod
    import zakat.price_store as ps_mod

    tmp_ind_dir = tempfile.mkdtemp(prefix="mizan-qa-ind-")
    tmp_ind_db = Path(tmp_ind_dir) / "ind.sqlite3"
    try:
        subprocess.run(
            [sys.executable, "-m", "scripts.seed_prices", "--if-empty"],
            env=dict(os.environ, ZAKAT_DB=str(tmp_ind_db)),
            check=True,
            stdout=subprocess.DEVNULL,
        )
        with patch.object(api_mod, "DATABASE", tmp_ind_db), patch.object(ps_mod, "DATABASE", tmp_ind_db, create=True), patch.dict(os.environ, {"ZAKAT_DB": str(tmp_ind_db)}):
            res_ind = execute_task(
                "T3",
                {
                    "guided": {
                        "date": "2026-12-27",
                        "profile": "profile_ID_MAIN_v1",
                        "use_admin_price": True,
                        "region_code": "ID-NASIONAL",
                        "items": [
                            {
                                "module": "IND",
                                "kind": "MANUFACTURING",
                                "balance_mode": "TOTAL",
                                "amount": "300000000",
                                "debt": "0",
                                "cycle": "2026-12-27",
                                "owner": "OWN",
                                "lawful": "LAWFUL",
                                "held": "2025-01-01",
                                "continuous": "TRUE",
                                "fraction": "1",
                            }
                        ],
                    }
                },
            )
    finally:
        shutil.rmtree(tmp_ind_dir, ignore_errors=True)
    assert not any(i["code"] == "TRACE_INCOMPLETE" for i in res_ind["issues"]), res_ind["issues"]
    phases = [s["phase"] for s in res_ind["audit"]["pellet"]]
    assert len(phases) <= 3, f"Expected <=3 Pellet sessions for 1 IND item (got {len(phases)}: {phases})"
    assert Decimal(res_ind["assessments"][0]["calculations"][0]["raw_result"]["value"]) == Decimal("7500000")


def test_browser_qa_round():
    url, proc, tmp_dir, _token = _start_seeded_server()
    try:
        with sync_playwright() as pw:
            b = _launch_browser(pw)
            p = b.new_page(viewport={"width": 1366, "height": 860})
            p.set_default_timeout(25000)

            # B1: Huge IDR rounding parity (999.999.999.999.999 * 2.5% = 24.999.999.999.999,975)
            p.goto(url + "/#penilaian/INC")
            p.locator('#item-1 [data-field="received"]').fill("2026-12-27")
            p.locator('#item-1 [data-field="amount"]').fill("999999999999999")
            with p.expect_response(lambda r: r.url.endswith("/v1/tasks/T3"), timeout=60000):
                p.get_by_role("button", name="Jalankan penilaian").click()
            p.locator(".totals-box .amount strong").first.wait_for()
            total_txt = p.locator(".totals-box .amount strong").first.inner_text().strip()
            detail_txt = p.locator(".result .amount strong").first.inner_text().strip()
            assert total_txt == detail_txt == "Rp24.999.999.999.999,975", (
                f"Rounding mismatch total={total_txt!r} vs detail={detail_txt!r}"
            )
            if os.environ.get("QA_SHOTS"):
                Path(os.environ["QA_SHOTS"]).mkdir(parents=True, exist_ok=True)
                p.screenshot(path=str(Path(os.environ["QA_SHOTS"]) / "b1-exact-total.png"))

            # B6 (IDR shorthand + invalid text aria-invalid) & Penghasilan guidance note
            p.goto(url + "/#penilaian/INC")
            amt = p.locator('#item-1 [data-field="amount"]')
            amt.fill("abc")
            assert amt.get_attribute("aria-invalid") == "true", "Invalid numeric input missing aria-invalid=true"
            p.locator('#item-1 details.form-details > summary').click()
            adv_txt = p.locator('#item-1 details.form-details').inner_text()
            assert "bruto" in adv_txt.lower() and "91.681.728" in adv_txt, f"Missing annual/bruto guidance: {adv_txt}"

            # B2: Emas & Gabah show rupiah estimate immediately even when Result quote fetch is delayed
            p.goto(url + "/#penilaian/MET")
            p.locator("#item-1 .card-price").get_by_text("Emas 24K", exact=False).wait_for()
            p.locator('#item-1 [data-field="amount"]').fill("100")
            p.locator('#item-1 [data-field="purity"]').fill("1")
            p.locator('#item-1 [data-field="purpose"]').select_option("SAVING")
            p.locator('#item-1 [data-field="held"]').fill("2025-01-01")
            held_routes = []
            def delay_prices(route):
                held_routes.append(route)
            p.route("**/v1/prices/current*", delay_prices)
            with p.expect_response(lambda r: r.url.endswith("/v1/tasks/T3"), timeout=60000):
                p.get_by_role("button", name="Jalankan penilaian").click()
            p.locator(".result .amount strong").first.wait_for()
            res_txt = p.locator("main").inner_text()
            assert "Rp6.105.000" in res_txt, "Missing immediate Rp estimate on Emas before Result quote fetch!"
            for rt in held_routes:
                rt.continue_()
            p.unroute("**/v1/prices/current*")

            # B3: Beras result text (Indonesian, no "Panen rice", no "kg gabah" for Beras) & CardPrice clarifies
            p.goto(url + "/#penilaian/AGR")
            p.locator('#item-1 [data-field="kind"]').select_option("RICE")
            card_price_txt = p.locator("#item-1 .card-price").inner_text()
            assert "P41" in card_price_txt and "524" in card_price_txt, (
                f"AGR RICE CardPrice should show active PMA 524 kg P41 note: {card_price_txt}"
            )
            p.locator('#item-1 [data-field="amount"]').fill("500")
            p.locator('#item-1 [data-field="harvested_on"]').fill("2026-12-27")
            p.locator('#item-1 [data-field="irrigation"]').select_option("NATURAL_ONLY")
            with p.expect_response(lambda r: r.url.endswith("/v1/tasks/T3"), timeout=60000):
                p.get_by_role("button", name="Jalankan penilaian").click()
            p.locator(".result").wait_for()
            rice_txt = p.locator("main").inner_text()
            assert "Panen beras" in rice_txt and "Panen rice" not in rice_txt, rice_txt[:400]
            assert "500 kg gabah" not in rice_txt and "500 kg beras" in rice_txt, rice_txt[:400]
            assert "623,09" in rice_txt and "PMA 52/2014" in rice_txt, rice_txt[:800]
            if os.environ.get("QA_SHOTS"):
                Path(os.environ["QA_SHOTS"]).mkdir(parents=True, exist_ok=True)
                p.screenshot(path=str(Path(os.environ["QA_SHOTS"]) / "b3-beras-desktop.png"))

            # B5 & B6 non-IDR input filter: CORP fraction placeholder & non-numeric rejection
            p.goto(url + "/#penilaian/CORP")
            frac = p.locator('#item-1 [data-field="fraction"]')
            ph = frac.get_attribute("placeholder") or ""
            assert "10.000.000" not in ph and "0,7" in ph, f"Bad fraction placeholder: {ph!r}"
            frac.fill("abc")
            assert frac.input_value() == "", f"Non-IDR fraction accepted letters: {frac.input_value()!r}"

            # B7: Income + Savings combined result explains SK BAZNAS 15/2026 vs spot 85 g gold nisab
            p.goto(url + "/#penilaian/INC")
            p.locator('#item-1 [data-field="received"]').fill("2026-12-27")
            p.locator('#item-1 [data-field="amount"]').fill("10000000")
            p.get_by_role("button", name="Tambah harta atau penghasilan").click()
            p.locator("dialog").get_by_role("button", name="Uang & investasi").click()
            p.locator('#item-2 [data-field="kind"]').select_option("BANK_BALANCE")
            p.locator('#item-2 [data-field="amount"]').fill("150000000")
            p.locator('#item-2 [data-field="held"]').fill("2025-01-01")
            with p.expect_response(lambda r: r.url.endswith("/v1/tasks/T3"), timeout=60000) as b7_resp:
                p.get_by_role("button", name="Jalankan penilaian").click()
            b7_json = b7_resp.value.json()
            assert len(b7_json["assessments"]) == 2, f"Expected 2 assessments in B7, got {[(a['category_id'], a['decision_status']) for a in b7_json['assessments']]} issues={b7_json['issues']} classes={[(c['selected_category_id'], c['disposition']) for c in b7_json['classifications']]}"
            p.locator(".obligation-summary").wait_for()
            b7_txt = p.locator(".obligation-summary").inner_text()
            assert "7.640.144" in b7_txt and "207.570.000" in b7_txt, f"Missing B7 nisab comparison note: {b7_txt}"
            if os.environ.get("QA_SHOTS"):
                p.screenshot(path=str(Path(os.environ["QA_SHOTS"]) / "b7-nisab-note.png"))

            # U4: JSON mode accessible labels
            p.goto(url + "/#penilaian/INC")
            p.get_by_role("button", name="Gunakan JSON terstruktur").click()
            json_a11y = p.evaluate(
                """() => {
                  const ta = document.querySelector('textarea');
                  const fi = document.querySelector('input[type="file"]');
                  const hasLabel = el => el && !!(
                    el.getAttribute('aria-label') ||
                    el.getAttribute('aria-labelledby') ||
                    (el.id && document.querySelector(`label[for="${el.id}"]`)) ||
                    el.closest('label')
                  );
                  const badBtns = [...document.querySelectorAll('button')].filter(el => {
                    const cs = getComputedStyle(el);
                    const vis = cs.display !== 'none' && cs.visibility !== 'hidden' && el.getBoundingClientRect().width > 0 && el.getBoundingClientRect().height > 0;
                    const name = (el.textContent || '').trim() || el.getAttribute('aria-label') || el.getAttribute('title') || '';
                    return vis && !name;
                  }).map(el => el.outerHTML.slice(0, 120));
                  return { ta: hasLabel(ta), fi: hasLabel(fi), badBtns };
                }"""
            )
            assert json_a11y == {"ta": True, "fi": True, "badBtns": []}, f"JSON mode a11y issue: {json_a11y}"

            # Mobile 375x812 checks: U1 (Emas h3 no vertical wrap), U2 (select single-line), U3 (tabs no h-scroll)
            pm = b.new_page(viewport={"width": 375, "height": 812})
            pm.set_default_timeout(20000)
            pm.goto(url + "/#penilaian/MET")
            pm.locator(".sheet .split h3").wait_for()
            h3_metrics = pm.evaluate(
                """() => {
                  const h = document.querySelector('.sheet .split h3');
                  const walker = document.createTreeWalker(h, NodeFilter.SHOW_TEXT);
                  let n, emasLines = 0;
                  while ((n = walker.nextNode())) {
                    if (n.textContent.trim().includes('Emas')) {
                      const r = document.createRange();
                      r.selectNodeContents(n);
                      emasLines = r.getClientRects().length;
                    }
                  }
                  const sel = document.querySelector('#item-1 select');
                  const selCS = sel ? getComputedStyle(sel) : null;
                  return { emasLines, selWhiteSpace: selCS?.whiteSpace, selOverflow: selCS?.overflow };
                }"""
            )
            assert h3_metrics["emasLines"] == 1, f"Mobile Emas heading wrapped vertically: {h3_metrics}"
            assert h3_metrics["selWhiteSpace"] == "nowrap" and h3_metrics["selOverflow"] in ("hidden", "clip"), h3_metrics
            if os.environ.get("QA_SHOTS"):
                pm.locator("#item-1").scroll_into_view_if_needed()
                pm.screenshot(path=str(Path(os.environ["QA_SHOTS"]) / "u1-u2-emas-mobile.png"))

            for route in ("/#referensi", "/#panduan"):
                pm.goto(url + route)
                pm.locator(".tabs").wait_for()
                tab_metrics = pm.evaluate(
                    "() => { const t = document.querySelector('.tabs'); return { sw: t.scrollWidth, cw: t.clientWidth }; }"
                )
                assert tab_metrics["sw"] <= tab_metrics["cw"] + 1, (
                    f"Horizontal overflow on {route} .tabs at 375px: {tab_metrics}"
                )
                if os.environ.get("QA_SHOTS"):
                    slug = route.strip("/#")
                    pm.screenshot(path=str(Path(os.environ["QA_SHOTS"]) / f"u3-{slug}-mobile.png"))

            pm.close()
            p.close()
            b.close()
    finally:
        proc.terminate()
        proc.wait(timeout=10)
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    test_backend_contracts_and_wording()
    test_browser_qa_round()
    print("PASS test_qa_round")
