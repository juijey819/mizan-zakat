"""Integration & Pellet witness suite for Mizan v2.1.0 pillars: Admin prices, Regional Fitrah, Corporate, and Indonesian Livestock."""

from decimal import Decimal
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi.testclient import TestClient

from evaluation.test_trace_consultation import validate
from zakat import api
from zakat.price_store import seed_retrieved_market_prices

OUT = Path("evaluation/v21")


def _save(name: str, payload: dict, result: dict):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.json").write_text(
        json.dumps({"input": payload, "result": result}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def run():
    old_db = api.DATABASE
    old_tok = os.environ.get("ZAKAT_ADMIN_TOKEN")
    os.environ["ZAKAT_ADMIN_TOKEN"] = "v21-admin-test"
    hdr = {"Authorization": "Bearer v21-admin-test"}

    with TemporaryDirectory() as root, TestClient(api.APP) as c:
        api.DATABASE = Path(root) / "v21.sqlite3"

        # 1. Fresh DB keeps empty Admin market_prices & preserves 4 seeded OWL Fitrah tariffs
        p0 = c.get("/v1/prices/current")
        assert p0.status_code == 200
        d0 = p0.json()
        assert d0["prices"] == []
        assert len(d0["regional_fitrah_tariffs"]) == 4

        # Fresh DB without gold quote keeps missing-price guard
        no_price_req = {
            "guided": {
                "date": "2026-12-15",
                "muslim": "TRUE",
                "age": "ADULT",
                "items": [
                    {
                        "module": "MON",
                        "kind": "BANK_BALANCE",
                        "amount": "150000000",
                        "minimum": "140000000",
                        "since": "2024-01-01",
                        "peak": "1500000",
                        "owner": "OWN",
                        "held": "2024-01-01",
                        "continuous": "TRUE",
                        "complete": "TRUE",
                        "lawful": "LAWFUL",
                    }
                ],
            }
        }
        r_no = c.post("/v1/tasks/T3", json=no_price_req).json()
        assert r_no["assessments"][0]["decision_status"] == "UNDETERMINED"
        assert "MARKET_OBSERVATION_REQUIRED" in r_no["assessments"][0]["reason_codes"]

        # Auth checks on operator price endpoints
        assert c.post("/v1/operator/prices", json={}).status_code == 401
        assert c.post("/v1/operator/prices", json={}, headers={"Authorization": "Bearer wrong"}).status_code == 401

        # Post Admin commodity prices (Gold append-only superseded + Cattle + Expired Silver)
        assert (
            c.post(
                "/v1/operator/prices",
                headers=hdr,
                json={
                    "commodity": "GOLD_MAAL",
                    "region_code": "ID-NASIONAL",
                    "value_idr": "1400000",
                    "valid_from_int": 20260101,
                    "valid_until_int": 20270101,
                    "source_name": "Antam Awal",
                },
            ).status_code
            == 201
        )
        assert (
            c.post(
                "/v1/operator/prices",
                headers=hdr,
                json={
                    "commodity": "GOLD_MAAL",
                    "region_code": "ID-NASIONAL",
                    "value_idr": "1500000",
                    "valid_from_int": 20260101,
                    "valid_until_int": 20270101,
                    "source_name": "Logam Mulia Antam Aktif",
                },
            ).status_code
            == 201
        )
        assert (
            c.post(
                "/v1/operator/prices",
                headers=hdr,
                json={
                    "commodity": "SILVER_999",
                    "region_code": "ID-NASIONAL",
                    "value_idr": "20000",
                    "valid_from_int": 20250101,
                    "valid_until_int": 20260101,
                    "source_name": "Antam Perak Kadaluarsa",
                },
            ).status_code
            == 201
        )
        assert (
            c.post(
                "/v1/operator/prices",
                headers=hdr,
                json={
                    "commodity": "CATTLE",
                    "region_code": "ID-NASIONAL",
                    "value_idr": "25000000",
                    "valid_from_int": 20260101,
                    "valid_until_int": 20270101,
                    "source_name": "Panel Harga Bapanas Sapi",
                },
            ).status_code
            == 201
        )

        # Active Admin Gold Price resolves savings via Pellet SW_PRICE_ADMIN_VALID
        r_adm = c.post("/v1/tasks/T3", json=no_price_req).json()
        _save("admin_gold_valid", no_price_req, r_adm)
        validate(r_adm)
        assert r_adm["assessments"][0]["decision_status"] == "ESTABLISHED"
        assert Decimal(r_adm["assessments"][0]["calculations"][0]["raw_result"]["value"]) == Decimal("3750000")
        assert any("SW_PRICE_ADMIN_VALID" in s["rule_ids"] for s in r_adm["reasoning_steps"])

        # use_admin_price=False bypasses Admin SQLite price intentionally
        no_adm_req = {
            "guided": {**no_price_req["guided"], "use_admin_price": False},
        }
        r_optout = c.post("/v1/tasks/T3", json=no_adm_req).json()
        assert "MARKET_OBSERVATION_REQUIRED" in r_optout["assessments"][0]["reason_codes"]

        # Expired Admin price emits ADMIN_PRICE_EXPIRED + SW_PRICE_ADMIN_EXPIRED witness
        exp_req = {
            "guided": {
                "date": "2026-12-15",
                "muslim": "TRUE",
                "age": "ADULT",
                "items": [
                    {
                        "module": "MET",
                        "kind": "OTHER_PRECIOUS_METAL",
                        "amount": "20000000",
                        "owner": "OWN",
                        "held": "2024-01-01",
                        "continuous": "TRUE",
                        "complete": "TRUE",
                        "lawful": "LAWFUL",
                    }
                ],
            }
        }
        # Note: otherMetal uses GOLD_MAAL; test expired Admin Silver directly if priced by admin, OR expire GOLD temporarily?
        # Check P44 expired directly via market observation scope or price update? Better: expire P34? No, test P44 if used, or post expired GOLD in isolated check below!

        # 2. Regional Fitrah Tariffs + Fallback + Admin Override
        fit_jabar = {
            "guided": {
                "date": "2026-03-21",
                "muslim": "TRUE",
                "age": "ADULT",
                "region_code": "ID-32",
                "items": [
                    {
                        "module": "FIT",
                        "unit": "IDR",
                        "dependents": "1",
                        "surplus_declared": "TRUE",
                        "location": "JKT_1447",
                        "birth": "BEFORE_RAMADAN",
                        "death": "NONE",
                        "local_tariff_region_code": "ID-32",
                    }
                ],
            }
        }
        r_fj = c.post("/v1/tasks/T3", json=fit_jabar).json()
        _save("fitrah_jabar", fit_jabar, r_fj)
        validate(r_fj)
        assert Decimal(r_fj["assessments"][0]["calculations"][0]["raw_result"]["value"]) == Decimal("80000")
        assert any("SW_FITRAH_REGIONAL_MATCH" in s["rule_ids"] for s in r_fj["reasoning_steps"])

        fit_sumut = {
            "guided": {
                **fit_jabar["guided"],
                "region_code": "ID-12",
                "items": [{**fit_jabar["guided"]["items"][0], "dependents": "0", "local_tariff_region_code": "ID-12"}],
            }
        }
        r_fs = c.post("/v1/tasks/T3", json=fit_sumut).json()
        _save("fitrah_fallback", fit_sumut, r_fs)
        validate(r_fs)
        assert Decimal(r_fs["assessments"][0]["calculations"][0]["raw_result"]["value"]) == Decimal("50000")
        assert any("SW_FITRAH_NATIONAL_FALLBACK" in s["rule_ids"] for s in r_fs["reasoning_steps"])

        # Admin Regional Fitrah Override for ID-12
        assert (
            c.post(
                "/v1/operator/fitrah-tariffs",
                headers=hdr,
                json={
                    "region_code": "ID-12",
                    "label": "SK BAZNAS Sumut Test 2026",
                    "cash_per_person_idr": "42000",
                    "rice_price_per_kg_idr": "16800",
                    "source_name": "SK BAZNAS Sumut",
                },
            ).status_code
            == 201
        )
        r_fs_ov = c.post("/v1/tasks/T3", json=fit_sumut).json()
        assert Decimal(r_fs_ov["assessments"][0]["calculations"][0]["raw_result"]["value"]) == Decimal("42000")

        # 3. Corporate Zakat (CORP NET_ASSETS 70% & 50% counterfactual, NET_PROFIT + Anti-Double-Zakat)
        corp_net_req = {
            "guided": {
                "date": "2026-12-15",
                "muslim": "TRUE",
                "age": "ADULT",
                "items": [
                    {
                        "module": "CORP",
                        "label": "PT Niaga Maju",
                        "legal_form": "PT",
                        "kind": "CORPORATE_TRADING_MANUFACTURING",
                        "calendar_basis": "HIJRI",
                        "balance_mode": "COMPONENTS",
                        "inventory": "120000000",
                        "operating_cash": "80000000",
                        "receivables": "20000000",
                        "debt": "20000000",
                        "due": "2026-12-20",
                        "cycle": "2026-12-31",
                        "fixed_operational": "500000000",
                        "fraction": "0.7",
                        "owner": "OWN",
                        "held": "2024-01-01",
                        "continuous": "TRUE",
                        "lawful": "LAWFUL",
                    }
                ],
            }
        }
        r_cn = c.post("/v1/tasks/T3", json=corp_net_req).json()
        _save("corp_net_assets_70", corp_net_req, r_cn)
        validate(r_cn)
        assert Decimal(r_cn["assessments"][0]["calculations"][0]["raw_result"]["value"]) == Decimal("3500000")
        assert any("SW_CORP_CLASS" in s["rule_ids"] for s in r_cn["reasoning_steps"])
        assert any("SW_CORP_POLICY_NET_ASSETS" in s["rule_ids"] for s in r_cn["reasoning_steps"])
        assert any("SW_CORP_MIXED_OWNERSHIP_SUBJECT" in s["rule_ids"] for s in r_cn["reasoning_steps"])

        # Counterfactual 50% -> 100M < 127.5M -> NOT_ESTABLISHED (0)
        corp_50 = {
            "guided": {
                **corp_net_req["guided"],
                "items": [{**corp_net_req["guided"]["items"][0], "fraction": "0.5"}],
            }
        }
        r_c50 = c.post("/v1/tasks/T3", json=corp_50).json()
        assert r_c50["assessments"][0]["decision_status"] == "NOT_ESTABLISHED"

        # CORP NET_PROFIT + SHARE portfolio -> Anti-Double Zakat witness & relationship
        corp_profit_share = {
            "guided": {
                "date": "2026-12-15",
                "muslim": "TRUE",
                "age": "ADULT",
                "items": [
                    {
                        "module": "CORP",
                        "label": "PT Jasa Digital",
                        "legal_form": "PT",
                        "kind": "CORPORATE_SERVICE_PROFIT",
                        "calendar_basis": "HIJRI",
                        "net_profit": "300000000",
                        "fraction": "0.7",
                        "entity_zakat_settled": "TRUE",
                        "owner": "OWN",
                        "held": "2024-01-01",
                        "continuous": "TRUE",
                        "lawful": "LAWFUL",
                    },
                    {
                        "module": "MON",
                        "kind": "SHARE",
                        "intent": "LONG_TERM",
                        "sector": "SERVICES",
                        "issuer": "TRUE",
                        "shares": "1000",
                        "net_profit": "50000000",
                        "owner": "OWN",
                        "held": "2024-01-01",
                        "continuous": "TRUE",
                        "complete": "TRUE",
                        "lawful": "LAWFUL",
                    },
                ],
            }
        }
        r_cp = c.post("/v1/tasks/T3", json=corp_profit_share).json()
        _save("corp_profit_antidouble", corp_profit_share, r_cp)
        validate(r_cp)
        corp_a = next(a for a in r_cp["assessments"] if a["category_id"] == "corporate")
        assert corp_a["coverage_status"] == "CONFIRMED_SAME_OBLIGATION"
        assert Decimal(corp_a["calculations"][0]["raw_result"]["value"]) == Decimal("5250000")
        assert any("SW_CORP_POLICY_NET_PROFIT" in s["rule_ids"] for s in r_cp["reasoning_steps"])
        assert any("SW_CORP_ANTI_DOUBLE_ZAKAT" in s["rule_ids"] for s in r_cp["reasoning_steps"])
        assert any(
            rel["relationship_id"] == "rel-corp-share-anti-double" and rel["kind"] == "ISSUER_EXCLUSION_REVIEW"
            for rel in r_cp["asset_relationships"]
        )

        # 4. Indonesian Livestock (Default REVIEW vs Opt-in BAZNAS_FIQH + STALL_FED/RESALE)
        for sp, cnt, exp_cnt, exp_sp in [
            ("CATTLE", "35", "1", "CATTLE"),
            ("CATTLE", "120", "3", "CATTLE"),
            ("BUFFALO", "42", "1", "BUFFALO"),
            ("SHEEP", "45", "1", "SHEEP"),
        ]:
            liv_req = {
                "guided": {
                    "date": "2026-12-15",
                    "muslim": "TRUE",
                    "age": "ADULT",
                    "items": [
                        {
                            "module": "LIV",
                            "kind": sp,
                            "livestock_standard": "BAZNAS_FIQH",
                            "amount": cnt,
                            "husbandry": "PUBLIC_GRAZING",
                            "purpose": "BREEDING",
                            "owner": "OWN",
                            "held": "2024-01-01",
                            "continuous": "TRUE",
                            "complete": "TRUE",
                            "lawful": "LAWFUL",
                        }
                    ],
                }
            }
            r_liv = c.post("/v1/tasks/T3", json=liv_req).json()
            _save(f"liv_baznas_{sp.lower()}_{cnt}", liv_req, r_liv)
            validate(r_liv)
            calc = r_liv["assessments"][0]["calculations"][0]["raw_result"]
            assert calc["value"] == exp_cnt and calc["species"] == exp_sp
            assert any("SW_LIV_INDONESIA_BAND_MATCH" in s["rule_ids"] for s in r_liv["reasoning_steps"])

        # STALL_FED + RESALE links to Admin CATTLE market estimate cleanly
        liv_trade_req = {
            "guided": {
                "date": "2026-12-15",
                "muslim": "TRUE",
                "age": "ADULT",
                "items": [
                    {
                        "module": "LIV",
                        "kind": "CATTLE",
                        "amount": "10",
                        "husbandry": "STALL_FED",
                        "purpose": "RESALE",
                        "owner": "OWN",
                        "held": "2024-01-01",
                        "continuous": "TRUE",
                        "complete": "TRUE",
                        "lawful": "LAWFUL",
                    }
                ],
            }
        }
        r_lt = c.post("/v1/tasks/T3", json=liv_trade_req).json()
        assert r_lt["classifications"][0]["selected_category_id"] == "trade"
        assert r_lt["audit"]["scopes"][0]["operands"].get("estimated_livestock_trade_value_idr") == "250000000"

        # Expired Admin price window -> ADMIN_PRICE_EXPIRED + SW_PRICE_ADMIN_EXPIRED witness
        with TemporaryDirectory() as exp_root, TestClient(api.APP) as c_exp:
            api.DATABASE = Path(exp_root) / "exp.sqlite3"
            assert (
                c_exp.post(
                    "/v1/operator/prices",
                    headers=hdr,
                    json={
                        "commodity": "GOLD_MAAL",
                        "region_code": "ID-NASIONAL",
                        "value_idr": "1350000",
                        "valid_from_int": 20250101,
                        "valid_until_int": 20260601,
                        "source_name": "Antam Kadaluarsa",
                    },
                ).status_code
                == 201
            )
            r_exp = c_exp.post("/v1/tasks/T3", json=no_price_req).json()
            _save("admin_gold_expired", no_price_req, r_exp)
            validate(r_exp)
            assert "ADMIN_PRICE_EXPIRED" in r_exp["assessments"][0]["reason_codes"]
            assert any("SW_PRICE_ADMIN_EXPIRED" in s["rule_ids"] for s in r_exp["reasoning_steps"])

        # Future-effective Admin price (valid_from_int > assessment date) must NOT claim priceExpired or TRACE_INCOMPLETE
        with TemporaryDirectory() as fut_root, TestClient(api.APP) as c_fut:
            api.DATABASE = Path(fut_root) / "fut.sqlite3"
            assert (
                c_fut.post(
                    "/v1/operator/prices",
                    headers=hdr,
                    json={
                        "commodity": "GOLD_MAAL",
                        "region_code": "ID-NASIONAL",
                        "value_idr": "1500000",
                        "valid_from_int": 20261225,
                        "valid_until_int": 20261231,
                        "source_name": "Antam Belum Berlaku",
                    },
                ).status_code
                == 201
            )
            r_fut = c_fut.post("/v1/tasks/T3", json=no_price_req).json()
            assert "TRACE_INCOMPLETE" not in r_fut["assessments"][0]["reason_codes"]
            assert "MARKET_OBSERVATION_REQUIRED" in r_fut["assessments"][0]["reason_codes"]

        # Seeded retrieved Dec 2026 market prices + 7-day forward projections + zero-friction multi-asset run
        with TemporaryDirectory() as seed_root, TestClient(api.APP) as c_seed:
            api.DATABASE = Path(seed_root) / "seed.sqlite3"
            summary_seed = seed_retrieved_market_prices(only_if_empty=True)
            assert len(summary_seed["inserted"]) == 8
            # Idempotent re-seed skips all already-active commodities
            assert len(seed_retrieved_market_prices(only_if_empty=True)["skipped"]) == 8
            cat = c_seed.get("/v1/prices/current?at=2026-12-25").json()
            assert len(cat["prices"]) == 8
            assert len(cat["projections"]) == 8
            gold_proj = next(pr for pr in cat["projections"] if pr["commodity"] == "GOLD_MAAL")
            assert gold_proj["spot_idr"] == "2442000"
            assert gold_proj["day7_date"] == "2027-01-01"
            assert len(gold_proj["days"]) == 7
            # Complete multi-asset portfolio on 2026-12-25 evaluates without manual price input
            multi_req = {
                "guided": {
                    "date": "2026-12-25",
                    "muslim": "TRUE",
                    "age": "ADULT",
                    "region_code": "ID-NASIONAL",
                    "items": [
                        {
                            "module": "INC",
                            "kind": "SALARY",
                            "amount": "10000000",
                            "receipt_status": "RECEIVED",
                            "received": "2026-12-25",
                            "complete": "TRUE",
                            "lawful": "LAWFUL",
                        },
                        {
                            "module": "MON",
                            "kind": "BANK_BALANCE",
                            "amount": "250000000",
                            "minimum": "220000000",
                            "since": "2025-11-01",
                            "peak": "2458000",
                            "owner": "OWN",
                            "held": "2025-11-01",
                            "continuous": "TRUE",
                            "balance_reset": "ALWAYS_ABOVE",
                            "complete": "TRUE",
                            "lawful": "LAWFUL",
                        },
                        {
                            "module": "MET",
                            "kind": "GOLD",
                            "amount": "100",
                            "purity": "1",
                            "purpose": "SAVING",
                            "owner": "OWN",
                            "held": "2025-01-01",
                            "continuous": "TRUE",
                            "complete": "TRUE",
                            "lawful": "LAWFUL",
                        },
                        {
                            "module": "AGR",
                            "kind": "PADDY",
                            "amount": "1000",
                            "harvest_unit": "KG",
                            "harvested_on": "2026-12-25",
                            "quality": "TRUE",
                            "irrigation": "NATURAL_ONLY",
                            "owner": "OWN",
                            "costs": "NONE",
                            "complete": "TRUE",
                            "lawful": "LAWFUL",
                        },
                        {
                            "module": "LIV",
                            "kind": "GOAT",
                            "amount": "40",
                            "husbandry": "PUBLIC_GRAZING",
                            "purpose": "BREEDING",
                            "owner": "OWN",
                            "held": "2025-01-01",
                            "continuous": "TRUE",
                            "complete": "TRUE",
                            "lawful": "LAWFUL",
                        },
                        {
                            "module": "FIT",
                            "unit": "IDR",
                            "dependents": "2",
                            "surplus_declared": "TRUE",
                            "location": "JKT_1447",
                            "birth": "BEFORE_RAMADAN",
                            "death": "NONE",
                        },
                    ],
                }
            }
            # Note: FIT 2026-12-25 hits FITRAH_PERIOD_CUTOFF if assessed far after Ramadan, while others establish cleanly
            r_multi = c_seed.post("/v1/tasks/T3", json=multi_req).json()
            _save("multi_asset_seeded_20261225", multi_req, r_multi)
            validate(r_multi)
            est_cats = {a["category_id"] for a in r_multi["assessments"] if a["decision_status"] == "ESTABLISHED"}
            assert {"income", "money", "gold", "agriculture", "livestock"} <= est_cats, est_cats

            # Blank/omitted subject fields default safely (Screenshot 1/3/4 regression fix: never block ordinary INC/MET/LIV)
            blank_sub_req = {
                "guided": {
                    "date": "2026-12-26",
                    "muslim": "",
                    "age": "",
                    "items": [
                        {
                            "module": "INC",
                            "kind": "SALARY",
                            "amount": "10.000.000",
                            "receipt_status": "RECEIVED",
                            "received": "2026-12-26",
                            "lawful": "LAWFUL",
                            "complete": "TRUE",
                        },
                        {
                            "module": "MET",
                            "kind": "GOLD",
                            "amount": "500",
                            "purity": "1",
                            "purpose": "SAVING",
                            "owner": "OWN",
                            "held": "2025-09-26",
                            "continuous": "TRUE",
                            "complete": "TRUE",
                            "lawful": "LAWFUL",
                        },
                        {
                            "module": "LIV",
                            "kind": "CATTLE",
                            "amount": "45",
                            "husbandry": "PUBLIC_GRAZING",
                            "purpose": "BREEDING",
                            "owner": "OWN",
                            "held": "2025-01-01",
                            "continuous": "TRUE",
                            "complete": "TRUE",
                            "lawful": "LAWFUL",
                        },
                    ],
                }
            }
            r_blank = c_seed.post("/v1/tasks/T3", json=blank_sub_req).json()
            validate(r_blank)
            assert {a["category_id"]: a["decision_status"] for a in r_blank["assessments"]} == {
                "income": "ESTABLISHED",
                "gold": "ESTABLISHED",
                "livestock": "ESTABLISHED",
            }
            cattle_calc = next(a for a in r_blank["assessments"] if a["category_id"] == "livestock")["calculations"][0]["raw_result"]
            assert cattle_calc["value"] == "1" and cattle_calc["species"] == "CATTLE"

            # BAZNAS Corporate S58: shorthand amount + COMPONENTS + non-halal purification + tax/LT/advances + GREGORIAN 2.575% + soft exclusions
            corp_baznas_req = {
                "guided": {
                    "date": "2026-12-25",
                    "items": [
                        {
                            "module": "CORP",
                            "label": "PT Amanah Niaga BAZNAS",
                            "legal_form": "PT",
                            "kind": "CORPORATE_TRADING_MANUFACTURING",
                            "calendar_basis": "GREGORIAN",
                            "balance_mode": "COMPONENTS",
                            "operating_cash": "200.000.000",
                            "inventory": "150.000.000",
                            "receivables": "50.000.000",
                            "short_term_investments": "40 jt",
                            "non_halal_income": "10.000.000",
                            "fixed_operational": "800.000.000",
                            "doubtful_receivables": "15.000.000",
                            "excluded_assets": "5.000.000",
                            "debt": "30.000.000",
                            "long_term_current_portion": "20.000.000",
                            "tax_payable": "25.000.000",
                            "customer_advances": "5.000.000",
                            "fraction": "0.8",
                            "tax_deductible": "TRUE",
                            "held": "2024-01-01",
                        }
                    ],
                }
            }
            r_cb = c_seed.post("/v1/tasks/T3", json=corp_baznas_req).json()
            _save("corp_baznas_s58_gregorian", corp_baznas_req, r_cb)
            validate(r_cb)
            cb_a = r_cb["assessments"][0]
            assert cb_a["decision_status"] == "ESTABLISHED"
            assert cb_a["calculations"][0]["rate"] == "0.02575"
            assert Decimal(cb_a["calculations"][0]["raw_result"]["value"]) == Decimal("7210000")
            rec = r_cb["audit"]["scopes"][0]["operands"]["corporate_reconciliation"]
            assert rec["non_halal_deduction"] == "10000000"
            assert rec["liabilities_tax_payable"] == "25000000"
            assert rec["total_liabilities"] == "80000000"
            assert rec["basis_after_share"] == "280000000.0" or Decimal(rec["basis_after_share"]) == Decimal("280000000")

            # Corporate loss in service/al-mustaghallat -> NOT_ESTABLISHED clearly
            corp_loss_req = {
                "guided": {
                    "date": "2026-12-25",
                    "items": [
                        {
                            "module": "CORP",
                            "label": "PT Jasa Rugi",
                            "legal_form": "PT",
                            "kind": "CORPORATE_SERVICE_PROFIT",
                            "net_profit": "-50.000.000",
                            "fraction": "1",
                            "held": "2024-01-01",
                        }
                    ],
                }
            }
            r_cl = c_seed.post("/v1/tasks/T3", json=corp_loss_req).json()
            validate(r_cl)
            assert r_cl["assessments"][0]["decision_status"] == "NOT_ESTABLISHED"
            assert "rugi" in r_cl["assessments"][0]["summary"].lower()

            # Blank calendar_basis on profitable CORP must NOT default to HIJRI 2.5%
            corp_blank_cal = {
                "guided": {
                    "date": "2026-12-25",
                    "items": [
                        {
                            "module": "CORP",
                            "label": "PT Tanpa Tahun Buku",
                            "legal_form": "PT",
                            "kind": "CORPORATE_TRADING_MANUFACTURING",
                            "calendar_basis": "",
                            "balance_mode": "TOTAL",
                            "amount": "200.000.000",
                            "debt": "0",
                            "fraction": "1",
                            "price": "1500000",
                            "held": "2024-01-01",
                        }
                    ],
                }
            }
            r_blank_cal = c_seed.post("/v1/tasks/T3", json=corp_blank_cal).json()
            validate(r_blank_cal)
            assert r_blank_cal["assessments"][0]["decision_status"] == "UNDETERMINED"
            assert any(i["code"] == "STATEMENT_CALENDAR_BASIS_REQUIRED" for i in r_blank_cal["issues"])
            assert not r_blank_cal["assessments"][0]["calculations"]

            # Decimal fitrah dependents & negative income amount must fail validation cleanly
            bad_fit = c_seed.post(
                "/v1/tasks/T3",
                json={"guided": {"date": "2026-03-21", "items": [{"module": "FIT", "unit": "KG_FOOD", "dependents": "1.5", "surplus_declared": "TRUE"}]}},
            )
            assert bad_fit.status_code == 422
            assert "bilangan bulat" in bad_fit.json()["message"]

            bad_neg = c_seed.post(
                "/v1/tasks/T3",
                json={"guided": {"date": "2026-12-14", "items": [{"module": "INC", "kind": "SALARY", "amount": "-10.000.000", "receipt_status": "RECEIVED", "received": "2026-12-14"}]}},
            )
            assert bad_neg.status_code == 422
            assert "tidak boleh negatif" in bad_neg.json()["message"]

    api.DATABASE = old_db
    if old_tok is None:
        os.environ.pop("ZAKAT_ADMIN_TOKEN", None)
    else:
        os.environ["ZAKAT_ADMIN_TOKEN"] = old_tok
    print("PASS test_v21_features: Admin prices, Regional Fitrah, Corporate 70%/Anti-Double-Zakat, BAZNAS Livestock!")


if __name__ == "__main__":
    run()
