"""Append-only SQLite store for Admin commodity prices and regional Fitrah tariffs."""

from contextlib import contextmanager
from datetime import date, datetime, timedelta
from decimal import Decimal
import math
import os
from pathlib import Path
import sqlite3
import sys
from uuid import uuid4
from zoneinfo import ZoneInfo

from .engine import ROOT
from .kb import COMMODITY_INDIVIDUALS, FITRAH_TARIFFS, REGION_BY_CODE

WIB = ZoneInfo("Asia/Jakarta")
COMMODITY_UNITS = {code: unit for code, (_, unit, _) in COMMODITY_INDIVIDUALS.items()}

SEED_VALID_FROM_INT = 20261225
SEED_VALID_UNTIL_INT = 20270102  # Berlaku 25 Des 2026 s.d. 1 Jan 2027 (proyeksi 7 hari)

# Harga acuan nyata yang diambil pada 25 Desember 2026 dari Antam Logam Mulia, Panel Harga Pangan Bapanas, & BAZNAS.
SEED_MARKET_PRICES: tuple[dict, ...] = (
    {
        "commodity": "GOLD_MAAL",
        "unit": "IDR_PER_G_GOLD",
        "region_code": "ID-NASIONAL",
        "value_idr": "2442000",
        "price_role": "SPOT_NISAB",
        "valid_from_int": SEED_VALID_FROM_INT,
        "valid_until_int": SEED_VALID_UNTIL_INT,
        "source_name": "Logam Mulia Antam 24K (25 Des 2026 · Kompas/Suara Surabaya)",
        "source_url": "https://www.logammulia.com/id/harga-emas-hari-ini",
    },
    {
        "commodity": "SILVER_999",
        "unit": "IDR_PER_G_SILVER",
        "region_code": "ID-NASIONAL",
        "value_idr": "29900",
        "price_role": "SPOT_NISAB",
        "valid_from_int": SEED_VALID_FROM_INT,
        "valid_until_int": SEED_VALID_UNTIL_INT,
        "source_name": "Perak Murni Antam 999 (25 Des 2026 · Investor.id/Liputan6)",
        "source_url": "https://www.logammulia.com/id",
    },
    {
        "commodity": "PADDY",
        "unit": "IDR_PER_KG_PADDY",
        "region_code": "ID-NASIONAL",
        "value_idr": "6500",
        "price_role": "SPOT_NISAB",
        "valid_from_int": SEED_VALID_FROM_INT,
        "valid_until_int": SEED_VALID_UNTIL_INT,
        "source_name": "HPP Gabah Kering Panen (GKP) Tingkat Petani — Bapanas RI",
        "source_url": "https://badanpangan.go.id/panel-harga",
    },
    {
        "commodity": "CORN",
        "unit": "IDR_PER_KG_PADDY",
        "region_code": "ID-NASIONAL",
        "value_idr": "7600",
        "price_role": "SPOT_NISAB",
        "valid_from_int": SEED_VALID_FROM_INT,
        "valid_until_int": SEED_VALID_UNTIL_INT,
        "source_name": "Panel Harga Pangan Bapanas Jagung Pipilan Kering (Des 2026)",
        "source_url": "https://badanpangan.go.id/panel-harga",
    },
    {
        "commodity": "RICE_MEDIUM",
        "unit": "IDR_PER_KG_FOOD",
        "region_code": "ID-NASIONAL",
        "value_idr": "13850",
        "price_role": "SPOT_NISAB",
        "valid_from_int": SEED_VALID_FROM_INT,
        "valid_until_int": SEED_VALID_UNTIL_INT,
        "source_name": "Panel Harga Pangan Bapanas Beras Medium Nasional (Des 2026)",
        "source_url": "https://badanpangan.go.id/panel-harga",
    },
    {
        "commodity": "RICE_PREMIUM",
        "unit": "IDR_PER_KG_FOOD",
        "region_code": "ID-NASIONAL",
        "value_idr": "16100",
        "price_role": "SPOT_NISAB",
        "valid_from_int": SEED_VALID_FROM_INT,
        "valid_until_int": SEED_VALID_UNTIL_INT,
        "source_name": "Panel Harga Pangan Bapanas Beras Premium Nasional (Des 2026)",
        "source_url": "https://badanpangan.go.id/panel-harga",
    },
    {
        "commodity": "CATTLE",
        "unit": "IDR_PER_HEAD",
        "region_code": "ID-NASIONAL",
        "value_idr": "21000000",
        "price_role": "SPOT_NISAB",
        "valid_from_int": SEED_VALID_FROM_INT,
        "valid_until_int": SEED_VALID_UNTIL_INT,
        "source_name": "Standar Nasional Sapi Utuh 250–300 kg — BAZNAS RI",
        "source_url": "https://baznas.go.id/",
    },
    {
        "commodity": "GOAT_SHEEP",
        "unit": "IDR_PER_HEAD",
        "region_code": "ID-NASIONAL",
        "value_idr": "2900000",
        "price_role": "SPOT_NISAB",
        "valid_from_int": SEED_VALID_FROM_INT,
        "valid_until_int": SEED_VALID_UNTIL_INT,
        "source_name": "Standar Nasional Domba/Kambing Medium 27–29 kg — BAZNAS RI",
        "source_url": "https://baznas.go.id/",
    },
)

