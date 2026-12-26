"""Run the Indonesian web forms one-by-one, keeping user-visible evidence for each."""

import json
from decimal import Decimal
from pathlib import Path
import sys
import traceback

from evaluation.browser_e2e import _ensure_server, _launch_browser, sync_playwright
from evaluation.test_trace_consultation import validate
from evaluation.test_explanations import verify_links

OUT = Path("reports/web-reasoning")
DAY = "2026-12-15"
HELD = "2025-01-01"
NEW = "2026-12-01"
GOLD = "1500000"
fit = dict(unit="KG_FOOD", location="JKT_1447", dependents="2", surplus_declared="TRUE")
salary = dict(kind="SALARY", amount="10000000", received=DAY)
gold = dict(kind="GOLD", purpose="SAVING", amount="100", purity="0,9", held=HELD)
silver = dict(gold, kind="SILVER", amount="600", purity="1")
other = dict(kind="OTHER_PRECIOUS_METAL", purpose="SAVING", amount="160000000", price=GOLD, held=HELD)
bank = dict(kind="BANK_BALANCE", amount="150000000", custody_amount="5000000", price=GOLD,
            held=HELD, balance_reset="ALWAYS_ABOVE")
stock = dict(kind="SHARE", intent="TRADING", sector="TRADE", shares="150", issuer="FALSE",
             amount="100000000", price=GOLD, held=NEW)
invest = dict(stock, intent="LONG_TERM", sector="SERVICES", held=HELD, amount="500000000", net_profit="160000000")
trade = dict(balance_mode="COMPONENTS", inventory="150000000", operating_cash="60000000",
             receivables="40000000", fixed_operational="120000000", debt="50000000", due="2026-12-31",
             price=GOLD, held=HELD)
rice = dict(kind="PADDY", amount="653", harvested_on=DAY, irrigation="NATURAL_ONLY")
goats = dict(kind="GOAT", amount="40", purpose="BREEDING", husbandry="PUBLIC_GRAZING", held=HELD)
fish = dict(kind="CAPTURE", amount="200000000", price=GOLD)
mine = dict(mineral="Bijih besi", rights="DOCUMENTED", amount="300000000", price=GOLD, held=HELD)
goods = dict(kind="MANUFACTURING", amount="300000000", debt="0", price=GOLD, held=HELD)
service = dict(kind="BUSINESS_SERVICE", amount="20000000", debt="0", paddy="8000", held=HELD)
find = dict(kind="OLD_DEPOSIT", land_ownership="OWN_LAND", identifiable_owner="FALSE",
            rights="DOCUMENTED", heritage="FALSE", amount="10000000")

