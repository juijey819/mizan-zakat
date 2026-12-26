"""Verification suite for Zakat Knowledge Center, dynamic parameter sync, and metal input fixes."""

from copy import deepcopy

from zakat.education import build_education
from zakat.forms import _normalize_number, guided
from zakat.kb import LIVESTOCK, METHODS, PARAMETERS, PASSAGES, SOURCES
from zakat.service import catalog, execute_task


def verify():
    cat = catalog()
    ed = cat["education"]

    assert len(ed["concepts"]) == 16, f"Expected 16 concepts, got {len(ed['concepts'])}"
    assert len(ed["categories"]) == 13, f"Expected 13 categories, got {len(ed['categories'])}"
    assert len(ed["comparison_examples"]) == 9, f"Expected 9 comparison examples, got {len(ed['comparison_examples'])}"
    assert len(ed["dashboard_faq_ids"]) == 6

    concept_ids = {c["id"] for c in ed["concepts"]}
    cat_ids = {c["id"] for c in ed["categories"]}
    assert "perusahaan" in cat_ids
    topic_ids = concept_ids | cat_ids

    for fid in ed["dashboard_faq_ids"]:
        assert fid in concept_ids, f"Missing dashboard FAQ id: {fid}"

    required_cat_fields = [
        "pengertian",
        "objek_termasuk",
        "objek_terkecuali",
        "syarat_kewajiban",
        "nisab",
        "haul_waktu",
        "kadar",
        "metode_perhitungan",
        "contoh_wajib",
        "contoh_belum_wajib",
        "contoh_khusus",
        "kesalahan_umum",
        "perbedaan_fikih",
        "sources",
        "passages",
        "cta",
    ]
    for c in ed["categories"]:
        for key in required_cat_fields:
            assert c.get(key), f"Category {c['id']} missing {key}"
        for p in c["parameters"]:
            assert p["parameter_id"] in PARAMETERS
        for s in c["sources"]:
            assert s["source_id"] in SOURCES
        for ps in c["passages"]:
            assert ps["passage_id"] in PASSAGES

    for ex in ed["comparison_examples"]:
        assert ex["is_hypothetical_simulation"] is True
        assert ex["topic_id"] in topic_ids, f"Invalid topic_id {ex['topic_id']} in {ex['id']}"

    for fk, fh in ed["contextual_help"]["fields"].items():
        assert fh["topic_id"] in topic_ids, f"Invalid topic_id {fh['topic_id']} for field {fk}"
        for pid in fh["parameter_ids"]:
            assert pid in PARAMETERS

    for ck, ch in ed["contextual_help"]["criteria"].items():
        assert ch["topic_id"] in topic_ids, f"Invalid topic_id {ch['topic_id']} for criterion {ck}"

    # Verify dynamic propagation: mutating versioned KB parameters updates generated text automatically.
    patched = deepcopy(PARAMETERS)
    patched["P26"]["value_decimal"] = "9000000"
    patched["P25"]["value_decimal"] = "108000000"
    patched["P01"]["value_decimal"] = "100"
    mutated = build_education(patched, LIVESTOCK, SOURCES, PASSAGES, METHODS)
    m_inc = next(c for c in mutated["categories"] if c["id"] == "penghasilan")
    assert "Rp9.000.000" in m_inc["nisab"]
    assert "Rp108.000.000" in m_inc["nisab"]
    assert "Rp7.640.144" not in m_inc["nisab"]
    m_nisab = next(c for c in mutated["concepts"] if c["id"] == "apa-itu-nisab")
    assert "100 gram" in m_nisab["example"]
    assert "85 gram" not in m_nisab["example"]

    # Verify OTHER_PRECIOUS_METAL thousand parsing & missing gold price guard (no Rp85 threshold).
    assert _normalize_number("160.000", "amount", "MET", "OTHER_PRECIOUS_METAL") == "160000"
    assert _normalize_number("160 jt", "amount", "MET", "OTHER_PRECIOUS_METAL") == "160000000"
    assert _normalize_number("85.5", "amount", "MET", "GOLD") == "85.5"

    missing_gold_price = execute_task(
        "T3",
        {
            "guided": {
                "date": "2026-12-15",
                "muslim": "TRUE",
                "age": "ADULT",
                "items": [
                    {
                        "module": "MET",
                        "kind": "OTHER_PRECIOUS_METAL",
                        "purpose": "SAVING",
                        "amount": "160.000.000",
                        "held": "2025-01-01",
                        "owner": "OWN",
                        "lawful": "LAWFUL",
                        "continuous": "TRUE",
                        "complete": "TRUE",
                    }
                ],
            }
        },
    )
    a_other = missing_gold_price["assessments"][0]
    assert a_other["decision_status"] == "UNDETERMINED"
    assert not a_other["calculations"]
    nisab_c = next(c for c in a_other["criteria"] if c["criterion_id"] == "nisab")
    assert nisab_c["threshold"] is None or nisab_c["threshold"]["unit"] != "IDR"
    assert "Rp85" not in str(missing_gold_price)

    missing_purity = execute_task(
        "T3",
        {
            "guided": {
                "date": "2026-12-15",
                "muslim": "TRUE",
                "age": "ADULT",
                "items": [
                    {
                        "module": "MET",
                        "kind": "GOLD",
                        "purpose": "SAVING",
                        "amount": "100",
                        "held": "2025-01-01",
                        "owner": "OWN",
                        "lawful": "LAWFUL",
                        "continuous": "TRUE",
                        "complete": "TRUE",
                    }
                ],
            }
        },
    )
    assert any("purity" in q["question_id"] for q in missing_purity["follow_up_questions"])

    # Sanity-check Indonesian form normalization creates positive IDR valuation for OTHER_PRECIOUS_METAL "160.000".
    normalized_case = guided(
        {
            "date": "2026-12-15",
            "muslim": "TRUE",
            "age": "ADULT",
            "items": [
                {
                    "module": "MET",
                    "kind": "OTHER_PRECIOUS_METAL",
                    "purpose": "SAVING",
                    "amount": "160.000",
                    "price": "1.500.000",
                    "held": "2025-01-01",
                    "owner": "OWN",
                    "lawful": "LAWFUL",
                    "continuous": "TRUE",
                    "complete": "TRUE",
                }
            ],
        }
    )
    assert normalized_case["assets"][0]["valuation"]["amount"]["value"] == "160000"

    # Livestock PMA strict text study case (BUFFALO 50 head under PMA_69_2015) vs default Indonesian BAZNAS_FIQH active.
    buffalo_res = execute_task(
        "T3",
        {
            "guided": {
                "date": "2026-12-15",
                "muslim": "TRUE",
                "age": "ADULT",
                "items": [
                    {
                        "module": "LIV",
                        "kind": "BUFFALO",
                        "livestock_standard": "PMA_69_2015",
                        "amount": "50",
                        "husbandry": "PUBLIC_GRAZING",
                        "purpose": "BREEDING",
                        "held": "2025-05-08",
                        "owner": "OWN",
                        "lawful": "LAWFUL",
                        "continuous": "TRUE",
                        "complete": "TRUE",
                    }
                ],
            }
        },
    )
    assert buffalo_res["assessments"][0]["decision_status"] == "ESTABLISHED"
    assert buffalo_res["assessments"][0]["status"] == "REVIEW_REQUIRED"
    liv_issue = next(i for i in buffalo_res["issues"] if i["code"] == "LIVESTOCK_SCHEDULE_REVIEW")
    assert liv_issue.get("assessment_id") == buffalo_res["assessments"][0]["assessment_id"]
    assert "kerbau" in liv_issue["message"].lower()
    assert "musinnah" in liv_issue["message"].lower() and "ahli" in liv_issue["message"].lower()
    assert "120" not in liv_issue["message"]

    # Default guided LIV (omitting muslim/age/livestock_standard) calculates Sapi directly under BAZNAS_FIQH!
    cattle_default_res = execute_task(
        "T3",
        {
            "guided": {
                "date": "2026-12-15",
                "items": [
                    {
                        "module": "LIV",
                        "kind": "CATTLE",
                        "amount": "35",
                        "husbandry": "PUBLIC_GRAZING",
                        "purpose": "BREEDING",
                        "held": "2025-01-01",
                        "owner": "OWN",
                        "lawful": "LAWFUL",
                        "continuous": "TRUE",
                        "complete": "TRUE",
                    }
                ],
            }
        },
    )
    assert cattle_default_res["assessments"][0]["decision_status"] == "ESTABLISHED"
    assert cattle_default_res["assessments"][0]["calculations"][0]["raw_result"]["value"] == "1"
    assert cattle_default_res["assessments"][0]["calculations"][0]["raw_result"]["species"] == "CATTLE"

    inc_help = ed["contextual_help"]["criteria"]["income:nisab"]
    assert "emas" not in inc_help["next_step"].lower() and "91.681.728" in inc_help["next_step"]

    print("PASS test_education + dynamic KB consistency + otherMetal/purity/livestock fixes!")


if __name__ == "__main__":
    verify()