# Seri historis nyata (untuk tren linier teredam) & toleransi volatilitas harian per komoditas.
_PROJECTION_SERIES: dict[str, dict] = {
    "GOLD_MAAL": {
        "history": [2458000, 2458000, 2438000, 2430000, 2440000, 2442000],  # 20–25 Des 2026
        "daily_drift_ratio": 0.0,
        "daily_vol_ratio": 0.0046,
        "round_step": 1000,
        "note": "Tren OLS teredam & pita volatilitas empiris Antam 20–25 Des 2026 (simulasi, bukan ketetapan resmi).",
    },
    "SILVER_999": {
        "history": [29200, 29550, 29900],  # 23–25 Des 2026
        "daily_drift_ratio": 0.0035,
        "daily_vol_ratio": 0.011,
        "round_step": 50,
        "note": "Tren teredam perak murni Antam 23–25 Des 2026 (simulasi, bukan ketetapan resmi).",
    },
    "PADDY": {
        "history": [6500],
        "daily_drift_ratio": 0.0,
        "daily_vol_ratio": 0.005,
        "round_step": 50,
        "note": "Acuan tetap HPP Gabah Kering Panen Bapanas (±0,5%/hari batas variasi pasar).",
    },
    "CORN": {
        "history": [7600],
        "daily_drift_ratio": 0.0015,
        "daily_vol_ratio": 0.012,
        "round_step": 50,
        "note": "Proyeksi musiman akhir tahun jagung pipilan kering Panel Harga Bapanas (simulasi).",
    },
    "RICE_MEDIUM": {
        "history": [13850],
        "daily_drift_ratio": 0.0012,
        "daily_vol_ratio": 0.006,
        "round_step": 50,
        "note": "Proyeksi akhir tahun beras medium Bapanas pada rentang Rp13.700–14.200/kg (simulasi).",
    },
    "RICE_PREMIUM": {
        "history": [16100],
        "daily_drift_ratio": 0.001,
        "daily_vol_ratio": 0.006,
        "round_step": 50,
        "note": "Proyeksi akhir tahun beras premium Bapanas pada rentang Rp15.900–16.400/kg (simulasi).",
    },
    "CATTLE": {
        "history": [21000000],
        "daily_drift_ratio": 0.0,
        "daily_vol_ratio": 0.005,
        "round_step": 100000,
        "note": "Standar acuan sapi nasional BAZNAS relatif stabil dalam horizon 7 hari.",
    },
    "GOAT_SHEEP": {
        "history": [2900000],
        "daily_drift_ratio": 0.0,
        "daily_vol_ratio": 0.005,
        "round_step": 50000,
        "note": "Standar acuan domba/kambing nasional BAZNAS relatif stabil dalam horizon 7 hari.",
    },
}