# ID, module, category, description, actual UI fields, expected amount (None = unresolved), key visible text.
CASES = [
    ("fitrah", "FIT", "fitrah", "Fitrah · diri sendiri dan dua tanggungan", fit, "7.5", "3 jiwa"),
    ("gaji", "INC", "income", "Penghasilan · gaji Rp10 juta", salary, "250000", "Rp7.640.144"),
    ("emas", "MET", "gold", "Emas · 100 g dengan kemurnian 90%", gold, "2.25", "90 g"),
    ("perak", "MET", "silver", "Perak · 600 g murni", silver, "15", "595 g"),
    ("logam", "MET", "otherMetal", "Logam mulia lain · Rp160 juta", other, "4000000", "Rp127.500.000"),
    ("tabungan", "MON", "money", "Tabungan · Rp150 juta termasuk titipan Rp5 juta", bank, "3625000", "Rp145.000.000"),
    ("saham", "MON", "securities", "Saham jual beli · Rp100 juta selama 14 hari", stock, "0", "78,43%"),
    ("investasi", "MON", "securities", "Saham jasa · laba hak pemegang Rp160 juta", invest, "4000000", "Rp160.000.000"),
    ("niaga", "TRD", "trade", "Perniagaan · komponen lancar dan utang usaha", trade, "5000000", "Rp200.000.000"),
    ("gabah", "AGR", "agriculture", "Pertanian · 653 kg gabah tadah hujan", rice, "65.3", "653 kg"),
    ("irigasi", "AGR", "agriculture", "Pertanian · 653 kg dengan irigasi berbiaya", dict(rice, irrigation="PAID_ONLY"), "32.65", "653 kg"),
    ("ternak", "LIV", "livestock", "Peternakan · 40 kambing gembala", goats, "1", "40 ekor"),
    ("ikan", "FSH", "fishery", "Perikanan · tangkapan Rp200 juta", fish, "5000000", "Rp127.500.000"),
    ("tambang", "MIN", "mining", "Pertambangan · hasil Rp300 juta", mine, "7500000", "Rp127.500.000"),
    ("barang", "IND", "industrialGoods", "Industri barang · aktiva Rp300 juta", goods, "7500000", "Rp127.500.000"),
    ("jasa", "IND", "industrialService", "Industri jasa · aktiva Rp20 juta, gabah Rp8.000/kg", service, "500000", "Rp5.224.000"),
    ("rikaz", "RIK", "rikaz", "Rikaz · hak atas temuan Rp10 juta", find, "2000000", "20%"),
    ("fitrah-kurang", "FIT", "fitrah", "Fitrah · kebutuhan lebih besar dari persediaan",
     dict(fit, surplus_declared="UNKNOWN", stock="2", needs="5"), "0", "surplus"),
    ("gaji-kecil", "INC", "income", "Penghasilan · baru Rp6 juta bulan ini", dict(salary, amount="6000000"), None, "Rp6.000.000"),
    ("emas-baru", "MET", "gold", "Emas · 60 g murni selama 14 hari", dict(gold, amount="60", purity="1", held=NEW), "0", "14 hari"),
    ("perak-baru", "MET", "silver", "Perak · 600 g selama 14 hari", dict(silver, held=NEW), "0", "14 hari"),
    ("logam-harga", "MET", "otherMetal", "Logam mulia lain · harga emas belum diketahui", dict(other, price=""), None, "harga emas"),
    ("logam-ribu", "MET", "otherMetal", "Logam mulia lain · Rp160 ribu", dict(other, amount="160.000"), "0", "Rp160.000"),
    ("emas-kadar", "MET", "gold", "Emas · kadar kemurnian belum diketahui", dict(gold, purity=""), None, "kemurnian"),
    ("saldo-riwayat", "MON", "money", "Tabungan · tanpa bukti kontinuitas", dict(bank, balance_reset="NONE"), None, "kontinuitas"),
    ("saldo-titipan", "MON", "money", "Tabungan · Rp100 juta termasuk titipan Rp5 juta, 14 hari",
     dict(bank, amount="100000000", held=NEW, balance_reset="NONE"), "0", "Rp95.000.000"),
    ("tujuan", "MON", "securities", "Saham · tujuan belum diketahui", dict(stock, intent="UNKNOWN"), None, "tujuan"),
    ("niaga-baru", "TRD", "trade", "Perniagaan · waktu baru 14 hari", dict(trade, held=NEW), "0", "14 hari"),
    ("gabah-kurang", "AGR", "agriculture", "Pertanian · panen 600 kg", dict(rice, amount="600"), "0", "53 kg"),
    ("ternak-kurang", "LIV", "livestock", "Peternakan · 39 kambing", dict(goats, amount="39"), "0", "1 ekor"),
    ("ikan-kurang", "FSH", "fishery", "Perikanan · Rp100 juta", dict(fish, amount="100000000"), "0", "Rp27.500.000"),
    ("tambang-baru", "MIN", "mining", "Pertambangan · Rp100 juta selama 14 hari", dict(mine, amount="100000000", held=NEW), "0", "14 hari"),
    ("barang-kurang", "IND", "industrialGoods", "Industri barang · aktiva Rp100 juta", dict(goods, amount="100000000"), "0", "Rp27.500.000"),
    ("jasa-kurang", "IND", "industrialService", "Industri jasa · aktiva Rp5 juta", dict(service, amount="5000000"), "0", "Rp224.000"),
    ("rikaz-sengketa", "RIK", "rikaz", "Rikaz · hak masih disengketakan", dict(find, rights="DISPUTED"), None, "hak"),
]


def fill(page, name, value):
    field = page.locator(f'#item-1 [data-field="{name}"]')
    field.wait_for(state="attached")
    if not field.is_visible():
        field.locator("xpath=ancestor::details[1]/summary").click()
    if field.evaluate("el => el.tagName") == "SELECT":
        field.select_option(value)
    else:
        field.fill(value)


