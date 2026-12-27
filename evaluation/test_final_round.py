"""TDD regression suite for FINAL ROUND fixes (logic, UX, layout, performance)."""

from decimal import Decimal
import json
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

from evaluation.test_guided import sample
from evaluation.test_master_and_acceptance import master_case
from playwright.sync_api import sync_playwright
from zakat.reasoner import evaluate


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


def _start_isolated_server():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    url = f"http://127.0.0.1:{port}"
    tmp_dir = tempfile.mkdtemp(prefix="mizan-final-")
    token = "final-round-token"
    env = dict(os.environ, ZAKAT_ADMIN_TOKEN=token, ZAKAT_DB=str(Path(tmp_dir) / "final.sqlite3"))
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
    raise RuntimeError("Could not start test server")


def test_backend_logic_and_assets():
    # 1. CUSTODY item must not have personal basis 20M or nisab shortfall recommendation ("kurang Rp107.500.000")
    r_master = evaluate(master_case())
    by_member = {m: a for a in r_master["assessments"] for m in a["group_member_ids"]}
    custody = by_member["asset-custody"]
    nisab_crit = next(c for c in custody["criteria"] if c["criterion_id"] == "nisab")
    assert custody["decision_status"] == "NOT_ESTABLISHED"
    assert custody["calculations"][0]["basis"]["value"] == "0", custody["calculations"][0]
    assert "shortfall" not in nisab_crit["evidence"]["derived_facts"], nisab_crit["evidence"]
    assert "kurang" not in nisab_crit["evidence"]["reason"].lower(), nisab_crit["evidence"]["reason"]
    assert all("kurang" not in act.lower() for act in custody["evidence"]["recommendations"]), custody["evidence"]["recommendations"]

    # 2. Single salary assessment without prior paid amount must not ask user to match prior payments
    inc_case = {
        "guided": {
            "date": "2026-12-14",
            "items": [
                {
                    "module": "INC",
                    "kind": "SALARY",
                    "amount": "10000000",
                    "receipt_status": "RECEIVED",
                    "received": "2026-12-14",
                    "complete": "TRUE",
                    "lawful": "LAWFUL",
                }
            ],
        }
    }
    from zakat.service import execute_task
    r_inc = execute_task("T3", inc_case)
    inc_a = r_inc["assessments"][0]
    assert Decimal(inc_a["calculations"][0]["raw_result"]["value"]) == Decimal("250000")
    assert all("cocokkan hasil" not in act.lower() for act in inc_a["evidence"]["recommendations"]), inc_a["evidence"]["recommendations"]
    assert "sebelum pengurang pembayaran" not in inc_a["summary"].lower(), inc_a["summary"]

    # 3. Performance & design hygiene checks on static assets / CSS
    hero_png = Path("web/landscape.png")
    hero_webp = Path("web/landscape.webp")
    min_hero_size = min(p.stat().st_size for p in (hero_png, hero_webp) if p.exists())
    assert min_hero_size <= 250_000, f"Hero asset still too large ({min_hero_size} bytes)"

    client_ts = Path("web/client.ts").read_text(encoding="utf-8")
    assert 'fetch("/knowledge.json")' in client_ts and "hosted ?" not in client_ts.split("export const load")[1].split(";")[0], (
        "load() should read static /knowledge.json first even in local mode"
    )

    css_text = Path("web/style.css").read_text(encoding="utf-8")
    assert "overscroll-behavior: contain" in css_text, "Modal dialog missing overscroll-behavior: contain"
    assert "prefers-reduced-motion" in css_text, "CSS missing prefers-reduced-motion handling"

    # Zero side-tab warnings from impeccable detect
    impeccable_cmd = Path.home() / ".agents" / "skills" / "impeccable" / "scripts" / ("impeccable.cmd" if sys.platform.startswith("win") else "impeccable")
    if impeccable_cmd.exists():
        res = subprocess.run([str(impeccable_cmd), "detect", "--json", "web"], capture_output=True, text=True, check=False)
        data = json.loads(res.stdout)
        warnings = data if isinstance(data, list) else data.get("warnings", [])
        side_tabs = [w for w in warnings if isinstance(w, dict) and w.get("rule") == "side-tab"]
        assert not side_tabs, f"AI-slop side-tab warnings remain: {side_tabs}"