def db_path() -> Path:
    api_mod = sys.modules.get("zakat.api")
    if api_mod is not None and getattr(api_mod, "DATABASE", None) is not None:
        return Path(api_mod.DATABASE)
    return Path(os.environ.get("ZAKAT_DB", ROOT / "data/zakat.sqlite3"))


def ensure_tables(con: sqlite3.Connection) -> None:
    con.executescript(
        """
        CREATE TABLE IF NOT EXISTS market_prices(
            id TEXT PRIMARY KEY,
            commodity TEXT NOT NULL,
            unit TEXT NOT NULL,
            region_code TEXT NOT NULL,
            value_idr TEXT NOT NULL,
            price_role TEXT NOT NULL,
            valid_from_int INTEGER NOT NULL,
            valid_until_int INTEGER NOT NULL,
            source_name TEXT NOT NULL,
            source_url TEXT,
            created_at TEXT NOT NULL,
            created_by TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS regional_fitrah_tariffs(
            id TEXT PRIMARY KEY,
            region_code TEXT NOT NULL,
            label TEXT NOT NULL,
            cash_per_person_idr TEXT NOT NULL,
            rice_price_per_kg_idr TEXT NOT NULL,
            staple_commodity TEXT NOT NULL,
            year_hijri INTEGER NOT NULL,
            source_name TEXT NOT NULL,
            source_url TEXT,
            enabled INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL,
            created_by TEXT NOT NULL
        );
        """
    )


@contextmanager
def open_store(read_only: bool = False):
    path = db_path()
    if read_only and not path.exists():
        yield None
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path, timeout=12)
    con.row_factory = sqlite3.Row
    try:
        if not read_only:
            with con:
                ensure_tables(con)
                yield con
        else:
            has_tbl = con.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='market_prices'"
            ).fetchone()
            if not has_tbl:
                yield None
                return
            yield con
    finally:
        con.close()


def day_to_int(day) -> int:
    return int(day.strftime("%Y%m%d"))


def normalize_region_code(raw: str | None) -> str | None:
    if not raw:
        return None
    val = raw.strip()
    if val in REGION_BY_CODE:
        return val
    for reg in REGION_BY_CODE.values():
        if reg["iri"] == val:
            return reg["code"]
    return None


def _row_to_price(row: sqlite3.Row) -> dict:
    d = dict(row)
    reg = REGION_BY_CODE.get(d["region_code"], REGION_BY_CODE["ID-NASIONAL"])
    d["region_iri"] = reg["iri"]
    d["region_label"] = reg["label"]
    return d