def capture(page, url, case, record):
    key, module, category, title, fields, expected, keyword = case
    page.goto(f"{url}/#penilaian/{module}")
    page.get_by_label("Tanggal penilaian (WIB)").fill("2026-03-21" if module == "FIT" else DAY)
    for name, value in fields.items():
        fill(page, name, value)
    page.screenshot(path=OUT / f"{key}-input.jpg", full_page=True, quality=77)
    with page.expect_response(lambda r: r.url.endswith("/v1/tasks/T3"), timeout=120000) as pending:
        page.get_by_role("button", name="Jalankan penilaian").click()
    response = pending.value
    record.update(request=response.request.post_data_json, result=response.json())
    assert response.ok, response.text()[:400]
    result = record["result"]
    page.get_by_text("Ringkasan keputusan menyeluruh", exact=True).wait_for()
    record["screen"] = page.locator("main").inner_text()
    card = page.locator("section.result").first
    card.wait_for()
    record["decision"] = card.inner_text()
    page.screenshot(path=OUT / f"{key}-hasil.jpg", full_page=True, quality=83)
    for label, part in [("Syarat yang diperiksa", "criteria"), ("Dasar keputusan dan rujukan", "sources")]:
        toggle = card.get_by_text(label, exact=True)
        toggle.click()
        record[part] = toggle.locator("..").inner_text()
    page.screenshot(path=OUT / f"{key}-bukti.jpg", full_page=True, quality=80)
    record["expanded"] = card.inner_text()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Luapan horizontal"
    validate(result)
    verify_links(result)
    a, = result["assessments"]
    assert a["category_id"] == category, a["category_id"]
    assert keyword.casefold() in record["expanded"].casefold(), keyword
    for c in a["criteria"]:
        assert c["evidence"]["reason"] in record["criteria"], c["evidence"]["reason"]
    assert a["evidence"]["method"] in record["decision"]
    assert all(x in record["screen"] for x in a["evidence"]["recommendations"])
    assert "Buka sumber" in record["sources"]
    if expected is None:
        assert a["decision_status"] == "UNDETERMINED" and not a["calculations"]
        assert "Rp0" not in record["decision"]
    else:
        assert a["decision_status"] == ("NOT_ESTABLISHED" if expected == "0" else "ESTABLISHED")
        calc, = a["calculations"]
        assert Decimal(calc["raw_result"]["value"]) == Decimal(expected), calc["raw_result"]
        record["amount"] = card.locator(".amount > strong").first.inner_text()
        assert record["amount"] in record["decision"]
    if key in ("gabah", "irigasi"):
        rate = "P10" if key == "gabah" else "P11"
        assert any(f"applicableRate → {rate}" in f["assertion"] for f in a["evidence"]["inferred_facts"])
    if key == "tujuan":
        assert a["category_policy_id"] is None and len(result["follow_up_questions"]) == 1


def run(selected):
    OUT.mkdir(parents=True, exist_ok=True)
    assert set(selected) <= {c[0] for c in CASES}
    url, proc = _ensure_server()
    failed = []
    try:
        with sync_playwright() as pw:
            browser = _launch_browser(pw)
            for case in CASES:
                key, module, category, title, *_ = case
                if selected and key not in selected:
                    continue
                record = dict(key=key, title=title, module=module, browser=browser.version)
                page = browser.new_page(viewport={"width": 1366, "height": 900})
                page.set_default_timeout(7000)
                try:
                    capture(page, url, case, record)
                    record["status"] = "PASS"
                except Exception as exc:
                    record.update(status="FAIL", error=traceback.format_exc())
                    failed.append(key)
                    print(str(exc)[:180])
                    page.screenshot(path=OUT / f"{key}-error.jpg", full_page=True)
                finally:
                    page.close()
                (OUT / f"{key}.json").write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
                print(record["status"], key, record.get("amount", ""), flush=True)
            browser.close()
    finally:
        if proc:
            proc.terminate()
            proc.wait(timeout=10)
    assert not failed, failed


if __name__ == "__main__":
    run(sys.argv[1:])