def test_browser_ux_and_layout():
    base_url, proc, tmp_dir, admin_token = _start_isolated_server()
    try:
        with sync_playwright() as pw:
            b = _launch_browser(pw)
            p = b.new_page(viewport={"width": 1366, "height": 860})
            p.set_default_timeout(20000)

            # 1. Public top header nav must NOT promote Ruang operator button
            p.goto(base_url)
            header_operator = p.locator("header").get_by_text("Ruang operator", exact=False)
            assert header_operator.count() == 0, "Ruang operator still prominent in public header"

            # 2. Sticky summary submit CTA stays inside 1366x860 viewport even with 8 Master Case items
            p.goto(base_url + "/#penilaian/studi-kasus")
            submit_btn = p.locator("aside.summary button.btn.full")
            submit_btn.wait_for()
            box = submit_btn.bounding_box()
            assert box is not None and box["y"] + box["height"] <= 860, f"Submit CTA pushed off-screen on 1366x860: {box}"

            # 3. Master Case result surfaces established Rp250.000 and does NOT misfire dhammul-amwal on custody
            with p.expect_response(lambda r: r.url.endswith("/v1/tasks/T3"), timeout=90000) as pending:
                submit_btn.click()
            assert pending.value.ok
            p.get_by_text("Ringkasan keputusan menyeluruh", exact=True).wait_for()
            summary_box = p.locator(".obligation-summary").first
            summary_box.wait_for()
            summary_txt = summary_box.inner_text()
            assert "Rp250.000" in summary_txt, f"Established Rp250.000 hidden in ObligationSummary: {summary_txt}"
            body_txt = p.locator("main").inner_text()
            assert "masing-masing berstatus belum mencapai nisab" not in body_txt, "False-positive dhammul-amwal advisory on custody!"

            # 4. #riwayat shows loading state instead of flashing "Belum ada hasil" when API is delayed
            delayed = []
            def hold_runs(route):
                delayed.append(route)
            p.route("**/v1/runs*", hold_runs)
            p.goto(base_url + "/#riwayat")
            p.get_by_text("Memuat riwayat penilaian", exact=False).wait_for(timeout=5000)
            for rt in delayed:
                rt.fulfill(status=200, content_type="application/json", body='[]')
            p.unroute("**/v1/runs*")
            p.get_by_text("Belum ada hasil", exact=False).wait_for(timeout=5000)

            # 5. CORP defaults to GREGORIAN without % bias in select option text
            p.goto(base_url + "/#penilaian/CORP")
            card = p.locator("#item-1")
            card.locator("details.form-details > summary").click()
            assert card.locator('[data-field="calendar_basis"]').input_value() == "GREGORIAN"
            cal_opts = card.locator('[data-field="calendar_basis"] option').all_inner_texts()
            assert all("%" not in txt for txt in cal_opts), f"Rate-bias percentage in dropdown option: {cal_opts}"
            assert card.get_by_text("Pakai acuan simulasi", exact=False).count() == 1, "Fallback chip should exist when no Admin price is seeded"

            # 6. Once official Admin GOLD_MAAL price is active, stale simulation chip must be suppressed
            req = urllib.request.Request(
                base_url + "/v1/operator/prices",
                method="POST",
                headers={"Content-Type": "application/json", "Authorization": f"Bearer {admin_token}"},
                data=json.dumps({
                    "commodity": "GOLD_MAAL",
                    "region_code": "ID-NASIONAL",
                    "value_idr": "2442000",
                    "valid_from_int": 20260101,
                    "valid_until_int": 20280101,
                    "source_name": "Antam 24K Resmi",
                }).encode("utf-8"),
            )
            with urllib.request.urlopen(req, timeout=5) as resp:
                assert resp.status == 201
            p.reload()
            card = p.locator("#item-1")
            card.get_by_text("Emas 24K", exact=False).wait_for(timeout=10000)
            assert card.get_by_text("Pakai acuan simulasi", exact=False).count() == 0, "Stale simulation chip rendered alongside active official gold price"

            p.close()
            b.close()
    finally:
        proc.terminate()
        proc.wait(timeout=10)
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    test_backend_logic_and_assets()
    test_browser_ux_and_layout()
    print("PASS test_final_round")