def record_price(con: sqlite3.Connection, payload: dict, created_by: str = "admin") -> dict:
    ensure_tables(con)
    commodity = payload["commodity"]
    unit = payload.get("unit") or COMMODITY_UNITS[commodity]
    region_code = normalize_region_code(payload.get("region_code")) or "ID-NASIONAL"
    row = {
        "id": "price-adm-" + uuid4().hex[:16],
        "commodity": commodity,
        "unit": unit,
        "region_code": region_code,
        "value_idr": str(Decimal(str(payload["value_idr"]))),
        "price_role": payload.get("price_role") or "SPOT_NISAB",
        "valid_from_int": int(payload["valid_from_int"]),
        "valid_until_int": int(payload["valid_until_int"]),
        "source_name": payload["source_name"].strip(),
        "source_url": (payload.get("source_url") or "").strip() or None,
        "created_at": datetime.now(WIB).isoformat(timespec="seconds"),
        "created_by": created_by,
    }
    con.execute(
        """INSERT INTO market_prices(
            id,commodity,unit,region_code,value_idr,price_role,
            valid_from_int,valid_until_int,source_name,source_url,created_at,created_by
        ) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
        tuple(row.values()),
    )
    return row


def record_fitrah_tariff(con: sqlite3.Connection, payload: dict, created_by: str = "admin") -> dict:
    ensure_tables(con)
    region_code = normalize_region_code(payload.get("region_code"))
    if not region_code:
        raise ValueError("region_code tidak valid")
    row = {
        "id": "fitrah-adm-" + uuid4().hex[:16],
        "region_code": region_code,
        "label": payload["label"].strip(),
        "cash_per_person_idr": str(Decimal(str(payload["cash_per_person_idr"]))),
        "rice_price_per_kg_idr": str(Decimal(str(payload["rice_price_per_kg_idr"]))),
        "staple_commodity": payload.get("staple_commodity") or "CommodityRiceMedium",
        "year_hijri": int(payload.get("year_hijri") or 1447),
        "source_name": payload["source_name"].strip(),
        "source_url": (payload.get("source_url") or "").strip() or None,
        "enabled": 1 if payload.get("enabled", True) else 0,
        "created_at": datetime.now(WIB).isoformat(timespec="seconds"),
        "created_by": created_by,
    }
    con.execute(
        """INSERT INTO regional_fitrah_tariffs(
            id,region_code,label,cash_per_person_idr,rice_price_per_kg_idr,
            staple_commodity,year_hijri,source_name,source_url,enabled,created_at,created_by
        ) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
        tuple(row.values()),
    )
    return row


def lookup_admin_price(commodity: str, unit: str, region_code: str | None, assess_day) -> dict | None:
    d_int = day_to_int(assess_day)
    candidates = [c for c in [normalize_region_code(region_code), "ID-NASIONAL"] if c]
    candidates = list(dict.fromkeys(candidates))
    with open_store(read_only=True) as con:
        if con is None:
            return None
        for reg in candidates:
            active = con.execute(
                """SELECT * FROM market_prices
                   WHERE commodity=? AND unit=? AND region_code=?
                     AND valid_from_int <= ? AND valid_until_int > ?
                   ORDER BY created_at DESC, rowid DESC LIMIT 1""",
                (commodity, unit, reg, d_int, d_int),
            ).fetchone()
            if active:
                return _row_to_price(active) | {"is_valid_window": True, "assessment_date_int": d_int}
        # Only inspect genuinely expired rows (d_int >= valid_until_int) matching SW_PRICE_ADMIN_EXPIRED
        for reg in candidates:
            expired = con.execute(
                """SELECT * FROM market_prices
                   WHERE commodity=? AND unit=? AND region_code=?
                     AND valid_until_int <= ?
                   ORDER BY valid_until_int DESC, created_at DESC, rowid DESC LIMIT 1""",
                (commodity, unit, reg, d_int),
            ).fetchone()
            if expired:
                return _row_to_price(expired) | {"is_valid_window": False, "assessment_date_int": d_int}
    return None


def lookup_admin_fitrah_override(region_code: str | None, year_hijri: int | None = None) -> dict | None:
    code = normalize_region_code(region_code)
    if not code:
        return None
    with open_store(read_only=True) as con:
        if con is None:
            return None
        has_tbl = con.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='regional_fitrah_tariffs'"
        ).fetchone()
        if not has_tbl:
            return None
        params: list = [code]
        sql = "SELECT * FROM regional_fitrah_tariffs WHERE region_code=? AND enabled=1"
        if year_hijri is not None:
            sql += " AND year_hijri=?"
            params.append(year_hijri)
        sql += " ORDER BY created_at DESC, rowid DESC LIMIT 1"
        row = con.execute(sql, tuple(params)).fetchone()
        if not row:
            return None
        d = dict(row)
        reg = REGION_BY_CODE[code]
        return {
            "tariff_id": d["id"],
            "label": d["label"],
            "region_iri": reg["iri"],
            "region_code": code,
            "cash_per_person_idr": d["cash_per_person_idr"],
            "rice_price_per_kg_idr": d["rice_price_per_kg_idr"],
            "staple_commodity": d["staple_commodity"],
            "year_hijri": d["year_hijri"],
            "enabled": bool(d["enabled"]),
            "source_name": d["source_name"],
            "source_url": d["source_url"],
            "created_at": d["created_at"],
            "source_tier": "ADMIN_OVERRIDE",
            "passage_ids": [],
        }


def _int_to_date(val: int) -> date:
    s = str(val)
    return date(int(s[:4]), int(s[4:6]), int(s[6:8]))


def _round_to(val: float, step: int) -> int:
    return int(round(val / step) * step) if step > 1 else int(round(val))


def project_prices_7d(prices: list[dict], assess_day_int: int) -> list[dict]:
    """Compute transparent 7-day forward price projections anchored at active prices."""
    base_d = _int_to_date(assess_day_int)
    seen: set[str] = set()
    out: list[dict] = []
    for p in prices:
        code = p["commodity"]
        if code in seen:
            continue
        seen.add(code)
        spot = float(Decimal(p["value_idr"]))
        cfg = _PROJECTION_SERIES.get(code, {"history": [spot], "daily_drift_ratio": 0.0, "daily_vol_ratio": 0.005, "round_step": 100, "note": "Proyeksi variasi pasar 7 hari."})
        hist = cfg["history"]
        step = cfg["round_step"]
        if len(hist) >= 3:
            n = len(hist)
            xs = [float(i) for i in range(n)]
            mx = sum(xs) / n
            my = sum(hist) / n
            denom = sum((x - mx) ** 2 for x in xs) or 1.0
            raw_slope_ratio = (sum((x - mx) * (y - my) for x, y in zip(xs, hist)) / denom) / (my or 1.0)
            # Damped daily drift scaled to current active spot price
            slope_ratio = max(-0.006, min(0.006, raw_slope_ratio))
            diffs = [(hist[i] - hist[i - 1]) / (hist[i - 1] or 1.0) for i in range(1, n)]
            emp_vol = math.sqrt(sum(d * d for d in diffs) / max(1, len(diffs)))
            vol_ratio = max(cfg["daily_vol_ratio"], emp_vol * 0.65)
        else:
            slope_ratio = cfg["daily_drift_ratio"]
            vol_ratio = cfg["daily_vol_ratio"]
        cur = spot
        days = []
        for k in range(1, 8):
            cur = cur * (1.0 + slope_ratio * (0.78 ** (k - 1)))
            band = spot * vol_ratio * math.sqrt(k)
            proj_v = _round_to(cur, step)
            low_v = _round_to(max(step, cur - band), step)
            high_v = _round_to(cur + band, step)
            d_k = base_d + timedelta(days=k)
            days.append(
                {
                    "day_offset": k,
                    "date": d_k.isoformat(),
                    "date_int": day_to_int(d_k),
                    "projected_idr": str(proj_v),
                    "low_idr": str(low_v),
                    "high_idr": str(high_v),
                }
            )
        d7 = days[-1]
        delta_pct = round(((float(d7["projected_idr"]) - spot) / spot) * 100.0, 2) if spot > 0 else 0.0
        _, _, label = COMMODITY_INDIVIDUALS.get(code, (code, p["unit"], code))
        out.append(
            {
                "commodity": code,
                "label": label,
                "unit": p["unit"],
                "region_code": p["region_code"],
                "base_date": base_d.isoformat(),
                "spot_idr": p["value_idr"],
                "day7_date": d7["date"],
                "day7_projected_idr": d7["projected_idr"],
                "day7_low_idr": d7["low_idr"],
                "day7_high_idr": d7["high_idr"],
                "delta_pct": delta_pct,
                "method_note": cfg["note"],
                "days": days,
            }
        )
    return out


def seed_retrieved_market_prices(only_if_empty: bool = False) -> dict:
    """Seed market_prices with retrieved Dec 2026 prices valid through +7 days."""
    inserted = []
    skipped = []
    with open_store(read_only=False) as con:
        for item in SEED_MARKET_PRICES:
            if only_if_empty:
                existing = con.execute(
                    """SELECT id FROM market_prices
                       WHERE commodity=? AND unit=? AND region_code=?
                         AND valid_from_int <= ? AND valid_until_int > ?
                       LIMIT 1""",
                    (
                        item["commodity"],
                        item["unit"],
                        item["region_code"],
                        SEED_VALID_FROM_INT,
                        SEED_VALID_FROM_INT,
                    ),
                ).fetchone()
                if existing:
                    skipped.append(item["commodity"])
                    continue
            row = record_price(con, item, created_by="seed-internet-20261225")
            inserted.append({"commodity": row["commodity"], "value_idr": row["value_idr"], "id": row["id"]})
    return {"inserted": inserted, "skipped": skipped, "valid_from_int": SEED_VALID_FROM_INT, "valid_until_int": SEED_VALID_UNTIL_INT}


def current_catalog(assess_day=None, region_code: str | None = None) -> dict:
    if assess_day is None:
        d_int = day_to_int(datetime.now(WIB).date())
    elif isinstance(assess_day, int):
        d_int = assess_day
    else:
        d_int = day_to_int(assess_day)
    norm_reg = normalize_region_code(region_code)

    prices: list[dict] = []
    fitrah_by_reg: dict[str, dict] = {t["region_code"]: dict(t) for t in FITRAH_TARIFFS if t["enabled"]}
    with open_store(read_only=True) as con:
        if con is not None:
            rows = con.execute(
                """SELECT * FROM market_prices
                   WHERE valid_from_int <= ? AND valid_until_int > ?
                   ORDER BY created_at DESC, rowid DESC""",
                (d_int, d_int),
            ).fetchall()
            seen = set()
            for r in rows:
                key = (r["commodity"], r["unit"], r["region_code"])
                if key in seen:
                    continue
                if norm_reg and r["region_code"] not in {norm_reg, "ID-NASIONAL"}:
                    continue
                seen.add(key)
                prices.append(_row_to_price(r))
            has_fit = con.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='regional_fitrah_tariffs'"
            ).fetchone()
            if has_tbl := has_fit:
                del has_tbl
                frows = con.execute(
                    """SELECT * FROM regional_fitrah_tariffs
                       WHERE enabled=1
                       ORDER BY created_at DESC, rowid DESC"""
                ).fetchall()
                seen_f = set()
                for r in frows:
                    rc = r["region_code"]
                    if rc in seen_f or rc not in REGION_BY_CODE:
                        continue
                    seen_f.add(rc)
                    reg = REGION_BY_CODE[rc]
                    fitrah_by_reg[rc] = {
                        "tariff_id": r["id"],
                        "label": r["label"],
                        "region_iri": reg["iri"],
                        "region_code": rc,
                        "cash_per_person_idr": r["cash_per_person_idr"],
                        "rice_price_per_kg_idr": r["rice_price_per_kg_idr"],
                        "staple_commodity": r["staple_commodity"],
                        "year_hijri": r["year_hijri"],
                        "enabled": bool(r["enabled"]),
                        "source_name": r["source_name"],
                        "source_url": r["source_url"],
                        "created_at": r["created_at"],
                        "source_tier": "ADMIN_OVERRIDE",
                        "passage_ids": [],
                    }
    fitrah_list = sorted(
        fitrah_by_reg.values(),
        key=lambda t: (0 if t["region_code"] == "ID-NASIONAL" else 1, t["region_code"]),
    )
    return {
        "date_int": d_int,
        "prices": prices,
        "projections": project_prices_7d(prices, d_int),
        "regional_fitrah_tariffs": fitrah_list,
    }
