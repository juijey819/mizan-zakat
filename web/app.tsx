import React, { useEffect, useState, useRef } from "react";
import { createRoot } from "react-dom/client";
import {
  BookOpen,
  BriefcaseBusiness,
  Wheat,
  Pickaxe,
  Coins,
  Landmark,
  Factory,
  Fish,
  Milk,
  HandHeart,
  Gem,
  Store,
  Plus,
  Trash2,
  Menu,
  X,
  ShieldCheck,
  Search,
  Download,
  History,
  ClipboardList,
  SlidersHorizontal,
  FileText,
  Layers,
  Check,
  Scale,
  ScrollText,
  Unplug,
  Link2,
  Calculator,
  Leaf,
  LoaderCircle,
  PlayCircle,
  Settings2,
  ExternalLink,
  ChevronDown,
  Info,
  UserRound,
  CheckCircle2,
  FolderOpen,
  Building2,
} from "lucide-react";
import {
  api,
  hosted,
  connected,
  current,
  connect,
  load,
  format,
  save,
} from "./client";

let db: any, examples: any, livePrices: any = { prices: [], regional_fitrah_tariffs: [] };
const icons = {
  FIT: HandHeart,
  INC: BriefcaseBusiness,
  AGR: Wheat,
  MON: Landmark,
  MET: Coins,
  TRD: Store,
  MIN: Pickaxe,
  IND: Factory,
  LIV: Milk,
  FSH: Fish,
  RIK: Gem,
  CORP: Building2,
};
const names = {
  agriculture: "Hasil pertanian",
  gold: "Emas",
  silver: "Perak",
  otherMetal: "Logam mulia lainnya",
  money: "Uang dan tabungan",
  income: "Penghasilan",
  livestock: "Peternakan",
  trade: "Perniagaan",
  industrialGoods: "Industri barang",
  industrialService: "Industri jasa",
  fitrah: "Fitrah",
  securities: "Surat berharga",
  mining: "Pertambangan",
  fishery: "Perikanan",
  rikaz: "Rikaz",
  corporate: "Perusahaan (Badan Usaha)",
};
const units = {
  KG_FOOD: "kg makanan pokok",
  L_FOOD: "liter makanan pokok",
  KG_PADDY: "kg gabah",
  HEAD: "ekor",
  IDR: "Rp",
  G_GOLD: "g emas",
  G_SILVER: "g perak",
  SHARE: "lembar",
  RATIO: "",
};
const labels = {
  ESTABLISHED: "Wajib zakat ditetapkan",
  NOT_ESTABLISHED: "Belum wajib zakat",
  UNDETERMINED: "Belum dapat diputuskan",
  NOT_APPLICABLE: "Tidak berlaku",
  UNKNOWN: "Belum lengkap",
  CONFLICT: "Konflik fakta",
  TRACE_INCOMPLETE: "Bukti tidak lengkap",
  REVIEW_REQUIRED: "Perlu penelaahan khusus",
  UNSUPPORTED: "Di luar cakupan otomatis",
  SATISFIED: "Terpenuhi",
  NOT_SATISFIED: "Tidak terpenuhi",
  COMPLETE_COMPATIBLE_TOTAL: "Jumlah zakat yang ditetapkan",
  KNOWN_SUBTOTAL: "Subtotal zakat yang dapat dihitung · kelompok lain dipisahkan",
  INFERRED_SINGLE: "Dikelompokkan otomatis menurut ketentuan",
  INFERRED_AMBIGUOUS: "Memerlukan pemilihan metode",
  ASSERTED: "Dinyatakan langsung",
  CANDIDATE: "Kandidat kategori",
  PROPOSED: "Diusulkan",
  RULED_OUT: "Dikesampingkan",
  SELECTED: "Kategori terpilih",
  muslim: "Subjek & kelayakan wajib zakat",
  ownership: "Kepemilikan penuh atas harta",
  lawfulness: "Kehalalan sumber harta",
  nisab: "Ambang batas minimum (nisab)",
  haul: "Masa kepemilikan 1 tahun Hijriah (haul)",
  settlement: "Status penerimaan penghasilan",
  purpose: "Tujuan & fungsi ekonomi aset",
  "fitrah-time": "Ketentuan waktu akhir Ramadan",
  responsibility: "Jiwa yang menjadi tanggungan",
  "fitrah-surplus": "Kelebihan kebutuhan pokok hari raya",
  POLICY_SELECTION: "Pemilihan metode penilaian",
  AGGREGATION: "Pengelompokan & agregasi harta",
  VALIDATION: "Pemeriksaan fakta",
  CLASSIFICATION: "Klasifikasi jenis harta",
  SWRL_SUPPORT_WITNESS: "Bukti pendukung aturan",
  OWL_ENTAILMENT: "Inferensi mesin pengetahuan",
  CALCULATION: "Perhitungan zakat",
  TEMPORAL_EVALUATION: "Kalender & masa kepemilikan",
  DECISION_COMBINATION: "Keputusan akhir",
  SCENARIO_COMPARISON: "Perbandingan skenario",
  CUSTODY_EXCLUSION: "Dana titipan dikeluarkan dari basis",
  EMBEDDED_CUSTODY_DEDUCTION: "Pengurangan dana titipan di dalam saldo",
  EXPECTED_INCOME_EXCLUDED: "Rencana/ekspektasi belum diterima",
  PURPOSE_SPLIT_GOLD_VS_TRADE: "Pemisahan tujuan emas simpanan vs jualan",
  FROM_INCOME_PROVENANCE: "Tabungan berasal dari penghasilan",
  INTERNAL_TRANSFER_NON_INCOME: "Transfer internal bukan penghasilan baru",
  ECONOMIC_ASSET_OVERLAP: "Potensi tumpang tindih hak ekonomi",
  ISSUER_EXCLUSION_REVIEW: "Penelaahan zakat perusahaan emiten",
  ANTI_DOUBLE_ZAKAT: "Perlindungan anti-zakat ganda perusahaan & pemegang saham",
  CONFIRMED_SAME_OBLIGATION: "Zakat entitas sudah ditetapkan & terlindungi dari zakat ganda",
};
const formulaNames: Record<string, string> = {
  "basis-times-rate": "Perkalian langsung dasar harta dengan kadar zakat",
  "zero-after-proven-failed-criterion": "Tidak dikenai zakat karena syarat wajib tidak terpenuhi",
  "fitrah-persons-times-amount": "Jumlah jiwa yang memenuhi syarat dikalikan takaran fitrah per jiwa",
  "fitrah-mui65-conditional-mass": "Estimasi bersyarat 2,7 kg beras per jiwa menurut Fatwa MUI No. 65/2022",
  "livestock-schedule": "Penentuan ekor zakat berdasarkan tabel kisaran ternak (PMA 69/2015 / BAZNAS)",
};
const branchNames: Record<string, string> = {
  INC_BAZNAS_2026_GROSS: "Penghasilan bruto 2,5% — SK Ketua BAZNAS No. 15 Tahun 2026",
  INC_BAZNAS_2025_GROSS: "Penghasilan bruto historis 2,5% — SK Ketua BAZNAS No. 13 Tahun 2025",
  MON_PMA_COMPATIBLE_CAPITAL: "Uang & tabungan milik penuh — PMA 52/2014",
  MET_PMA_PLAIN: "Logam mulia simpanan murni — PMA 52/2014",
  TRD_PMA_NET_CURRENT: "Harta perniagaan (aktiva lancar neto) — PMA 52/2014",
  CORP_NET_ASSETS: "Perusahaan dagang/manufaktur (aktiva lancar neto) — Ijtima Ulama MUI 2021",
  CORP_NET_PROFIT: "Perusahaan jasa/digital (laba bersih / Al-Mustaghallat) — Ijtima Ulama MUI 2021",
  SHARE_MUI_TRADING_PLAIN: "Saham jual-beli (nilai pasar) — Ijtima Ulama MUI 2021",
  SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE: "Saham jangka panjang produktif (al-mustaghallat laba bersih) — MUI 2021",
  AGR_PMA_PADDY_EXPLICIT_IRRIGATION: "Pertanian menurut kadar pengairan — PMA 52/2014 & Hadis Bukhari 1483",
  LIV_PMA_SUPPORTED_BAND: "Peternakan gembala bebas menurut tabel — PMA 69/2015",
  LIV_BAZNAS_FIQH_ACTIVE: "Peternakan gembala sesuai Panduan BAZNAS & Hadis 30/40 (Sapi, Kerbau, Domba)",
  FSH_PMA_UNAMBIGUOUS_EVENT_BASE: "Hasil perikanan tangkapan/budidaya — PMA 52/2014",
  MIN_PMA_UNAMBIGUOUS_OUTPUT_BASE: "Hasil pertambangan dengan bukti hak — PMA 52/2014",
  IND_GOODS_PMA: "Industri produksi barang — PMA 52/2014",
  IND_SERVICES_PMA: "Industri jasa badan usaha — PMA 52/2014",
  RIK_PMA_LAWFUL_SHARE: "Harta temuan terpendam (rikaz) 20% — PMA 52/2014",
  FIT_PMA_MAIN: "Zakat fitrah standar nasional — PMA 52/2014",
  FIT_MUI_65_ALTERNATIVE: "Zakat fitrah alternatif 2,7 kg — Fatwa MUI No. 65/2022",
};
const tasks = {
  T1: "Klasifikasi harta",
  T2: "Penilaian kewajiban",
  T3: "Perhitungan zakat",
  T4: "Perbandingan skenario",
};
function measure(v: any) {
  if (!v || v.value === undefined || v.value === null) return "—";
  if (v.unit === "IDR" || v.currency === "IDR") return "Rp" + format(v.value);
  if (v.unit === "RATIO")
    return Number(v.value) <= 1
      ? (Number(v.value) * 100).toLocaleString("id-ID", {
          maximumFractionDigits: 3,
        }) + "%"
      : format(v.value) + "×";
  return format(v.value) + (units[v.unit] ? " " + units[v.unit] : v.unit ? " " + v.unit : "");
}

const COMMODITY_SHORT_LABELS: Record<string, string> = {
  GOLD_MAAL: "Emas 24K",
  SILVER_999: "Perak 999",
  PADDY: "Gabah (GKP)",
  CORN: "Jagung pipilan",
  RICE_MEDIUM: "Beras medium",
  RICE_PREMIUM: "Beras premium",
  CATTLE: "Sapi/kerbau",
  GOAT_SHEEP: "Kambing/domba",
};

const COMMODITY_UNIT_SHORT: Record<string, string> = {
  IDR_PER_G_GOLD: "/g",
  IDR_PER_G_SILVER: "/g",
  IDR_PER_KG_PADDY: "/kg",
  IDR_PER_KG_FOOD: "/kg",
  IDR_PER_HEAD: "/ekor",
};

function findCommodityMarket(
  code: string,
  r: any,
  pricesObj: any,
): { spot: number; source: string; proj?: any } | null {
  const adm = (pricesObj?.prices || []).find((p: any) => p.commodity === code);
  const proj = (pricesObj?.projections || []).find((pr: any) => pr.commodity === code);
  if (adm && Number(adm.value_idr) > 0) {
    return {
      spot: Number(adm.value_idr),
      source: adm.source_name || "Harga Admin aktif",
      proj,
    };
  }
  const obs = (r?.audit?.raw?.market_observations || []).find(
    (o: any) => o.commodity === code && Number(o.value) > 0,
  );
  if (obs) {
    return { spot: Number(obs.value), source: "Harga acuan kasus" };
  }
  const items = r?.audit?.submitted_form?.items || [];
  if (code === "GOLD_MAAL") {
    const it = items.find((x: any) => x.price && Number(parseHumanNumber(x.price, "price", x.module || "")) > 0);
    if (it) {
      return {
        spot: Number(parseHumanNumber(it.price, "price", it.module || "")),
        source: "Harga emas pada formulir",
      };
    }
  }
  if (code === "PADDY") {
    const it = items.find((x: any) => x.paddy && Number(parseHumanNumber(x.paddy, "paddy", x.module || "")) > 0);
    if (it) {
      return {
        spot: Number(parseHumanNumber(it.paddy, "paddy", it.module || "")),
        source: "Harga gabah pada formulir",
      };
    }
  }
  return null;
}

const LIVESTOCK_PRICE_COMMODITIES: Record<string,string> = {
  CATTLE: "CATTLE", BUFFALO: "CATTLE", GOAT: "GOAT_SHEEP", SHEEP: "GOAT_SHEEP",
};

function addDecimalStrings(a: string, b: string): string {
  const parse = (raw: string) => {
    const clean = String(raw || "0").trim() || "0";
    const neg = clean.startsWith("-");
    const body = neg ? clean.slice(1) : clean;
    const [w = "0", f = ""] = body.split(".");
    return { neg, w: w || "0", f };
  };
  const pa = parse(a);
  const pb = parse(b);
  const scale = Math.max(pa.f.length, pb.f.length);
  const toScaled = (p: { neg: boolean; w: string; f: string }) => {
    const digits = (p.w + p.f.padEnd(scale, "0")).replace(/^0+(?=\d)/, "") || "0";
    return BigInt((p.neg ? "-" : "") + digits);
  };
  const sum = toScaled(pa) + toScaled(pb);
  if (sum === 0n) return "0";
  const neg = sum < 0n;
  const abs = (neg ? -sum : sum).toString().padStart(scale + 1, "0");
  if (scale === 0) return (neg ? "-" : "") + abs;
  const whole = abs.slice(0, -scale);
  const frac = abs.slice(-scale).replace(/0+$/, "");
  return (neg ? "-" : "") + whole + (frac ? "." + frac : "");
}

function estimateCalculationIdr(a: any, c: any, r: any, pricesObj: any) {
  if (!c || !["ASSESSED_AMOUNT", "IN_KIND_DUE"].includes(c.kind)) return null;
  const raw = c.raw_result;
  if (!raw) return null;
  const qty = Number(raw.value || 0);
  if (!Number.isFinite(qty) || qty <= 0) return null;
  const unit = raw.unit;
  if (unit === "IDR") {
    const netRaw =
      c.remaining_payable?.unit === "IDR"
        ? String(c.remaining_payable.value)
        : String(raw.value);
    const paidRaw =
      c.previously_accounted?.unit === "IDR"
        ? String(c.previously_accounted.value)
        : "0";
    return {
      isConverted: false,
      grossIdr: qty,
      netIdr: Number(netRaw),
      priorPaid: Number(paidRaw),
      grossExact: String(raw.value),
      netExact: netRaw,
      priorExact: paidRaw,
      day7Idr: Number(netRaw),
      day7LowIdr: Number(netRaw),
      day7HighIdr: Number(netRaw),
      day7Date: undefined,
      detailLabel: measure(c.display_result),
      sourceLabel: "Penilaian langsung (Rupiah)",
    };
  }
  const applyPrice = (spot: number, proj: any, detailLabel: string, sourceLabel: string) => {
    const idr = qty * spot;
    const d7 = proj ? qty * Number(proj.day7_projected_idr) : idr;
    const d7Low = proj ? qty * Number(proj.day7_low_idr) : idr;
    const d7High = proj ? qty * Number(proj.day7_high_idr) : idr;
    return {
      isConverted: true,
      grossIdr: idr,
      netIdr: idr,
      priorPaid: 0,
      day7Idr: d7,
      day7LowIdr: d7Low,
      day7HighIdr: d7High,
      day7Date: proj?.day7_date,
      detailLabel,
      sourceLabel,
    };
  };
  if (unit === "G_GOLD") {
    const m = findCommodityMarket("GOLD_MAAL", r, pricesObj);
    if (!m) return null;
    return applyPrice(
      m.spot,
      m.proj,
      `${format(raw.value)} g × Rp${format(String(m.spot))}/g`,
      m.source,
    );
  }
  if (unit === "G_SILVER") {
    const m = findCommodityMarket("SILVER_999", r, pricesObj);
    if (!m) return null;
    return applyPrice(
      m.spot,
      m.proj,
      `${format(raw.value)} g × Rp${format(String(m.spot))}/g`,
      m.source,
    );
  }
  if (unit === "KG_PADDY") {
    const harvests = r?.audit?.raw?.harvests || [];
    const memberIds = new Set(a.group_member_ids || []);
    const matched = harvests.find((h: any) => memberIds.has(h.harvest_id));
    const comm = matched?.commodity === "CORN" ? "CORN" : "PADDY";
    const m = findCommodityMarket(comm, r, pricesObj) || (comm === "CORN" ? findCommodityMarket("PADDY", r, pricesObj) : null);
    if (!m) return null;
    return applyPrice(
      m.spot,
      m.proj,
      `${format(raw.value)} kg × Rp${format(String(m.spot))}/kg`,
      `${m.source} (konversi nilai uang/qimah)`,
    );
  }
  if (unit === "HEAD") {
    const sp = String(raw.species || "").toUpperCase();
    const comm = LIVESTOCK_PRICE_COMMODITIES[sp];
    if (!comm) return null;
    const m = findCommodityMarket(comm, r, pricesObj);
    if (!m) return null;
    return applyPrice(
      m.spot,
      m.proj,
      `${format(raw.value)} ekor × Rp${format(String(m.spot))}/ekor`,
      `${m.source} (qimah; fisik hewan tetap utama)`,
    );
  }
  if (unit === "KG_FOOD" || unit === "L_FOOD") {
    const scope = (r?.audit?.scopes || []).find((s: any) => s.assessment === a.assessment_id);
    const reqReg =
      scope?.operands?.fitrah_tariff?.region_code ||
      r?.audit?.raw?.context?.region_code ||
      "ID-NASIONAL";
    const tariffs = pricesObj?.regional_fitrah_tariffs || [];
    const tariff =
      tariffs.find((t: any) => t.region_code === reqReg) ||
      tariffs.find((t: any) => t.region_code === "ID-NASIONAL");
    const heads = Number(c.basis?.value || 0);
    if (tariff && heads > 0) {
      const cashTotal = heads * Number(tariff.cash_per_person_idr);
      return {
        isConverted: true,
        grossIdr: cashTotal,
        netIdr: cashTotal,
        priorPaid: 0,
        day7Idr: cashTotal,
        day7LowIdr: cashTotal,
        day7HighIdr: cashTotal,
        day7Date: undefined,
        detailLabel: `${format(String(heads))} jiwa × Rp${format(tariff.cash_per_person_idr)}/jiwa`,
        sourceLabel: tariff.label || "Tarif Fitrah BAZNAS",
      };
    }
    if (unit === "KG_FOOD") {
      const m = findCommodityMarket("RICE_MEDIUM", r, pricesObj);
      if (m) {
        return applyPrice(
          m.spot,
          m.proj,
          `${format(raw.value)} kg × Rp${format(String(m.spot))}/kg`,
          m.source,
        );
      }
    }
  }
  return null;
}

function buildMonetarySummary(r: any, pricesObj: any) {
  const issues = r?.issues || [];
  const blockingT4 = issues.some((i: any) =>
    [
      "INCOME_ASSET_OVERLAP_REVIEW",
      "MONETARY_GROUP_METHOD_REVIEW",
      "ECONOMIC_ASSET_OVERLAP",
      "BUSINESS_SCOPE_OVERLAP",
      "FITRAH_SCOPE_OVERLAP",
    ].includes(i.code),
  );
  const entries: any[] = [];
  const unconverted: any[] = [];
  let grossTotal = 0;
  let netDueTotal = 0;
  let priorPaid = 0;
  let grossExact = "0";
  let netDueExact = "0";
  let priorPaidExact = "0";
  let day7Total = 0;
  let day7Low = 0;
  let day7High = 0;
  let hasConverted = false;
  let day7Date = "";
  for (const a of r?.assessments || []) {
    if (
      a.decision_status !== "ESTABLISHED" ||
      (a.coverage_status === "CONFIRMED_SAME_OBLIGATION" && a.category_id !== "corporate")
    ) {
      continue;
    }
    for (const c of a.calculations || []) {
      if (!["ASSESSED_AMOUNT", "IN_KIND_DUE"].includes(c.kind)) continue;
      const est: any = estimateCalculationIdr(a, c, r, pricesObj);
      if (!est) {
        unconverted.push({ category: names[a.category_id] || a.category_id, display: measure(c.display_result) });
        continue;
      }
      grossTotal += est.grossIdr;
      netDueTotal += est.netIdr;
      priorPaid += est.priorPaid;
      if (!est.isConverted && est.grossExact !== undefined && est.netExact !== undefined && est.priorExact !== undefined) {
        grossExact = addDecimalStrings(grossExact, est.grossExact);
        netDueExact = addDecimalStrings(netDueExact, est.netExact);
        priorPaidExact = addDecimalStrings(priorPaidExact, est.priorExact);
      }
      day7Total += est.day7Idr;
      day7Low += est.day7LowIdr;
      day7High += est.day7HighIdr;
      if (est.isConverted) hasConverted = true;
      if (est.day7Date && !day7Date) day7Date = est.day7Date;
      entries.push({
        id: `${a.assessment_id}-${c.calculation_id}`,
        category: names[a.category_id] || a.category_id,
        original: measure(c.display_result),
        est,
      });
    }
  }
  const hasDay7Diff =
    Math.abs(Math.round(day7Total) - Math.round(netDueTotal)) >= 100 ||
    Math.abs(Math.round(day7High) - Math.round(day7Low)) >= 100;
  return {
    blockedByOverlap: blockingT4,
    entries,
    unconverted,
    grossTotal,
    netDueTotal,
    priorPaid,
    grossExact,
    netDueExact,
    priorPaidExact,
    day7Total,
    day7Low,
    day7High,
    day7Date,
    hasConverted,
    hasDay7Diff,
  };
}

function ProjectionTable({ projections }: { projections: any[] }) {
  if (!projections?.length) return null;
  const gold = projections.find((p: any) => p.commodity === "GOLD_MAAL");
  return (
    <details className="tech-details">
      <summary>Lihat tabel harga aktif &amp; proyeksi 7 hari ke depan</summary>
      <small>
        Acuan otomatis dipakai untuk menghitung nisab dan konversi nilai uang (qimah) agar Anda langsung mengetahui total Rupiah. Proyeksi 7 hari adalah simulasi tren statistik berbasis histori nyata, bukan ketetapan resmi masa depan.
      </small>
      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th>Komoditas</th>
              <th>Harga Aktif ({dateText(projections[0]?.base_date)})</th>
              <th>Proyeksi +7 Hari ({dateText(projections[0]?.day7_date)})</th>
              <th>Rentang Proyeksi</th>
            </tr>
          </thead>
          <tbody>
            {projections.map((pr: any) => (
              <tr key={pr.commodity}>
                <td>{COMMODITY_SHORT_LABELS[pr.commodity] || pr.label}</td>
                <td>
                  <strong>Rp{format(pr.spot_idr)}</strong>
                  {COMMODITY_UNIT_SHORT[pr.unit] || ""}
                </td>
                <td>
                  Rp{format(pr.day7_projected_idr)}
                  {COMMODITY_UNIT_SHORT[pr.unit] || ""}{" "}
                  <small>({pr.delta_pct > 0 ? "+" : ""}{pr.delta_pct}%)</small>
                </td>
                <td>
                  Rp{format(pr.day7_low_idr)} – Rp{format(pr.day7_high_idr)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {gold?.days?.length > 0 && (
        <small className="money-note">
          <strong>Proyeksi harian Emas 24K (H+1 s.d. H+7):</strong>{" "}
          {gold.days
            .map((dy: any) => `${dy.date.slice(8)}/${dy.date.slice(5, 7)}: Rp${format(dy.projected_idr)}`)
            .join(" · ")}
        </small>
      )}
    </details>
  );
}
function go(page: string) {
  location.hash = page;
  window.scrollTo({ top: 0 });
}
function moduleOf(key) {
  return db.modules.find((m) => m.key === key);
}
function heading(eyebrow, title, description = "") {
  return (
    <div className="heading">
      <div className="eyebrow">{eyebrow}</div>
      <h1>{title}</h1>
      {description && <p>{description}</p>}
    </div>
  );
}
function Brand() {
  return (
    <a className="brand" href="#beranda">
      <img width="46" height="46" alt="" src="/assets/mark.svg" />
      <span>
        Mizan<small>Zakat Expert System</small>
      </span>
    </a>
  );
}
function Header({ page, config }) {
  const [open, set] = useState(false);
  const toggleRef = useRef<HTMLButtonElement | null>(null);
  const firstLinkRef = useRef<HTMLAnchorElement | null>(null);
  const links = {
    beranda: "Beranda",
    panduan: "Panduan Zakat",
    penilaian: "Penilaian",
    riwayat: "Riwayat",
    referensi: "Referensi",
  };
  useEffect(() => {
    if (open) {
      setTimeout(() => firstLinkRef.current?.focus(), 0);
    }
  }, [open]);
  const closeMenu = (restoreFocus = false) => {
    set(false);
    if (restoreFocus) setTimeout(() => toggleRef.current?.focus(), 0);
  };
  return (
    <header>
      <div
        className="wrap bar"
        onKeyDown={(e) => {
          if (e.key === "Escape" && open) {
            e.preventDefault();
            closeMenu(true);
          }
        }}
      >
        <Brand />
        <div className="topTools">
          {hosted && (
            <button
              className="plain icon"
              title="Koneksi FastAPI"
              aria-label="Koneksi FastAPI"
              onClick={config}
            >
              {connected() ? <Link2 /> : <Unplug />}
            </button>
          )}
          <button
            ref={toggleRef}
            aria-label="Menu"
            aria-expanded={open}
            aria-controls="main-nav"
            className="mobile plain"
            onClick={() => set(!open)}
          >
            {open ? <X /> : <Menu />}
          </button>
        </div>
        <nav id="main-nav" className={open ? "open" : ""}>
          {Object.entries(links).map(([k, v], idx) => (
            <a
              key={k}
              ref={idx === 0 ? firstLinkRef : undefined}
              onClick={() => closeMenu(false)}
              className={page === k ? "active" : ""}
              href={"#" + k}
            >
              {v}
            </a>
          ))}
        </nav>
      </div>
    </header>
  );
}
const BUSINESS_MODULES = ["CORP", "TRD", "IND"];

function Picker({ choose, home = false }: any) {
  const [filter, set] = useState("Semua");
  return (
    <div className="picker">
      <div className="split">
        <h2>{home ? "Pilih jenis zakat" : "Tambahkan harta"}</h2>
        <div className="seg">
          {["Semua", "Fitrah", "Harta Pribadi", "Usaha & Perusahaan"].map((k) => (
            <button key={k} aria-pressed={filter === k} onClick={() => set(k)}>
              {k}
            </button>
          ))}
        </div>
      </div>
      <div className="tiles">
        {db.modules
          .filter(
            (m) =>
              filter === "Semua" || filter === (m.key === "FIT" ? "Fitrah" :
                BUSINESS_MODULES.includes(m.key) ? "Usaha & Perusahaan" : "Harta Pribadi"),
          )
          .map((m) => {
            let Icon = icons[m.key];
            return (
              <button
                key={m.key}
                className="tile"
                onClick={() => choose(m.key)}
              >
                <span className="medal">
                  <Icon />
                </span>
                <span>
                  <strong>{m.title}</strong>
                  <small>{m.note}</small>
                </span>
              </button>
            );
          })}
      </div>
    </div>
  );
}
const TRIAGE_SITUATIONS = [
  { id: "gaji", label: "Menerima gaji, bonus, THR, atau penghasilan freelance", build: (d: string) => defaultItemFor("INC", d) },
  { id: "tabungan", label: "Memiliki tabungan bank, deposito, kas tunai, atau e-wallet", build: (d: string) => ({ ...defaultItemFor("MON", d), kind: "BANK_BALANCE" }) },
  { id: "emas", label: "Memiliki emas batangan, perhiasan, atau logam mulia", build: (d: string) => ({ ...defaultItemFor("MET", d), kind: "GOLD" }) },
  { id: "saham", label: "Memiliki investasi atau trading saham", build: (d: string) => ({ ...defaultItemFor("MON", d), kind: "SHARE" }) },
  { id: "usaha", label: "Menjalankan usaha dagang, toko, atau industri/jasa", build: (d: string) => defaultItemFor("TRD", d) },
  { id: "perusahaan", label: "Mengelola perusahaan berbadan hukum (PT, CV, Koperasi, atau syirkah)", build: (d: string) => defaultItemFor("CORP", d) },
  { id: "fitrah", label: "Menunaikan zakat fitrah diri sendiri & keluarga", build: (d: string) => defaultItemFor("FIT", d) },
  { id: "panen", label: "Memiliki hasil panen sawah/perkebunan", build: (d: string) => defaultItemFor("AGR", d) },
  { id: "ternak", label: "Memelihara hewan ternak gembala", build: (d: string) => defaultItemFor("LIV", d) },
];
function Home({ onStartSituations }: any) {
  const [picked, setPicked] = useState<string[]>([]);
  const toggleSituation = (id: string) =>
    setPicked((cur) => (cur.includes(id) ? cur.filter((x) => x !== id) : [...cur, id]));
  const startSelected = () => {
    const d = todayWib();
    const items = TRIAGE_SITUATIONS.filter((s) => picked.includes(s.id)).map((s) => s.build(d));
    if (items.length) onStartSituations(items);
  };
  return (
    <>
      <section className="hero">
        <div className="wrap">
          <div
            className="heroArt"
            role="img"
            aria-label="Ilustrasi timbangan Mizan kuningan, kitab catatan harta, koin, lengkungan geometris Islami, kubah masjid, dan bulan sabit"
          />
          <div className="copy">
            <div className="eyebrow">Sistem pakar zakat muzakki</div>
            <h1>
              Pahami kewajiban
              <br />
              <em>zakat Anda.</em>
            </h1>
            <p>
              Catat penghasilan dan harta Anda. Lihat mana yang perlu dizakati,
              berapa jumlahnya, dan apa yang masih perlu diperiksa.
            </p>
            <div className="actions">
              <button className="btn" onClick={() => document.getElementById("mulai-kondisi")?.scrollIntoView({ behavior: "smooth" })}>
                <Layers /> Mulai dari kondisi saya
              </button>
              <button className="btn line" onClick={() => document.getElementById("jenis")?.scrollIntoView({ behavior: "smooth" })}>
                <Calculator /> Periksa satu jenis harta
              </button>
            </div>
            <div className="copy-aux">
              <button className="plain" onClick={() => go("penilaian/menyeluruh")}>
                <Layers size={16} /> Susun portofolio menyeluruh
              </button>
              <button className="plain" onClick={() => go("penilaian/studi-kasus")}>
                <FolderOpen size={16} /> Muat Studi Kasus Utama
              </button>
              <button className="plain" onClick={() => go("contoh/T3")}>
                <PlayCircle size={16} /> Lihat contoh hasil
              </button>
            </div>
          </div>
        </div>
      </section>
      <main className="wrap home">
        <section id="mulai-kondisi" className="sheet triage-box" aria-label="Panduan situasi saya">
          <div className="eyebrow">Mulai dari kondisi Anda</div>
          <h2>Tidak yakin mana yang perlu dizakati? Centang kondisi Anda.</h2>
          <p>Pilih satu atau beberapa keadaan keuangan Anda di bawah. Sistem menyiapkan formulir khusus tanpa istilah fikih yang membingungkan.</p>
          <div className="triage-list">
            {TRIAGE_SITUATIONS.map((s) => (
              <label key={s.id} className="triage-item">
                <input
                  type="checkbox"
                  checked={picked.includes(s.id)}
                  onChange={() => toggleSituation(s.id)}
                />
                <span>{s.label}</span>
              </label>
            ))}
          </div>
          <div className="actions">
            <button type="button" className="btn" disabled={!picked.length} onClick={startSelected}>
              Buat formulir sesuai kondisi saya{picked.length ? ` (${picked.length})` : ""}
            </button>
          </div>
        </section>
        <div id="jenis"><Picker home choose={(k) => go("penilaian/" + k)} /></div>
        <section className="sheet home-faq" aria-label="Pahami Zakat Sebelum Menunaikannya">
          <div className="split">
            <div>
              <div className="eyebrow">Edukasi dasar muzakki</div>
              <h2>Pahami Zakat Sebelum Menunaikannya</h2>
              <p>Ringkasan singkat konsep inti agar Anda memahami syarat, batasan waktu, dan hasil penilaian dengan tenang.</p>
            </div>
            <a className="btn line" href="#panduan">
              <BookOpen size={17} /> Buka Panduan Zakat
            </a>
          </div>
          <div className="faq-list">
            {(db.education?.dashboard_faq_ids || [])
              .map((id: string) => (db.education?.concepts || []).find((c: any) => c.id === id))
              .filter(Boolean)
              .map((c: any) => (
                <details key={c.id} className="faq-item">
                  <summary>{c.question}</summary>
                  <p>{c.short_answer}</p>
                  <p><small><strong>Contoh:</strong> {c.example}</small></p>
                  <p><small><strong>Batas/pengecualian:</strong> {c.exceptions}</small></p>
                  <div className="edu-meta-links">
                    <a href={`#panduan/${c.id}`}>Baca pembahasan lengkap &amp; rujukan →</a>
                  </div>
                </details>
              ))}
          </div>
        </section>
        <aside className="stripe">
          <Leaf />
          <div>
            <h3>Setiap hasil bisa ditelusuri ke sumber dan bukti mesin.</h3>
            <p>
              Periksa matriks kompetensi, dalil Al-Qur'an dan hadis, fatwa MUI,
              regulasi Indonesia, serta jejak Pellet v2.2.0.
            </p>
          </div>
          <a className="btn line" href="#referensi">
            Buka referensi
          </a>
        </aside>
      </main>
    </>
  );
}
function Connection({ close }) {
  const [url, set] = useState(current() || "http://127.0.0.1:8000"),
    [msg, error] = useState("");
  return (
    <Overlay close={close}>
      <div className="eyebrow">Sambungan penilaian</div>
      <h2>Hubungkan FastAPI</h2>
      <p>
        Jalankan paket lokal dengan <code>./run</code> atau hubungkan server
        tepercaya Anda. Data yang dikirim untuk penilaian disimpan pada server
        itu. Browser dapat meminta akses jaringan lokal.
      </p>
      <label>
        Alamat server
        <input value={url} onChange={(e) => set(e.target.value)} />
      </label>
      <p role="alert">{msg}</p>
      <div className="actions">
        <button
          className="btn"
          onClick={async () => {
            try {
              await connect(url, db.sha256);
              close();
            } catch (e: any) {
              error(
                e.message +
                  " Pastikan server dan izin akses jaringan tersedia.",
              );
            }
          }}
        >
          Uji dan hubungkan
        </button>
        {connected() && (
          <button
            className="plain"
            onClick={() => {
              connect("", db.sha256);
              close();
            }}
          >
            Putuskan
          </button>
        )}
      </div>
      <p>
        <a href="/mizan.zip" download>
          Unduh aplikasi dan pemasang Pellet
        </a>
      </p>
    </Overlay>
  );
}
function Overlay({ children, close }) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    ref.current?.showModal();
  }, []);
  return (
    <dialog ref={ref} onCancel={close}>
      <button className="plain quit" aria-label="Tutup" onClick={close}>
        <X />
      </button>
      {children}
    </dialog>
  );
}
const CURRENCY_KEYS = new Set([
  "debt",
  "personal_debt",
  "minimum",
  "peak",
  "price",
  "paddy",
  "custody_amount",
  "previously_accounted",
  "net_profit",
  "inventory", "raw_materials", "finished_goods",
  "operating_cash",
  "receivables",
  "fixed_operational", "short_term_investments", "non_halal_income", "doubtful_receivables",
  "excluded_assets", "tax_payable", "long_term_current_portion", "customer_advances",
]);
function parseHumanNumber(raw: any, key = "", mod = "", kind = "") {
  let s = String(raw || "").trim();
  if (!s) return "";
  if (s.toLowerCase().startsWith("rp")) s = s.slice(2).trim();
  const isIdrMetal = key === "amount" && mod === "MET" && kind === "OTHER_PRECIOUS_METAL";
  const isIdr =
    CURRENCY_KEYS.has(key) ||
    (key === "amount" && ["INC", "MON", "TRD", "FSH", "MIN", "IND", "RIK", "CORP"].includes(mod)) ||
    isIdrMetal;
  if (isIdr) {
    const m = /^(-?(?:\d+(?:[.,]\d+)?|\d{1,3}(?:\.\d{3})+(?:,\d+)?))\s*(jt|juta|rb|ribu)$/i.exec(s);
    if (m) {
      const base = parseHumanNumber(m[1], key, mod, kind);
      const n = Number(base);
      if (Number.isFinite(n)) {
        const mult = /^j/i.test(m[2]) ? 1000000 : 1000;
        return String(n * mult);
      }
    }
  }
  s = s.replace(/\s+/g, "");
  if (s.includes(",") && s.includes(".")) s = s.replace(/\./g, "").replace(",", ".");
  else if (/^-?\d{1,3}(\.\d{3}){2,}$/.test(s)) s = s.replace(/\./g, "");
  else if (
    /^-?\d{1,3}\.\d{3}$/.test(s) &&
    (CURRENCY_KEYS.has(key) ||
      ["shares", "dependents"].includes(key) ||
      (key === "amount" && ["INC", "MON", "TRD", "FSH", "MIN", "IND", "RIK", "LIV", "CORP"].includes(mod)) ||
      isIdrMetal)
  )
    s = s.replace(/\./g, "");
  else s = s.replace(",", ".");
  return s;
}
// Group only rupiah and whole counts. Leave weights, purity and ratios untouched.
function groupDigits(value: string, prevValue = "") {
  if (!/^-?[\d.]+(?:,\d*)?$/.test(value)) return value;
  if (value.includes(".") && !/\.\d{3}(?:[.,]|$)/.test(value) && !/\.\d{3}/.test(prevValue)) {
    return value;
  }
  const [whole, fraction] = value.split(",");
  const digits = whole.replace(/\./g, "").replace(/^(-?)0+(?=\d)/, "$1");
  return digits.replace(/\B(?=(\d{3})+(?!\d))/g, ".") + (fraction === undefined ? "" : ","+fraction);
}
function validateNumericField(def: any, rawVal: string, d: any) {
  const s = String(rawVal || "").trim();
  if (!s) return { valid: true, normalized: "", message: "" };
  const normalized = parseHumanNumber(s, def.key, d.module || "", d.kind || "");
  if (def.type === "integer") {
    if (!/^(0|[1-9]\d*)$/.test(normalized)) {
      return { valid: false, normalized, message: "Isi bilangan bulat 0 atau lebih (misalnya 0, 1, atau 2)." };
    }
    if (def.key === "dependents" && Number(normalized) > 100) {
      return { valid: false, normalized, message: "Jumlah tanggungan maksimal 100 jiwa." };
    }
    return { valid: true, normalized, message: "" };
  }
  const allowNegative = def.key === "net_profit";
  if (!/^-?(0|[1-9]\d*)(\.\d+)?$/.test(normalized)) {
    return { valid: false, normalized, message: "Gunakan angka yang valid (misalnya 10.000.000 atau 10 jt)." };
  }
  if (!allowNegative && Number(normalized) < 0) {
    return { valid: false, normalized, message: "Nominal atau jumlah tidak boleh negatif (isi 0 atau lebih)." };
  }
  if (["purity", "fraction", "share_fraction"].includes(def.key) && Number(normalized) > 1) {
    return { valid: false, normalized, message: "Isi angka antara 0 dan 1 (misalnya 0,75 atau 1)." };
  }
  return { valid: true, normalized, message: "" };
}
function Field({ def, d, change, useAdminPrice = true }: any) {
  const group = (def.type==="integer" && def.key!=="dependents") || CURRENCY_KEYS.has(def.key) ||
    (def.key==="amount" && (["INC","MON","TRD","FSH","MIN","IND","RIK","CORP"].includes(d.module)
      || d.kind==="OTHER_PRECIOUS_METAL"));
  const value = d[def.key] || "";
  const cursor = useRef<{input:HTMLInputElement,offset:number} | null>(null);
  React.useLayoutEffect(()=>{
    if (cursor.current) {
      const {input,offset} = cursor.current;
      if (document.activeElement === input) input.setSelectionRange(offset,offset);
      cursor.current=null;
    }
  });
  function onChange(e:any) {
    const input = e.currentTarget;
    let raw = input.value;
    if (e.nativeEvent.isComposing) return change(def.key, raw);
    const allowCurrencyShorthand = CURRENCY_KEYS.has(def.key) ||
      (def.key === "amount" && ["INC", "MON", "TRD", "FSH", "MIN", "IND", "RIK", "CORP"].includes(d.module || "")) ||
      (def.key === "amount" && d.module === "MET" && d.kind === "OTHER_PRECIOUS_METAL");
    if (["decimal", "integer"].includes(def.type) && !group && !allowCurrencyShorthand) {
      raw = raw.replace(/[^0-9.,-]/g, "");
    }
    if (!group) return change(def.key, raw);
    const formatted = groupDigits(raw, value);
    if (raw !== formatted) {
      const before = raw.slice(0,input.selectionStart).replace(/\./g,"").length;
      let offset=0, count=0;
      while (offset<formatted.length && count<before) {
        if (formatted[offset++]!==".") count++;
      }
      cursor.current={input,offset};
    }
    change(def.key,formatted);
  }
  const props = {
    "data-field": def.key,
    value: group ? groupDigits(value, value) : value,
    onChange,
  };
  const isNum = ["decimal", "integer"].includes(def.type);
  const rawVal = String(d[def.key] || "").trim();
  const numCheck = isNum ? validateNumericField(def, rawVal, d) : { valid: true, normalized: "", message: "" };
  const normalizedNum = numCheck.normalized;
  const validNum = numCheck.valid;
  const showIdrPreview =
    isNum &&
    rawVal &&
    validNum &&
    (/[a-zA-Z]/.test(rawVal) || /\.\d{3}/.test(rawVal)) &&
    (CURRENCY_KEYS.has(def.key) ||
      (def.key === "amount" && ["INC", "MON", "TRD", "FSH", "MIN", "IND", "RIK", "CORP"].includes(d.module || "")) ||
      (def.key === "amount" && d.module === "MET" && d.kind === "OTHER_PRECIOUS_METAL"));
  const custodyConflict = (() => {
    if (def.key !== "custody_amount" || d.module !== "MON") return "";
    const bal = Number(parseHumanNumber(d.amount || "", "amount", "MON", d.kind || ""));
    const cus = Number(parseHumanNumber(rawVal, "custody_amount", "MON", d.kind || ""));
    if (rawVal && d.amount && Number.isFinite(bal) && Number.isFinite(cus) && cus > bal && bal >= 0) {
      return `Dana titipan (Rp${format(String(cus))}) melebihi saldo rekening (Rp${format(String(bal))}). Pastikan total saldo sudah mencakup porsi titipan.`;
    }
    return "";
  })();
  const custodyWarnId = custodyConflict ? `warn-custody-${d.module}-${def.key}` : undefined;
  return (
    <div className={"field-wrap" + (def.key === "purity" || (d.module === "MET" && def.key === "label") ? " field-wide" : "")}>
      <label>
        {def.label}
      {def.type === "select" ? (
        <span className="select">
          <select {...props}>
            <option value="">Pilih jawaban</option>
            {def.options.map(([k, t]: any) => (
              <option key={k} value={k}>
                {t}
              </option>
            ))}
          </select>
          <ChevronDown />
        </span>
      ) : (
        <input
          {...props}
          onKeyDown={e=>{
            if (!group) return;
            const el=e.currentTarget, pos=el.selectionStart;
            if (pos==null || pos!==el.selectionEnd) return;
            if (e.key==="Backspace" && el.value[pos-1]===".") el.setSelectionRange(pos-2,pos);
            if (e.key==="Delete" && el.value[pos]===".") el.setSelectionRange(pos,pos+2);
          }}
          type={["decimal", "integer"].includes(def.type) ? "text" : def.type}
          aria-invalid={!validNum || Boolean(custodyConflict) ? true : undefined}
          aria-describedby={custodyWarnId}
          inputMode={
            def.type === "decimal"
              ? "decimal"
              : def.type === "integer"
                ? "numeric"
                : undefined
          }
          placeholder={
            def.type === "decimal"
              ? def.key === "purity"
                ? "Misal: 1 (24K) atau 0.75 (18K)"
                : ["fraction", "share_fraction"].includes(def.key)
                  ? "Misal: 1 atau 0,7"
                  : def.key === "stock" && d.module === "FIT"
                    ? "Misal: 20"
                    : def.key === "needs" && d.module === "FIT"
                      ? "Misal: 10"
                      : def.key === "price"
                        ? "Misal: 2.000.000"
                        : def.key === "paddy"
                          ? "Misal: 8.000"
                          : def.key === "amount" && d.module === "MET" && d.kind !== "OTHER_PRECIOUS_METAL"
                            ? "Misal: 85 atau 100"
                            : def.key === "amount" && d.module === "AGR"
                              ? d.harvest_unit === "TON" ? "Misal: 1.5" : "Misal: 1000"
                              : def.key === "amount" && d.module === "INC"
                                ? "Misal: 10.000.000 atau 10 jt"
                                : "Misal: 10.000.000 atau 10000000"
              : def.type === "integer"
                ? def.key === "amount" && d.module === "LIV"
                  ? "Misal: 40"
                  : def.key === "dependents"
                    ? "Misal: 0 atau 3"
                    : "Masukkan jumlah"
                : ""
          }
        />
      )}
      {!validNum && (
        <small className="input-warn" role="alert">
          {numCheck.message}
        </small>
      )}
      {custodyConflict && (
        <small id={custodyWarnId} className="input-warn" role="alert">
          {custodyConflict}
        </small>
      )}
      {showIdrPreview && (
        <small className="parsed-preview">
          Terbaca sebagai Rp{format(normalizedNum)}
          {def.key === "price" && Number(normalizedNum) > 0 && ` · Nisab 85 g emas = Rp${format(String(Math.round(Number(normalizedNum) * 85)))}`}
          {def.key === "paddy" && Number(normalizedNum) > 0 && ` · Nisab 653 kg gabah = Rp${format(String(Math.round(Number(normalizedNum) * 653)))}`}
        </small>
      )}
      {isNum && rawVal && validNum && !showIdrPreview && (def.key === "price" || def.key === "paddy") && Number(normalizedNum) > 0 && (
        <small className="parsed-preview">
          {def.key === "price"
            ? `Nisab setara 85 g emas = Rp${format(String(Math.round(Number(normalizedNum) * 85)))}`
            : `Nisab 653 kg gabah = Rp${format(String(Math.round(Number(normalizedNum) * 653)))}`}
        </small>
      )}
      {(def.key === "price" || def.key === "paddy") && !rawVal && (() => {
        const expectedCode =
          def.key === "paddy"
            ? d.kind === "CORN" ? "CORN" : "PADDY"
            : d.module === "MET" && d.kind === "SILVER" && d.purpose !== "RESALE"
              ? "SILVER_999"
              : "GOLD_MAAL";
        const adminCovered =
          useAdminPrice &&
          livePrices?.prices?.some((p: any) => p.commodity === expectedCode);
        if (adminCovered) {
          return (
            <small className="parsed-preview">
              Kosongkan kolom ini untuk otomatis memakai harga resmi aktif di atas.
            </small>
          );
        }
        return (
          <span className="purity-chips">
            <button
              type="button"
              className="chip-btn"
              onClick={() => change(def.key, def.key === "price" ? "1.500.000" : "8.000")}
            >
              {def.key === "price"
                ? "Pakai acuan simulasi Rp1.500.000/g"
                : "Pakai acuan simulasi Rp8.000/kg"}
            </button>
            <small>Isian simulasi; sesuaikan dengan harga pasar pada tanggal penilaian sebelum menunaikan zakat.</small>
          </span>
        );
      })()}
      {def.key === "purity" && d.kind === "GOLD" && (
        <span className="purity-chips">
          {[
            ["1", "24K (1)"],
            ["0.916666666667", "22K (≈ 91,67%)"],
            ["0.75", "18K (0,75)"],
          ].map(([val, lbl]) => (
            <button
              key={val}
              type="button"
              className={"chip-btn" + (d.purity === val ? " active" : "")}
              onClick={() => change("purity", val)}
            >
              {lbl}
            </button>
          ))}
          <span className="select">
            <select aria-label="Pilih kadar emas dalam karat" value={
              Array.from({length:24},(_,i)=>i+1).find(k=>Math.abs(Number(d.purity)-k/24)<1e-12) || ""
            } onChange={e=>change("purity",e.target.value ? String(Number((Number(e.target.value)/24).toFixed(12))) : "")}>
              <option value="">Karat lainnya</option>
              {Array.from({length:24},(_,i)=><option key={i} value={i+1}>{i+1} karat</option>)}
            </select>
            <ChevronDown />
          </span>
        </span>
      )}
      {def.hint && <small>{def.hint}</small>}
      </label>
      {(() => {
        const fields = db.education?.contextual_help?.fields || {};
        const help = fields[`${d.module}:${def.key}`] || fields[def.key];
        if (!help) return null;
        return (
          <details className="field-guide">
            <summary><Info size={14} /> Penjelasan: {help.title}</summary>
            <p>{help.summary}</p>
            <small><strong>Mengapa ditanyakan:</strong> {help.why_needed}</small>
            {help.topic_id && (
              <div className="edu-meta-links">
                <a href={`#panduan/${help.topic_id}`}>Buka panduan {help.title} →</a>
              </div>
            )}
          </details>
        );
      })()}
    </div>
  );
}
const CORPORATE_BALANCE_EXTRAS = [
  "short_term_investments", "non_halal_income", "fixed_operational", "doubtful_receivables",
  "excluded_assets", "long_term_current_portion", "customer_advances",
];
const CORPORATE_BALANCE_FIELDS = [
  "balance_mode", "amount", "inventory", "operating_cash", "receivables", "debt", "due", "cycle",
  ...CORPORATE_BALANCE_EXTRAS,
];

function splitEntryFields(m: any, row: any, academic = false, singleIncome = true) {
  const security = ["SHARE", "SUKUK", "MUTUAL_FUND"].includes(row.kind);
  const nonIncome = ["INTERNAL_TRANSFER", "LOAN_PROCEED"].includes(row.kind);
  const businessComp = row.balance_mode === "COMPONENTS";
  const debtFields = m.key === "CORP" ? ["debt", "tax_payable", "long_term_current_portion", "customer_advances"] : ["debt"];
  const hasDebt = debtFields.some(key => Number(parseHumanNumber(row[key], key, m.key)) > 0);
  const advancedKeys = new Set<string>(["document", "lawful", "personal_debt"]);
  if (m.key === "INC") {
    advancedKeys.add("month");
    advancedKeys.add("period_mode");
    advancedKeys.add("previously_accounted");
    if (singleIncome) advancedKeys.add("complete");
  } else if (m.key === "MON" && !security) {
    ["minimum", "peak", "since", "recovery_date", "complete", "continuous"].forEach((k) =>
      advancedKeys.add(k),
    );
    if (row.owner !== "JOINT") {
      advancedKeys.add("owner");
      advancedKeys.add("owner_scope");
      advancedKeys.add("share_fraction");
    }
  } else if (m.key === "MON" && security) {
    ["profit_definition", "issuerId", "complete", "continuous"].forEach((k) =>
      advancedKeys.add(k),
    );
    if (row.owner !== "JOINT") {
      advancedKeys.add("owner");
      advancedKeys.add("owner_scope");
      advancedKeys.add("share_fraction");
    }
  } else if (m.key === "MET") {
    ["pledged", "complete", "continuous"].forEach((k) => advancedKeys.add(k));
    if (row.purpose !== "RESALE" && row.kind !== "OTHER_PRECIOUS_METAL") {
      advancedKeys.add("price");
    }
    if (row.owner !== "JOINT") {
      advancedKeys.add("owner");
      advancedKeys.add("owner_scope");
      advancedKeys.add("share_fraction");
    }
  } else if (m.key === "TRD" || m.key === "IND") {
    ["owner", "fraction", "continuous"].forEach((k) => advancedKeys.add(k));
  } else if (m.key === "CORP") {
    const extra = row.kind === "CORPORATE_SERVICE_PROFIT"
      ? ["fraction", "entity_zakat_settled", "tax_payable"]
      : CORPORATE_BALANCE_EXTRAS;
    ["calendar_basis", "owner", "continuous", "lawful", "tax_deductible", "profit_definition", "cycle", ...extra]
      .forEach(k => advancedKeys.add(k));
  } else if (m.key === "AGR") {
    ["rice_standard", "group", "quality", "costs", "complete"].forEach((k) => advancedKeys.add(k));
  } else if (m.key === "LIV") {
    ["continuous", "complete"].forEach((k) => advancedKeys.add(k));
  } else if (m.key === "FIT") {
    ["birth", "death", "stock", "needs"].forEach((k) => advancedKeys.add(k));
  } else if (m.key === "FSH" || m.key === "MIN") {
    ["costs", "continuous"].forEach((k) => advancedKeys.add(k));
  }

  const proofFor = row.kind==="SHARE" ? "status saham dan cakupan emiten" :
    row.rights==="DOCUMENTED" ? "hak atas harta" :
    m.key==="FIT" && row.location==="MANUAL" ? "jadwal setempat" :
    m.key==="MON" && (row.minimum || row.peak || row.since) ? "saldo minimum dan harga maksimum dalam periode yang sama" : "";
  if (row.balance_reset === "DROPPED_BELOW") advancedKeys.delete("recovery_date");
  if (row.price || row.paddy) advancedKeys.delete("document");
  if (m.key === "FIT" && row.surplus_declared === "UNKNOWN") {
    advancedKeys.delete("stock");
    advancedKeys.delete("needs");
  }
  if (m.fields.some(f => f.key === "owner") && row.owner === "OWN") advancedKeys.add("owner");
  const filtered = m.fields
    .filter((x: any) => {
      if (x.key === "lawful") return false;
      if (x.key.startsWith("proof_")) return Boolean(proofFor);
      if (x.key === "document") return Boolean(row.price || row.paddy || row.document) && !["FIT","RIK"].includes(m.key);
      if (x.key === "share_fraction" && row.owner !== "JOINT") return false;
      if (x.key === "cutoff" && row.location !== "MANUAL" && !row.cutoff) return false;
      if (x.key === "rice_standard" && (m.key !== "AGR" || row.kind !== "RICE")) return false;
      if (x.key === "recovery_date" && row.balance_reset !== "DROPPED_BELOW") return false;
      if (["raw_materials", "finished_goods"].includes(x.key) && (m.key !== "IND" || !businessComp)) return false;
      if (m.key === "MON" && ["CUSTODY", "BORROWED"].includes(row.owner) &&
          !["label", "kind", "owner", "amount", "owner_scope"].includes(x.key)) return false;
      if (m.key === "INC" && nonIncome && ["receipt_status", "complete", "previously_accounted"].includes(x.key))
        return false;
      if (m.key === "MET" && row.kind === "OTHER_PRECIOUS_METAL" && x.key === "purity")
        return false;
      if (m.key === "MET" && row.purpose === "DAILY_USE" && x.key === "held")
        return false;
      if (
        m.key === "MON" &&
        (security
          ? [
              "custody_amount",
              "minimum",
              "peak",
              "since",
              "balance_reset",
              "recovery_date",
              ...(row.kind === "SHARE" && row.intent === "LONG_TERM" && ["INDUSTRY","SERVICES","EXTRACTIVE"].includes(row.sector)
                ? [] : ["net_profit", "profit_definition"]),
            ]
          : [
              "intent",
              "sector",
              "issuer",
              "issuerId",
              "shares",
              "net_profit",
              "profit_definition",
            ]
        ).includes(x.key)
      )
        return false;
      if (m.key === "TRD" || m.key === "IND") {
        if (businessComp ? x.key === "amount" :
            ["inventory", "operating_cash", "receivables", "fixed_operational"].includes(x.key)) return false;
      }
      if (m.key === "CORP") {
        if (row.kind === "CORPORATE_SERVICE_PROFIT") {
          if (CORPORATE_BALANCE_FIELDS.includes(x.key)) return false;
        } else {
          if (["net_profit", "profit_definition"].includes(x.key)) return false;
          const componentOnly = ["inventory", "operating_cash", "receivables", "short_term_investments"];
          if (businessComp ? x.key === "amount" : componentOnly.includes(x.key)) return false;
        }
      }
      if ((m.key === "TRD" || m.key === "IND" || m.key === "CORP") && !hasDebt && x.key === "due")
        return false;
      if (m.key === "FIT" && x.key === "local_tariff_region_code" && row.unit !== "IDR")
        return false;
      if (m.key === "LIV" && x.key === "livestock_standard" && !academic)
        return false;
      if (
        m.key === "IND" &&
        (row.kind === "BUSINESS_SERVICE" ? x.key === "price" : x.key === "paddy")
      )
        return false;
      return true;
    })
    .map((field: any) => {
      if (field.key==="proof_issuer") return {...field, hint:"Opsional untuk mencatat rujukan "+proofFor+". Jika kosong, penilaian tetap memakai data yang Anda isi."};
      if (field.key==="price" || field.key==="paddy") return {...field, hint:"Gunakan harga pada tanggal penilaian. Mizan menghitung berdasarkan angka yang Anda masukkan."};
      if (m.key === "MON" && field.key === "amount" && !security) {
        return {
          ...field,
          label: ["CUSTODY", "BORROWED"].includes(row.owner)
            ? "Nominal dana titipan / pinjaman (Rp)"
            : row.owner === "JOINT"
              ? "Nilai porsi milik Anda (Rp)"
              : "Total saldo rekening / kas (Rp)",
          hint: ["CUSTODY", "BORROWED"].includes(row.owner)
            ? "Dana pihak lain tidak wajib Anda zakati; tetap dicatat agar terpisah jelas."
            : "Isi saldo sesuai rekening (termasuk titipan jika tercampur). Porsi titipan dipisahkan pada kolom berikutnya.",
        };
      }
      if (m.key === "MON" && field.key === "held" && !security)
        return {...field, label: "Saldo stabil di atas nisab sejak tanggal",
          hint:"Jika riwayatnya belum diketahui, catat tanggal mulai memiliki dana dan pilih riwayat yang sesuai di bawah."};
      if (m.key === "AGR" && field.key === "amount" && row.harvest_unit === "TON")
        return {...field, label: "Porsi hasil panen (ton)"};
      if (m.key === "INC" && field.key === "received" && row.receipt_status === "EXPECTED")
        return {...field, label: "Perkiraan tanggal penerimaan"};
      if (m.key === "INC" && field.key === "complete") {
        return {
          ...field,
          label: "Semua penerimaan bulan ini sudah dicatat",
          hint: "Tambahkan gaji, bonus, atau penerimaan lain sebagai entri terpisah jika ada.",
        };
      }
      if (m.key === "INC" && field.key === "month") {
        const derived = row.received ? String(row.received).slice(0, 7) : "";
        return {
          ...field,
          label: "Bulan penerimaan yang dinilai",
          hint: derived
            ? `Terdeteksi otomatis dari tanggal terima (${derived}). Isi hanya jika ingin menilai bulan lain.`
            : "Kosongkan bila sudah mengisi tanggal penerimaan; sistem menurunkannya otomatis.",
        };
      }
      return field;
    });

  const primary = filtered.filter((f: any) => !advancedKeys.has(f.key));
  const advanced = filtered.filter((f: any) => advancedKeys.has(f.key));
  const hasAdvancedValues = Boolean(row.minimum || row.peak || row.since || row.previously_accounted ||
    (row.month && row.month !== String(row.received || "").slice(0, 7)) || row.personal_debt ||
    row.owner_scope === "SECONDARY" || row.pledged === "TRUE" || row.group ||
    (row.costs && row.costs !== "NONE") || (row.quality && row.quality !== "TRUE"));
  return { primary, advanced, hasAdvancedValues };
}

const COMMODITY_LOWER_LABELS: Record<string, string> = {
  GOLD_MAAL: "emas 24K",
  SILVER_999: "perak 999",
  PADDY: "gabah (GKP)",
  CORN: "jagung pipilan",
  RICE_MEDIUM: "beras medium",
  RICE_PREMIUM: "beras premium",
  CATTLE: "sapi/kerbau",
  GOAT_SHEEP: "kambing/domba",
};

function CardPrice({ row, enabled, at, region }: any) {
  if (row.module === "MON" && ["CUSTODY", "BORROWED"].includes(row.owner)) return null;
  const code = row.module === "AGR" || row.kind === "BUSINESS_SERVICE" ? (row.kind === "CORN" ? "CORN" : "PADDY") :
    row.module === "LIV" ? LIVESTOCK_PRICE_COMMODITIES[row.kind] :
    row.module === "MET" && row.kind === "SILVER" && row.purpose !== "RESALE" ? "SILVER_999" :
    ["MON", "TRD", "IND", "MIN", "FSH", "CORP", "MET"].includes(row.module) ? "GOLD_MAAL" : null;
  const manual = row[code === "PADDY" ? "paddy" : "price"];
  const price = enabled && code && livePrices?.requestDate === at && livePrices?.requestRegion === region &&
    livePrices.prices?.find(p => p.commodity === code);
  const priceLine = price && !manual
    ? `Acuan harga hari ini: Rp ${format(price.value_idr)}${COMMODITY_UNIT_SHORT[price.unit] || ""} untuk ${COMMODITY_LOWER_LABELS[code] || code}`
    : "";
  if (row.module === "FSH") {
    return <p className="card-price">
      Zakat perikanan dibayarkan dari keuntungan bersih saat panen (setelah ikan terjual), bukan saat ikan masih dipelihara/diternak, dengan nisab setara 85 gram emas.
      {priceLine && <small>{priceLine}</small>}
    </p>;
  }
  if (!priceLine) return null;
  const isRice = row.module === "AGR" && row.kind === "RICE";
  const agrConversionNote = row.module === "AGR" && row.kind && !["PADDY", "CORN", "RICE"].includes(row.kind);
  const suffix = isRice
    ? row.rice_standard === "BPS_SKGB_6402"
      ? " · Konversi P41: BPS SKGB 2018 (64,02%)"
      : row.rice_standard === "MANUAL_REVIEW"
        ? " · Konversi P41: ditahan untuk telaah dokumen"
        : " · Konversi P41: 524 kg beras = 653 kg gabah"
    : agrConversionNote
      ? " · Perlu konversi setara gabah (P41)"
      : "";
  return <p className="card-price">
    {priceLine}{suffix}
  </p>;
}

function InputForm({ d, set, add, remove, task }: any) {
  const update = (i, k, v) => {
    const items = d.items.map((x, j) => {
      if (j !== i) return x;
      const row = {...x, [k]:v};
      if (k === "link") delete row.target;
      if (k === "location") delete row.cutoff;
      if (k === "kind" && x.kind !== v && x.module === "MON") {
        for (const field of ["intent","issuer","issuerId","shares","sector","net_profit","profit_definition",
          "custody_amount","balance_reset","recovery_date","minimum","peak","since"]) delete row[field];
      }
      if (k === "owner" && v !== "JOINT") delete row.share_fraction;
      if (k === "balance_reset") delete row.recovery_date;
      return row;
    });
    set({...d, items});
  };
  const changeProfile = (k, v) =>
    set({
      ...d,
      [k]: v,
      ...(k === "date"
        ? {
            items: d.items.map((x: any) =>
              x.module === "AGR" && x.harvested_on === d.date ? { ...x, harvested_on: v } : x,
            ),
          }
        : {}),
    });
  const incomes = d.items.filter(x => x.module === "INC" && x.receipt_status === "RECEIVED"
    && !["INTERNAL_TRANSFER","LOAN_PROCEED"].includes(x.kind) && x.received && x.received <= d.date);
  const months = Array.from(new Set(incomes.map(x => x.received.slice(0,7))));

  return (
    <>
      <section className="sheet" id="assessment-date">
        <h3>Kapan harta dinilai?</h3>
        <p>Gunakan tanggal yang sama untuk saldo dan harga acuan.</p>
        <div className="fields">
          {db.common
            .filter((x) => x.key === "date")
            .map((x) => (
              <Field key={x.key} def={x} d={d} change={changeProfile} />
            ))}
        </div>
        <details className="form-details"><summary>Wilayah dan acuan harga</summary>
            <div className="fields">
              {db.regions && (
                <label>
                  Wilayah yurisdiksi / acuan harga (opsional)
                  <span className="select">
                    <select
                      value={d.region_code || ""}
                      onChange={(e) => changeProfile("region_code", e.target.value)}
                    >
                      <option value="">Otomatis / Nasional</option>
                      {db.regions.map((r: any) => (
                        <option key={r.code} value={r.code}>
                          {r.label} ({r.code})
                        </option>
                      ))}
                    </select>
                    <ChevronDown />
                  </span>
                  <small>Dipakai untuk mencocokkan tarif Fitrah daerah dan observasi harga pasar resmi.</small>
                </label>
              )}
              <label>
                Pemakaian harga resmi Admin (Antam / Bapanas)
                <span className="select">
                  <select
                    value={d.use_admin_price === false ? "FALSE" : "TRUE"}
                    onChange={(e) => changeProfile("use_admin_price", e.target.value !== "FALSE")}
                  >
                    <option value="TRUE">Gunakan harga resmi Admin bila tersedia (otomatis)</option>
                    <option value="FALSE">Jangan pakai harga Admin — hanya nilai isian form</option>
                  </select>
                  <ChevronDown />
                </span>
              </label>
            </div>
        </details>
      </section>
      {d.items.map((row, i) => {
        const m = moduleOf(row.module),
          Icon = icons[row.module];

        const { primary, advanced, hasAdvancedValues } = splitEntryFields(
          m,
          row,
          task === "T4",
          d.items.filter(item => item.module === "INC").length === 1,
        );
        const kindLabel = m.fields
          .find((f: any) => f.key === "kind")
          ?.options?.find(([v]: any) => v === row.kind)?.[1];
        const cardTitle = row.label || (m.key === "CORP"
          ? (row.kind === "CORPORATE_SERVICE_PROFIT" ? "Perusahaan · Laba Bersih" : "Perusahaan · Aktiva Lancar Neto")
          : kindLabel || m.title);
        const valTag = summaryDisplay(row);
        const eligible = (link, other) => {
          if (link === "FROM_INCOME") return m.key === "MON" && other.module === "INC" &&
            !["INTERNAL_TRANSFER","LOAN_PROCEED"].includes(other.kind) && other.receipt_status === "RECEIVED";
          if (link === "INTERNAL_TRANSFER") return other.module === "MON" &&
            (m.key === "MON" || row.kind === "INTERNAL_TRANSFER");
          if (link === "FROM_BUSINESS") return ["TRD","IND"].includes(other.module) && m.key === "MON";
          return link === "SAME_ECONOMIC_ASSET" && !["INC","FIT"].includes(m.key) && !["INC","FIT"].includes(other.module);
        };
        const relations = db.relation.options.filter(([code]) => code === "NONE" ||
          d.items.some((other,j) => j !== i && eligible(code,other)));
        const emptyPrimaryAmount =
          d.items.length > 1 &&
          row.module === "INC" &&
          !(row.amount && String(row.amount).trim());
        return (
          <section key={i} className="sheet" id={"item-"+(i+1)}>
            <div className="split">
              <h3>
                <Icon /> {cardTitle}{" "}
                <small>
                  #{i + 1} ·{" "}
                  {valTag !== "—" ? valTag : "nominal/nilai belum diisi"}
                </small>
              </h3>
              <button
                disabled={task === "T4"} title={task === "T4" ? "Kembali ke penilaian awal untuk menghapus catatan." : "Hapus"}
                className="icon plain"
                aria-label={"Hapus entri " + (i + 1)}
                onClick={() => remove(i)}
              >
                <Trash2 />
              </button>
            </div>
            <CardPrice row={row} enabled={d.use_admin_price !== false} at={d.date} region={d.region_code || ""}/>
            <div className="fields">
              {m.key === "MON" && !["SHARE","SUKUK","MUTUAL_FUND"].includes(row.kind) &&
                d.items.filter(x=>x.module==="MON" && !["SHARE","SUKUK","MUTUAL_FUND"].includes(x.kind) &&
                  !["CUSTODY","BORROWED"].includes(x.owner)).length>1 &&
                <p className="assumed">Untuk beberapa rekening, gunakan rincian lanjutan pada satu rekening.
                  Cantumkan minimum gabungan dana pribadi, harga emas tertinggi dan awal periode yang sama.</p>}
              {primary.map((x) => (
                <Field
                  key={x.key}
                  def={x}
                  d={row}
                  useAdminPrice={d.use_admin_price !== false}
                  change={(k, v) => update(i, k, v)}
                />
              ))}
              {(relations.length > 1 || row.link && row.link !== "NONE") && (
                <>
                  <Field
                    def={{...db.relation, options:relations, label:"Apakah ada kaitan dengan catatan lain?",
                      hint:"Tandai dana dari penghasilan, perpindahan uang, atau harta yang juga tercatat di tempat lain."}}
                    d={row}
                    change={(k, v) => update(i, k, v)}
                  />
                  {row.link && row.link !== "NONE" && (
                    <Field
                      def={{
                        key: "target",
                        type: "select",
                        label: "Entri terkait",
                        hint: "Pilih entri lain yang berhubungan dengan harta atau arus dana ini.",
                        options: d.items
                          .map((item, j) => ({ item, j }))
                          .filter(({ item, j }) => j !== i && eligible(row.link, item))
                          .map(({ item, j }) => [
                            String(j + 1),
                            j + 1 + " · " + (item.label || moduleOf(item.module).title),
                          ]),
                      }}
                      d={{ ...row, target: row.target ? String(row.target) : "" }}
                      change={(k, v) => update(i, k, v)}
                    />
                  )}
                </>
              )}
            </div>
            {advanced.length > 0 && (
              <details
                className="form-details"
                open={hasAdvancedValues ? true : undefined}
              >
                <summary>
                  Rincian lanjutan ({m.title.toLowerCase()})
                </summary>
                <div className="fields">
                  {advanced.map((x) => (
                    <Field
                      key={x.key}
                      def={x}
                      d={row}
                      useAdminPrice={d.use_admin_price !== false}
                      change={(k, v) => update(i, k, v)}
                    />
                  ))}
                </div>
                {m.key === "INC" && (
                  <p>
                    <small>
                      SK Ketua BAZNAS No. 15 Tahun 2026 menilai zakat penghasilan dari penerimaan bruto (tanpa pengurang kebutuhan pokok). Untuk pengecekan akumulasi setahun penuh (nisab Rp{format(db.parameters?.P25?.value_decimal || "91681728")}), jumlahkan penerimaan 12 bulan atau gunakan periode tahunan pada mode JSON.
                    </small>
                  </p>
                )}
              </details>
            )}
            {emptyPrimaryAmount && (
              <div className="notice card-missing-hint">
                <Info />
                <span>
                  Nominal pada komponen #{i + 1} masih kosong — isi nominalnya atau
                  hapus kartu ini (ikon tempat sampah) jika hanya ada satu
                  penghasilan.
                </span>
              </div>
            )}
            {m.key === "INC" && !d.items.slice(i+1).some(x => x.module === "INC") && (
              <>
              {months.map(month => {
                const amounts = incomes.filter(x => x.received.startsWith(month)).map(x => parseHumanNumber(x.amount,"amount","INC"));
                return <p key={String(month)} className="ledger">Diterima · {String(month)} <strong>{amounts.every(v => v && Number(v)>=0) ?
                  "Rp"+format(amounts.reduce((n,v) => n+Number(v),0)) : "Nominal belum lengkap"}</strong>
                  <small>Di luar perkiraan, pinjaman, dan transfer sendiri. Periksa satu bulan per penilaian.</small></p>;
              })}
              <div className="inline-add-wrap">
                <button
                  type="button"
                  className="btn line"
                  onClick={() => add("INC")}
                >
                  <Plus />
                  Tambah komponen penghasilan
                </button>
                <small>
                  Gunakan hanya bila ada penghasilan lain pada bulan yang sama
                  (Bonus, THR, Komisi, atau Freelance).
                </small>
              </div></>
            )}
          </section>
        );
      })}
      <button className="plain add" onClick={() => add()}>
        <Plus />
        Tambah harta atau penghasilan
      </button>
    </>
  );
}
function quickScenarios(base: any) {
  const options: any[] = [];
  base.items.forEach((row, i) => {
    const add = (label, changes) => options.push({
      id: i+"-"+label, label: label+" · "+(row.label || moduleOf(row.module).title+" "+(i+1)),
      apply: copy => {
        Object.assign(copy.items[i], changes);
        return copy;
      }
    });
    if (row.module === "INC" && !["LOAN_PROCEED","INTERNAL_TRANSFER"].includes(row.kind)) {
      if (row.receipt_status === "EXPECTED")
        add(row.kind === "BONUS" ? "Simulasikan bonus sudah diterima" : "Sudah diterima pada tanggal penilaian",
          {receipt_status:"RECEIVED", received:base.date});
      else if (row.receipt_status === "RECEIVED") add("Belum diterima", {receipt_status:"EXPECTED"});
    }
    if (row.module === "MET" && row.kind === "GOLD")
      row.purpose === "RESALE" ? add("Simpan sebagai emas pribadi", {purpose:"SAVING"})
        : add("Jadikan stok dagangan", {purpose:"RESALE"});
    if (row.module === "AGR" && row.kind === "PADDY")
      row.irrigation === "NATURAL_ONLY" ? add("Gunakan irigasi berbiaya", {irrigation:"PAID_ONLY"})
        : add("Gunakan air hujan", {irrigation:"NATURAL_ONLY"});
    if (row.module === "MON" && row.owner === "OWN" && row.custody_amount)
      add("Seluruh saldo menjadi milik pribadi", {custody_amount:"0"});
  });
  return options;
}
const todayWib = () => new Intl.DateTimeFormat("sv-SE",{timeZone:"Asia/Jakarta"}).format(new Date());
function defaultItemFor(key: string, assessDate = todayWib()) {
  const modKey = key === "MON_SHARE" ? "MON" : key;
  const m = moduleOf(modKey);
  const keys = new Set((m?.fields || []).map((f: any) => f.key));
  const item: any = { module: modKey };
  if (keys.has("lawful")) item.lawful = "LAWFUL";
  if (modKey === "FIT") {
    item.unit = "KG_FOOD";
    item.dependents = "0";

    item.birth = "BEFORE_RAMADAN";
    item.death = "NONE";
  } else if (modKey === "INC") {
    item.kind = "SALARY";
    item.receipt_status = "RECEIVED";
    item.received = assessDate;
    item.complete = "TRUE";
  } else if (modKey === "MET") {
    item.kind = "GOLD";

    item.owner = "OWN";
    item.continuous = "TRUE";
    item.complete = "TRUE";
  } else if (modKey === "MON") {
    if (key === "MON_SHARE") item.kind = "SHARE";
    item.owner = "OWN";
    item.continuous = "TRUE";
    item.complete = "TRUE";
  } else if (modKey === "TRD" || modKey === "IND") {
    item.balance_mode = "TOTAL";

    item.fraction = "1";
    item.owner = "OWN";
    item.continuous = "TRUE";
    item.cycle = (assessDate || todayWib()).slice(0, 4) + "-12-31";
  } else if (modKey === "CORP") {
    item.legal_form = "PT";
    item.kind = "CORPORATE_TRADING_MANUFACTURING";
    item.balance_mode = "TOTAL";
    item.calendar_basis = "GREGORIAN";
    item.debt = "0";
    item.fraction = "1";
    item.owner = "OWN";
    item.continuous = "TRUE";
    item.cycle = (assessDate || todayWib()).slice(0, 4) + "-12-31";
  } else if (modKey === "AGR") {
    item.kind = "PADDY";
    item.harvested_on = assessDate;
    item.harvest_unit = "KG";
    item.quality = "TRUE";
    item.costs = "NONE";
    item.owner = "OWN";
    item.complete = "TRUE";
  } else if (modKey === "LIV") {
    item.livestock_standard = "BAZNAS_FIQH";
    item.owner = "OWN";
    item.continuous = "TRUE";
    item.complete = "TRUE";
  } else if (modKey === "FSH") {
    item.owner = "OWN";
    item.costs = "NONE";
  } else if (modKey === "MIN") {
    item.owner = "OWN";
    item.costs = "NONE";
    item.continuous = "TRUE";
  }
  return item;
}

function summaryDisplay(item: any) {
  const m = item.module;
  if (m === "FIT") {
    const rawDeps = String(item.dependents ?? "").trim();
    const norm = rawDeps ? parseHumanNumber(rawDeps, "dependents", "FIT") : "0";
    if (!/^(0|[1-9]\d*)$/.test(norm)) return "—";
    return 1 + Number(norm) + " jiwa";
  }
  if (m === "CORP" && item.kind === "CORPORATE_SERVICE_PROFIT") {
    const np = parseHumanNumber(item.net_profit || "", "net_profit", "CORP");
    return np && /^-?\d+(\.\d+)?$/.test(np) ? "Rp" + format(np) : "—";
  }
  if (item.balance_mode === "COMPONENTS") {
    const values = ["inventory","operating_cash","receivables","raw_materials","finished_goods","short_term_investments"]
      .map(k => parseHumanNumber(item[k],k,m)).filter(Boolean);
    return values.length && values.every(v => Number(v)>=0)
      ? "Tercatat Rp"+format(values.reduce((sum,v)=>sum+Number(v),0)) : "—";
  }
  const raw = item.amount || item.stock || item.shares;
  if (!raw) return "—";
  const clean = String(raw).trim();
  if (["INC", "MON", "TRD", "FSH", "MIN", "IND", "RIK", "CORP"].includes(m)) {
    if (["SHARE", "SUKUK", "MUTUAL_FUND"].includes(item.kind) && !item.amount && item.shares) {
      return format(clean) + " lembar";
    }
    const parsed = parseHumanNumber(clean, "amount", m);
    if (/^-?\d+(\.\d+)?$/.test(parsed)) return "Rp" + format(parsed);
    return clean;
  }
  if (m === "MET") {
    if (item.kind === "OTHER_PRECIOUS_METAL") {
      const parsed = parseHumanNumber(clean, "amount", m, item.kind);
      return /^-?\d+(\.\d+)?$/.test(parsed) ? "Rp" + format(parsed) : clean;
    }
    return clean + " g";
  }
  if (m === "AGR") return clean + (item.harvest_unit === "TON" ? " ton" : " kg");
  if (m === "LIV") return clean + " ekor";
  return format(clean);
}

function Assessment({ initial, done, config, prior, comprehensive = false, initialTask = "T3" }: any) {
  const [, setPriceTick] = useState(0);
  const fitAltEntry = Object.entries<any>(db.methods?.alternatives || {}).find(([, v]) => v.domain === "FIT");
  const defaultState = () => ({
    date: todayWib(),
    profile: db.profile,
    use_admin_price: true,
    items: initial ? [defaultItemFor(initial)] : [],
  });
  const [task, setTask] = useState(initialTask),
    [data, set] = useState<any>(() =>
      prior ? structuredClone(prior) : defaultState(),
    ),
    [alt, setAlt] = useState<any>(),
    [which, select] = useState(false),
    [msg, error] = useState(""),
    [busy, wait] = useState(false),
    [slowBusy, setSlowBusy] = useState(false),
    [raw, edit] = useState(""),
    [advanced, toggle] = useState(false),
    [policy, choosePolicy] = useState(false);
  const currentData = which && alt ? alt : data;
  useEffect(() => {
    if (!busy) {
      setSlowBusy(false);
      return;
    }
    const timer = setTimeout(() => setSlowBusy(true), 8000);
    return () => clearTimeout(timer);
  }, [busy]);
  useEffect(() => {
    if (!connected()) return;
    const qs = new URLSearchParams();
    if (currentData.date && /^\d{4}-\d{2}-\d{2}$/.test(currentData.date)) {
      qs.set("at", currentData.date);
    }
    if (currentData.region_code) qs.set("region_code", currentData.region_code);
    const suffix = qs.toString() ? `?${qs.toString()}` : "";
    let active = true;
    api("prices/current" + suffix)
      .then((p) => {
        if (active && p) {
          livePrices = {...p, requestDate: currentData.date, requestRegion: currentData.region_code || ""};
          setPriceTick((t) => t + 1);
        }
      })
      .catch(() => {});
    return () => { active = false; };
  }, [current(), currentData.date, currentData.region_code]);
  const change =
    which && alt
      ? setAlt
      : (v: any) => {
          set(v);
          setAlt(undefined);
        };
  const [pick, picking] = useState(false);
  const add = (key: string) => {
    change({
      ...currentData,
      items: [...currentData.items, defaultItemFor(key, currentData.date || todayWib())],
    });
    picking(false);
  };
  const openOrAdd = (modKey?: string) => (modKey ? add(modKey) : picking(true));
  const fits = data.items.length === 1 && data.items[0].module === "FIT";
  const presets = quickScenarios(data);
  function request() {
    if (advanced) return JSON.parse(raw);
    const guidedPayload = {
      ...data,
      items: (data.items || []).map((row: any) => {
        const hasLawful = moduleOf(row.module)?.fields?.some((f: any) => f.key === "lawful");
        return hasLawful && !row.lawful ? { ...row, lawful: "LAWFUL" } : row;
      }),
    };
    if (task === "T4" && fits && policy)
      return {
        guided: guidedPayload,
        scenario: {
          schema_version: "1.0",
          label: "Alternatif fitrah",
          comparison_kind: "POLICY_COMPARISON",
          scenario_id: "scenario-fit",
          changes: [],
          alternative_profile_id: fitAltEntry?.[0] || "profile_ID_FIT_MUI65_v1",
          alternative_parameter_dataset_id: null,
        },
      };
    return {
      guided: guidedPayload,
      ...(task === "T4" && alt ? { alternative: alt } : {}),
    };
  }
  async function submit() {
    error("");
    if (!advanced) {
      for (let i = 0; i < (currentData.items || []).length; i++) {
        const row = currentData.items[i];
        const m = moduleOf(row.module);
        const { primary, advanced: advFields } = splitEntryFields(
          m,
          row,
          task === "T4",
          currentData.items.filter((x: any) => x.module === "INC").length === 1,
        );
        for (const def of [...primary, ...advFields]) {
          if (!["decimal", "integer"].includes(def.type)) continue;
          const check = validateNumericField(def, row[def.key] || "", row);
          if (!check.valid) {
            const label = def.label.replace(/\s*\(.*$/, "");
            error(`Periksa kolom "${label}" pada ${row.label || m.title} (#${i + 1}): ${check.message}`);
            const cardEl = document.getElementById("item-" + (i + 1));
            const det = cardEl?.querySelector("details.form-details");
            if (det && advFields.some((f: any) => f.key === def.key)) det.setAttribute("open", "");
            const inputEl = cardEl?.querySelector(`[data-field="${def.key}"]`) as HTMLElement | null;
            cardEl?.scrollIntoView({ behavior: "smooth", block: "center" });
            setTimeout(() => inputEl?.focus(), 60);
            return;
          }
        }
      }
    }
    try {
      const payload = request();
      if (!connected()) {
        config();
        return;
      }
      wait(true);
      const route = location.hash;
      const response = await api("tasks/" + task, payload);
      if (location.hash === route) done(response);
    } catch (e: any) {
      error(e.message);
    } finally {
      wait(false);
    }
  }
  return (
    <main className="wrap page">
      {heading(
        comprehensive ? "Penilaian menyeluruh" : "Penilaian zakat",
        comprehensive ? "Susun portofolio harta Anda." : "Ceritakan kondisi Anda.",
        comprehensive
          ? "Tambahkan beberapa sumber penghasilan, simpanan, emas, atau saham untuk menilai interaksi antarharta sekaligus."
          : "Isi data yang Anda ketahui; bagian yang belum lengkap tetap dipisahkan.",
      )}
      {!connected() && <Offline config={config} />}
      <details className="form-details academic academic-whisper">
      <summary>Mode akademik</summary>
      {db.profiles && <label className="academic-profile">
        Profil acuan zakat
        <span className="select">
          <select value={currentData.profile || db.profile} onChange={e => change({...currentData, profile: e.target.value})}>
            {db.profiles.map(p => <option key={p.id} value={p.id}>{p.label}</option>)}
          </select>
          <ChevronDown/>
        </span>
      </label>}
      {task !== "T4" && currentData.items.map((row, i) => {
        if (row.module !== "LIV") return null;
        const def = moduleOf("LIV").fields.find(f => f.key === "livestock_standard");
        if (!def) return null;
        return <Field key={i} def={{...def, label: `Standar jadwal ternak · Catatan #${i+1}`}} d={row}
          change={(key, value) => change({...currentData,
            items: currentData.items.map((item, j) => j === i ? {...item, [key]: value} : item),
          })}/>;
      })}
      <div className="tabs">
        {Object.entries(tasks).map(([k, v]) => (
          <button
            key={k}
            aria-pressed={k === task}
            onClick={() => {
              setTask(k);
              select(false);
              error("");
            }}
          >
            {v}
          </button>
        ))}
      </div></details>
      {!advanced && !data.items.length ? (
        <>
          {db.master_case_template && (
            <aside className="stripe">
              <FolderOpen />
              <div>
                <h3>Ingin melihat analisis portofolio multi-aset lengkap?</h3>
                <p>
                  Muat Studi Kasus Utama berisi gaji, bonus, tabungan, titipan,
                  emas simpanan &amp; jualan, saham, serta transfer internal.
                </p>
              </div>
              <button
                className="btn"
                onClick={() =>
                  change(structuredClone(db.master_case_template))
                }
              >
                Muat Studi Kasus Utama
              </button>
            </aside>
          )}
          <Picker choose={add} />
        </>
      ) : (
        <div className="layout">
          <div>
            {task === "T4" && !advanced && (
              <section className="sheet">
                <h3>Skenario pembanding (Bagaimana Jika)</h3>
                <p>
                  Bandingkan kondisi awal dengan perubahan fakta, penambahan
                  aset, atau perubahan tujuan tanpa mengubah data awal.
                </p>
                <div className="actions">
                  <button
                    className={"btn " + (which || policy ? "line" : "")}
                    onClick={() => {
                      select(false);
                      choosePolicy(false);
                    }}
                  >
                    Kondisi awal
                  </button>
                  <button
                    className={"btn " + (which ? "" : "line")}
                    onClick={() => {
                      if (!alt) setAlt(structuredClone(data));
                      select(true);
                      choosePolicy(false);
                    }}
                  >
                    {alt ? "Alternatif" : "Salin dan ubah"}
                  </button>
                  {fits && (
                    <button
                      className={"btn " + (policy ? "" : "line")}
                      onClick={() => {
                        choosePolicy(true);
                        select(false);
                      }}
                    >
                      Profil alternatif fitrah
                    </button>
                  )}
                </div>
                {presets.length > 0 && (
                  <div className="examples counterfactual-pills">
                    {presets.map((p) => (
                      <button
                        key={p.id}
                        className="btn line"
                        onClick={() => {
                          setAlt(p.apply(structuredClone(data)));
                          select(true);
                          choosePolicy(false);
                        }}
                      >
                        {p.label}
                      </button>
                    ))}
                  </div>
                )}
                {policy && fits && (
                  <p>
                    {
                      fitAltEntry?.[1]?.evidence?.[0]?.[1] ||
                      "Fatwa MUI No. 65 Tahun 2022 (takaran alternatif 2,7 kg beras)"
                    }
                  </p>
                )}
              </section>
            )}
            {advanced ? (
              <section className="sheet">
                <h3>Input terstruktur</h3>
                <p>
                  Masukkan payload tugas dalam format JSON. Gunakan properti{" "}
                  <code>input</code> untuk kontrak lengkap atau{" "}
                  <code>guided</code> untuk formulir.
                </p>
                <label>
                  Payload JSON input terstruktur
                  <textarea
                    aria-label="Payload JSON input terstruktur"
                    rows={18}
                    value={raw}
                    onChange={(e) => edit(e.target.value)}
                  />
                </label>
                <label>
                  Unggah berkas JSON
                  <input
                    aria-label="Unggah berkas JSON"
                    type="file"
                    accept=".json"
                    onChange={async (e) => {
                      const file = e.target.files?.[0];
                      if (file) edit(await file.text());
                    }}
                  />
                </label>
              </section>
            ) : (
              <InputForm
                task={task}
                d={currentData}
                set={change}
                add={openOrAdd}
                remove={(i) =>
                  change({
                    ...currentData,
                    items: currentData.items
                      .filter((x, j) => i !== j)
                      .map((x) =>
                        Number(x.target) === i + 1
                          ? { ...x, target: "", link: "NONE" }
                          : Number(x.target) > i + 1
                            ? { ...x, target: String(Number(x.target) - 1) }
                            : x,
                      ),
                  })
                }
              />
            )}
          </div>
          <aside className="summary">
            <div className="eyebrow">Ringkasan</div>
            <h3>{task === "T3" ? "Catatan Anda" : tasks[task]}</h3>
            {!advanced && currentData.synthetic && (
              <p className="flag">Simulasi sintetis</p>
            )}
            {!advanced && currentData.items.length > 0 && (
              <div className="summary-items">
                {currentData.items.map((item, i) => {
                  const notes: string[] = [];
                  if (item.module === "FIT") {
                    if (!item.location) notes.push("Lokasi belum dipilih");
                    if (!item.surplus_declared) notes.push("Kecukupan belum dipilih");
                    if (item.birth === "BEFORE_RAMADAN" && item.death === "NONE") {
                      notes.push("Asumsi: Sebelum Ramadan · Masih hidup");
                    }
                  } else if (item.module === "MON") {
                    if (!item.kind) notes.push("Instrumen belum dipilih");
                    else if (!item.amount) notes.push("Nominal belum diisi");
                    if (item.custody_amount && item.amount) {
                      const b = Number(parseHumanNumber(item.amount, "amount", "MON", item.kind || ""));
                      const c = Number(parseHumanNumber(item.custody_amount, "custody_amount", "MON", item.kind || ""));
                      if (Number.isFinite(b) && Number.isFinite(c) && c > b) notes.push("Konflik: titipan > saldo");
                    }
                    if (!item.price && currentData.use_admin_price !== false && !["CUSTODY", "BORROWED"].includes(item.owner)) {
                      notes.push("Harga otomatis");
                    }
                  } else if (item.module === "MET") {
                    if (!item.amount) notes.push("Berat/nilai belum diisi");
                    if (!item.purpose) notes.push("Tujuan belum dipilih");
                    if (!item.price && currentData.use_admin_price !== false) notes.push("Harga otomatis");
                  } else if (item.module === "AGR") {
                    if (!item.amount) notes.push("Hasil panen belum diisi");
                    if (!item.irrigation) notes.push("Pengairan belum dipilih");
                  } else if (item.module === "INC") {
                    if (!item.amount) notes.push("Nominal belum diisi");
                  } else if (item.module === "LIV") {
                    if (!item.kind) notes.push("Hewan belum dipilih");
                    if (!item.amount) notes.push("Jumlah belum diisi");
                  }
                  return (
                  <div className="row" key={i}>
                    <span>
                      <a href={"#"+location.hash.slice(1)} onClick={e=>{e.preventDefault(); document.getElementById("item-"+(i+1))?.scrollIntoView({ behavior: "smooth", block: "center" });}}>{item.label || moduleOf(item.module).title}{"\u00A0·\u00A0"}{i+1}</a>
                      {item.label && <small>{moduleOf(item.module).title}</small>}
                      {notes.length > 0 && <small>{notes.join(" · ")}</small>}
                    </span>
                    <strong>{summaryDisplay(item)}</strong>
                  </div>
                  );
                })}
              </div>
            )}
            <div className="summary-footer">
              <p>
                {(db.profiles || []).find((p: any) => p.id === (currentData.profile || "profile_ID_MAIN_v1"))?.label || `Profil Indonesia · ${db.version}`}
                <br />
                Waktu Indonesia Barat
              </p>
              {msg && (
                <p className="error" role="alert">
                  {msg}
                </p>
              )}
              <button disabled={busy} className="btn full" onClick={submit} aria-live="polite">
                {busy ? (
                  <>
                    <LoaderCircle className="spin" />
                    {task === "T4"
                      ? "Sedang membandingkan skenario…"
                      : `Sedang menilai ${currentData.items.length} entri harta…`}
                  </>
                ) : connected() ? (
                  <>
                    <Calculator />
                    Jalankan penilaian
                  </>
                ) : (
                  <>
                    <Link2 />
                    Hubungkan FastAPI
                  </>
                )}
              </button>
              {busy && slowBusy && (
                <small role="status" aria-live="polite">
                  Proses masih berjalan, mohon tunggu tanpa menutup halaman.
                </small>
              )}
              <div className="summary-sec-links">
                <button
                  className="plain"
                  onClick={() => {
                    try {
                      save("mizan-" + task, request());
                    } catch {
                      error("Periksa format JSON.");
                    }
                  }}
                >
                  <Download size={15} />
                  Unduh input
                </button>
                {!which && !advanced && db.master_case_template && (
                  <button
                    className="plain"
                    onClick={() => change(structuredClone(db.master_case_template))}
                  >
                    <FolderOpen size={15} />
                    Muat Studi Kasus Utama
                  </button>
                )}
                {!which && !advanced && currentData.items.length === 1 && examples[currentData.items[0].module] && (
                  <button
                    className="plain"
                    onClick={() =>
                      change(structuredClone(examples[currentData.items[0].module]))
                    }
                  >
                    <FileText size={15} />
                    Isi contoh sintetis
                  </button>
                )}
              </div>
            </div>
          </aside>
        </div>
      )}
      <button
        className="plain subdued"
        onClick={() => {
          if (!advanced) edit(JSON.stringify(request(), null, 2));
          toggle(!advanced);
        }}
      >
        <Settings2 />
        {advanced ? "Kembali ke formulir" : "Gunakan JSON terstruktur"}
      </button>
      {pick && (
        <Overlay close={() => picking(false)}>
          <Picker choose={add} />
        </Overlay>
      )}
    </main>
  );
}
function Offline({ config }) {
  return (
    <aside className="notice">
      <Info />
      <span>
        Formulir dan contoh hasil tersedia di sini. Penilaian baru memerlukan
        FastAPI dan Pellet di server Anda.
      </span>
      <button onClick={config} className="plain">
        Hubungkan
      </button>
    </aside>
  );
}
function Json({ obj }) {
  return <pre>{JSON.stringify(obj, null, 2)}</pre>;
}
function dateText(iso?:string) {
  if (!iso) return "tanggal belum diketahui";
  return new Date(iso.slice(0,10)+"T12:00:00+07:00").toLocaleDateString("id-ID", {day:"numeric",month:"long",year:"numeric",timeZone:"Asia/Jakarta"});
}
function Reference({ p }: any) {
  const s = db.sources[p.source_id];
  const url = p.url || s?.url;
  return (
    <article className="source">
      <small>
        {p.source_id} ·{" "}
        {p.verification_status || s?.publisher || "Rujukan terdaftar"}
      </small>
      <h3>{p.title || s?.title || p.source_id}</h3>
      <p>{p.locator}</p>
      {(p.summary || db.passages[p.passage_id]?.summary || (p.paraphrase && !/^[A-Z][a-z]+.*\.$/.test(p.paraphrase))) && (
        <p>{p.summary || db.passages[p.passage_id]?.summary || p.paraphrase}</p>
      )}
      {p.boundary && <small>{p.boundary}</small>}
      {/^https?:\/\//.test(url) && (
        <a href={url} target="_blank" rel="noreferrer">
          Buka sumber <ExternalLink size={15} />
        </a>
      )}
    </article>
  );
}
function entryLabel(id: string, submittedForm: any, position: number) {
  const match = /^item-([1-9]\d*)$/.exec(id);
  const number = match ? Number(match[1]) : 0;
  const row = submittedForm?.items?.[number - 1];
  const module = row && moduleOf(row.module);
  if (!module) return "Catatan " + position;
  const field = module.fields.find((f: any) => f.key === "kind");
  const kind = field?.options.find(([value]: any) => value === row.kind)?.[1];
  const name = row.label || kind || module.title;
  const tag = summaryDisplay(row);
  const valNote = tag && tag !== "—" ? tag : "nominal belum diisi";
  return `${name} (#${number} · ${valNote})`;
}

function ratioBar(basis: any, threshold: any) {
  if (!basis || !threshold || basis.unit !== threshold.unit) return null;
  const b = Number(basis.value);
  const t = Number(threshold.value);
  if (!Number.isFinite(b) || !Number.isFinite(t) || t <= 0) return null;
  const pct = Math.min(100, Math.max(0, Math.round((b / t) * 100)));
  return { pct, met: b >= t };
}

function Evidence({ a, r }: any) {
  const ev=a.evidence;
  if(!ev) return null;
  const topics = new Map<string, Set<string>>();
  function add(title:string, ids:string[] = []) {
    for(const id of ids) {
      if(!topics.has(id)) topics.set(id,new Set());
      topics.get(id)!.add(title);
    }
  }
  const refs=ev.source_passage_ids;
  add("Pemilihan metode",refs.method);
  add("Cakupan pembayaran emiten",refs.coverage);
  add("Konversi hasil panen",refs.conversion);
  if(a.group_member_ids.length>1 || ev.operands.custody_excluded_from_reported_balance) add("Pengelompokan",refs.aggregation);
  for(const c of a.criteria) if(c.evidence?.applicable) add(c.evidence.name,c.evidence.source_passage_ids);
  if(a.calculations.some(c=>c.rate)) add(a.category_id==="fitrah"?"Takaran per jiwa":"Kadar yang digunakan",refs.rate);
  if(a.category_id==="livestock" && a.calculations.some(c=>c.raw_result.species)) add("Tabel ternak",refs.method);
  const roles = {LEGAL_BASIS:"Peraturan",RELIGIOUS_BASIS:"Fatwa / ijtima",OPERATIONAL_GUIDANCE:"Panduan lembaga"};
  return <details className="tech-details" id={"evidence-" + a.assessment_id}>
    <summary>Dasar keputusan dan rujukan</summary>
    {r.passages.filter(p=>topics.has(p.passage_id)).map(p=><article className="source" key={p.passage_id}>
      <strong>{Array.from(topics.get(p.passage_id)!).join(" · ")}</strong>
      <p>{roles[p.evidence_role] || "Rujukan"} · {p.title} · {p.locator}</p>
      <small>{p.version_label} · {p.verification_status?.startsWith("VERIFIED") ? "Tercatat dalam audit sumber" : "Status verifikasi perlu ditinjau"}</small>
      {/^https?:\/\//.test(p.url) && <a href={p.url} target="_blank" rel="noreferrer">Buka sumber <ExternalLink size={15}/></a>}
    </article>)}
    {ev.parameters.filter(p=>p.source==="CASE").map(p=><p key={p.id}>Parameter kasus · {r.parameters.find(x=>x.parameter_id===p.id)?.name} · {format(p.value)}</p>)}
    {ev.operational_policies.length>0 && <small>Kebijakan operasional sistem · {ev.operational_policies.map(p=>p.id+" v"+p.version).join(", ")}</small>}
  </details>;
}
function ClassificationAdvice({c,r}:any) {
  const a=r.assessments.find(a=>c.classified_entity_ids.some(id=>a.group_member_ids.includes(id)));
  const action=!a && c.follow_up_needed?.join(" ");
  return <div className="classification-advice">
    <p>{c.explanation}</p>
    <p><strong>Dampaknya</strong> · {c.consequences}</p>
    {c.evidence?.source_passage_ids?.length>0 && <details className="tech-details">
      <summary>Rujukan klasifikasi</summary>
      {r.passages.filter(p=>c.evidence.source_passage_ids.includes(p.passage_id)).map(p=>
        <p key={p.passage_id}>{p.title} · {p.locator} {/^https?:\/\//.test(p.url) &&
        <a href={p.url} target="_blank" rel="noreferrer">Buka sumber</a>}</p>)}
    </details>}
    {action && <p><strong>Langkah Anda</strong> · {action}</p>}
  </div>;
}
function CorporateReconciliation({ operands, calculations }: any) {
  const rec = operands.corporate_reconciliation;
  const money = value => "Rp" + format(value);
  const rate = calculations.find(c => c.kind === "ASSESSED_AMOUNT")?.rate;
  const due = calculations.find(c => c.kind === "ASSESSED_AMOUNT")?.display_result;
  const rows = [
    [rec.method_kind === "NET_PROFIT" ? "Laba bersih sebelum pajak" : "Aktiva lancar sebelum pemisahan",
      rec.gross_profit ?? rec.gross_current_assets],
    ["Dana non-halal yang dipisahkan", rec.non_halal_deduction, true],
    ["Aktiva lancar setelah pemisahan", rec.zakatable_current_assets],
    ["Utang dagang dan beban terutang", rec.liabilities_trade, true],
    ["Pajak terutang", rec.liabilities_tax_payable, true],
    ["Cicilan jatuh tempo tahun ini", rec.liabilities_long_term_current, true],
    ["Uang muka pelanggan", rec.liabilities_customer_advance, true],
    ["Neto sebelum porsi kepemilikan", rec.net_before_share],
    ["Dasar penilaian setelah porsi kepemilikan", rec.basis_after_share],
  ];
  const excludedLabels = {
    NON_HALAL_INTEREST: "Dana non-halal", FIXED_OPERATIONAL: "Aset tetap operasional",
    UNCERTAIN_RECEIVABLE: "Piutang diragukan", DOUBTFUL_RECEIVABLE: "Piutang diragukan",
    DAMAGED_INVENTORY: "Barang rusak atau pos pengecualian lain",
    RESTRICTED_GUARANTEE: "Jaminan pihak ketiga", PREPAID_EXPENSE: "Beban dibayar di muka",
    INVESTMENT_PROPERTY: "Properti investasi",
  };
  return <div className="corporate-reconciliation">
    <table>
      <caption>Rekonsiliasi {rec.method_kind === "NET_PROFIT" ? "laba" : "neraca"}</caption>
      <tbody>{rows.filter(([,v, subtract]) => v != null && (!subtract || Number(v) > 0))
        .map(([name,v, subtract]) => <tr key={name}><th scope="row">{name}</th><td>{subtract ? "− " : ""}{money(v)}</td></tr>)}</tbody>
    </table>
    <p className="equation">{money(rec.net_before_share)} × {format(rec.muslim_fraction)} = {money(rec.basis_after_share)}</p>
    <p>Tahun buku {rec.calendar_basis === "GREGORIAN" ? "Masehi" : rec.calendar_basis === "HIJRI" ? "Hijriah" : "belum dipilih"} · kadar {rec.rate_percent}.</p>
    {rate && due && <p className="equation">{money(rec.basis_after_share)} × {rec.rate_percent} = {measure(due)}</p>}
    {operands.corporate_loss && <p><strong>Dasar penilaian nihil atau negatif.</strong> Lihat keputusan dan syarat pada kartu ini.</p>}
    {operands.excluded_components?.length > 0 && <details className="tech-details">
      <summary>Pos yang dikeluarkan dari dasar zakat</summary>
      <ul>{operands.excluded_components.map(x => <li key={x.component_id}>{excludedLabels[x.kind] || "Pos yang dikecualikan"} · {money(x.amount)}</li>)}</ul>
    </details>}
    {Number(rec.non_halal_deduction) > 0 && <p>Dana non-halal sebesar {money(rec.non_halal_deduction)} dipisahkan untuk pos sosial umum.</p>}
    {operands.corporate_tax_deductible && <p>Catatan pengurang PKP menurut UU 23/2011 Pasal 22. Simpan bukti pembayaran dari BAZNAS atau LAZ resmi.</p>}
  </div>;
}

const SPECIES_NAMES: Record<string, string> = {
  GOAT: "Kambing",
  SHEEP: "Domba",
  CATTLE: "Sapi",
  BUFFALO: "Kerbau",
  CAMEL: "Unta",
  HORSE: "Kuda",
};

function Basis({a,r}:any) {
  const s = r.audit.scopes.find(x=>x.assessment===a.assessment_id);
  if (!s) return null;
  const o = s.operands;
  const raw = r.audit.raw;
  const members = new Set(a.group_member_ids);
  const receipts = (raw.income_events || []).filter(e=>members.has(e.event_id));
  const balances = (raw.assets || []).filter(x=>members.has(x.asset_id) && x.quantity?.unit==="IDR");
  const metals = (raw.assets || []).filter(x=>members.has(x.asset_id) && ["G_GOLD","G_SILVER"].includes(x.quantity?.unit));
  const harvests = (raw.harvests || []).filter(x=>members.has(x.harvest_id));
  const herds = (raw.herds || []).filter(x=>members.has(x.herd_id));
  const statements = (raw.businesses||[]).filter(b=>members.has(b.business_id)).map(b=>
    raw.statements?.find(t=>t.statement_id===b.statement_id)).filter(Boolean);
  const components = {INVENTORY:"Persediaan", CASH:"Kas usaha", RECEIVABLE:"Piutang", FIXED_OPERATIONAL:"Alat dan mesin · dikeluarkan"};
  const conversion=o.threshold_conversion;
  return <div className="ledger breakdown">
    <h3>{a.category_policy_id ? "Rincian perhitungan":"Lingkup penilaian"}</h3>
    {a.evidence?.basis_method && <p>{a.evidence.basis_method}</p>}
    {o.corporate_reconciliation && <CorporateReconciliation operands={o} calculations={a.calculations}/>}
    {!o.corporate_reconciliation && o.current_assets != null && <strong className="equation">Rp{format(o.current_assets)} − Rp{format(o.eligible_liabilities)} = Rp{format(o.raw_corporate_basis ?? s.basis)}</strong>}
    {o.profit_definition && <p>Dasar laba · {o.profit_definition}</p>}
    {a.evidence?.assumptions.length>0 && <details className="tech-details">
      <summary>Asumsi penilaian</summary>
      {a.evidence.assumptions.map((text:string)=><p key={text}>{text}</p>)}
    </details>}
    {receipts.map(e=><div className="row" key={e.event_id}><span>{e.source_description} · {e.received_at?.slice(0,10) || "Tanggal belum diketahui"}
      {o.expected_event_ids?.includes(e.event_id) ? " · belum diterima" :
        ["INTERNAL_TRANSFER","LOAN_PROCEED"].includes(e.kind) ? " · dikecualikan" : ""}</span>
      <strong>{e.amount_gross?.value == null ? "Belum diisi" : measure(e.amount_gross)}</strong></div>)}
    {metals.map((x,i)=>{
      const pur = x.metal?.purity_fraction;
      const val = x.quantity?.value;
      return <div className="row" key={x.asset_id}>
        <span>{x.asset_label || "Logam mulia " + (i+1)} · {val == null ? "Berat belum diisi" : format(val) + " g"}
          {pur == null ? " · kemurnian belum diisi" : " × kemurnian " + format(pur)}</span>
        <strong>{val != null && pur != null ? format(String(Number((Number(val)*Number(pur)).toFixed(4))))+" g murni" : "Berat murni belum diketahui"}</strong>
      </div>;
    })}
    {harvests.map(h=>{
      const cropLabel = ({ PADDY: "gabah", RICE: "beras", COFFEE: "kopi", OTHER: "komoditas lain" } as Record<string, string>)[h.commodity] || h.commodity.toLowerCase();
      const qtyLabel = h.commodity === "PADDY"
        ? measure(h.quantity)
        : h.quantity?.value != null
          ? `${format(h.quantity.value)} kg${h.commodity === "RICE" ? " beras" : h.commodity === "COFFEE" ? " kopi" : ""}`
          : "—";
      const conv = (o.p41_conversions || []).find((x: any) => x.source_commodity === h.commodity && x.conversion_record_id === h.conversion_record_id);
      const convLabel = conv
        ? conv.conversion_record_id === "conv-bps-skgb-rice-6402"
          ? "BPS SKGB 2018 — rendemen fisik GKG 64,02%"
          : conv.conversion_record_id === "conv-pma52-rice-524"
            ? "PMA 52/2014 Pasal 26(1) — 524 kg beras = 653 kg gabah"
            : conv.conversion_record_id
        : "";
      const dueRaw = a.calculations?.find((c: any) => ["ASSESSED_AMOUNT", "IN_KIND_DUE"].includes(c.kind))?.raw_result;
      const riceEqDue = conv && h.commodity === "RICE" && dueRaw?.unit === "KG_PADDY" && Number(conv.factor) > 0 && Number(dueRaw.value) > 0
        ? ` · setara zakat ≈ ${format(String(Number((Number(dueRaw.value) / Number(conv.factor)).toFixed(2))))} kg beras`
        : "";
      return <div className="row" key={h.harvest_id}>
        <span>
          Panen {cropLabel} · {h.irrigation === "NATURAL_ONLY" ? "tadah hujan (10%)" : h.irrigation === "PAID_ONLY" ? "irigasi berbiaya (5%)" : "perlu telaah irigasi"}
          {conv && h.quantity?.value != null && (
            <small>Konversi P41 ({convLabel}): {format(h.quantity.value)} kg → {format(String(Number((Number(h.quantity.value) * Number(conv.factor)).toFixed(2))))} kg gabah ekuivalen{riceEqDue}</small>
          )}
        </span>
        <strong>{qtyLabel}</strong>
      </div>;
    })}
    {herds.map(h=>(
      <div className="row" key={h.herd_id}>
        <span>{SPECIES_NAMES[h.species] || h.species} · {h.husbandry === "PUBLIC_GRAZING" ? (a.category_policy_id === "policy_LIV_BAZNAS_FIQH_livestock_v1" ? "gembala bebas (Panduan BAZNAS & Hadis 30/40)" : "gembala bebas (tabel PMA 69/2015)") : h.husbandry}</span>
        <strong>{h.count != null ? format(String(h.count)) + " ekor" : "Belum diisi"}</strong>
      </div>
    ))}
    {balances.length>1 && o.reported_balance && <div className="row"><span>Total saldo yang dilaporkan</span><strong>Rp{format(o.reported_balance)}</strong></div>}
    {balances.map((x,i)=><div className="row" key={x.asset_id}><span>{x.asset_label || (balances.length===1 ? "Saldo yang dilaporkan" : "Saldo "+(i+1))}
      {x.custody_amount && <small>Termasuk titipan {measure(x.custody_amount)}</small>}</span>
      <strong>{x.quantity.value==null ? "Belum diisi" : measure(x.quantity)}</strong></div>)}
    {!o.corporate_reconciliation && statements.map(t=><div key={t.statement_id}>
      {t.components.map(c=><div key={c.component_id} className="row"><span>{components[c.kind] || "Komponen usaha"}</span><strong>{measure(c.amount)}</strong></div>)}
      {t.current_liabilities.items.map(d=><div key={d.debt_id} className="row"><span>Utang dilaporkan · {d.due_at?.slice(0,10) || "jatuh tempo belum diketahui"}</span><strong>{measure(d.amount)}</strong></div>)}
    </div>)}
    {!o.corporate_reconciliation && o.raw_corporate_basis != null && o.muslim_ownership_fraction != null && (
      <p>
        Kepemilikan Muslim proporsional pada badan usaha ({Math.round(Number(o.muslim_ownership_fraction) * 10000) / 100}%).
        <strong className="equation">Rp{format(o.raw_corporate_basis)} × {format(o.muslim_ownership_fraction)} = Rp{format(s.basis)}</strong>
      </p>
    )}
    {o.fitrah_tariff && (
      <p>
        Tarif zakat fitrah: <strong>{o.fitrah_tariff.label}</strong> (Rp{format(o.fitrah_tariff.cash_per_person_idr)}/jiwa)
        {o.fitrah_tariff.used_national_fallback ? ` — wilayah ${o.fitrah_tariff.requested_region_label} merujuk fallback resmi Nasional SK BAZNAS 14/2026.` : "."}
      </p>
    )}
    {o.custody_excluded_from_reported_balance && o.reported_balance && <p>
      Dana titipan milik orang lain dikeluarkan dari saldo Anda.
      <strong className="equation">Rp{format(o.reported_balance)} − Rp{format(o.custody_excluded_from_reported_balance)} = Rp{format(s.basis)}</strong>
    </p>}
    {!o.corporate_reconciliation && s.basis != null && <div className="row"><span>{o.custody_excluded_from_reported_balance ?
      "Saldo pribadi setelah titipan" : o.ownership_relationship_code==="CUSTODY" ? "Dana yang dikecualikan" :
      receipts.length ? "Penghasilan bruto yang diterima" : "Dasar penilaian"}</span>
      <strong>{a.category_id==="fitrah" ? format(s.basis)+" jiwa" : measure({value:s.basis,unit:s.unit})}</strong></div>}
    {s.threshold!=null ? <div className="basis-step">
      <strong>Batas minimum (nisab)</strong>
      {conversion && ["G_GOLD","KG_PADDY"].includes(conversion.unit) && s.unit==="IDR" && (
        <small>
          Nisab {(names[a.category_id] || a.category_id).toLowerCase()} ini <strong>Rp{format(s.threshold)}</strong>, berdasarkan harga {conversion.unit==="G_GOLD"?"emas":"gabah"} Rp{format(conversion.price)}/{conversion.unit==="G_GOLD"?"g":"kg"}{" "}
          {o.price_source==="SELF_REPORT"
            ? `yang Anda isi (tanggal penilaian ${dateText(raw.context.assessment_at)}; belum diverifikasi terhadap pasar).`
            : o.price_source==="ADMIN_OFFICIAL"
              ? `dari harga resmi aktif (${o.admin_price_region || "Nasional"}: ${o.admin_price_source_name}, berlaku s.d. ${o.admin_price_valid_until}).`
              : `(acuan kasus per ${dateText(raw.context.assessment_at)}).`}
        </small>
      )}
      {!conversion && o.price_source==="SELF_REPORT" && <small>Harga acuan dari pernyataan mandiri pada {dateText(raw.context.assessment_at)}. Harga ini belum diverifikasi terhadap pasar.</small>}
      {!conversion && o.price_source==="ADMIN_OFFICIAL" && <small>Harga resmi Admin ({o.admin_price_region || "Nasional"}): {o.admin_price_source_name} (berlaku s.d. {o.admin_price_valid_until}).</small>}
      {conversion && ["G_GOLD","KG_PADDY"].includes(conversion.unit) && s.unit==="IDR" ?
        <strong className="equation">{measure({value:conversion.quantity, unit:conversion.unit})} × Rp{format(conversion.price)}/{conversion.unit==="G_GOLD"?"gram":"kg"} = Rp{format(s.threshold)}</strong>
        : <strong className="equation">{measure({value:s.threshold,unit:s.unit})}</strong>}
    </div> : null}
    {o.settlement_basis==="ON_RECEIPT_WITHOUT_WAITING_MONTH_END" && <p>Penerimaan sudah mencapai nisab bulanan. Perhitungan dilakukan saat diterima.</p>}
  </div>;
}
function issueScope(issue: any, r: any) {
  if (issue.assessment_id) return issue.assessment_id;
  const linked = (r.assessments || []).filter(a => a.issue_ids?.includes(issue.issue_id));
  return linked.length === 1 ? linked[0].assessment_id : null;
}

function NextSteps({ a, form, r, reuse, issues, questions }: any) {
  const operands = r.audit?.scopes?.find(s => s.assessment === a.assessment_id)?.operands || {};
  const paths: Record<string,string> = {
    amount_gross: "amount", received_at: "received", income_events: "complete",
    completeness_declarations: "complete", holding_intent: "intent", issuer_sector: "sector",
    issuer_coverage: "issuer", recovered_on: "recovery_date", net_profit_before_tax: "net_profit",
    normal_operating_cycle_end: "cycle", current_liabilities: "due", collectability: "receivables",
    calendar_basis: "calendar_basis",
    valuation_at: "date", components: "balance_mode", "*": "amount", herds: "kind",
    purity_fraction: "purity", requested_unit: "unit", personal_debts: "personal_debt",
    sharia_evidence_ids: "proof_locator", conversion_record_id: "kind",
    history: a.group_member_ids.length > 1 && a.category_id === "money" ? "minimum" :
      operands.haul?.length && a.category_id === "money" ? "balance_reset" : "held",
  };
  const codes: Record<string,string> = {
    MARKET_OBSERVATION_REQUIRED: a.category_id === "industrialService" ? "paddy" : "price",
    MARKET_EVIDENCE_REQUIRED: a.category_id === "industrialService" ? "paddy" : "price",
    STATEMENT_CALENDAR_BASIS_REQUIRED: "calendar_basis",
    INCOME_AMOUNT_REQUIRED: "amount", INCOME_PERIOD_REQUIRED: "month",
    INCOME_LEDGER_SCOPE: "month", GROUP_INCOMPLETE: "complete",
    MINING_RIGHTS_REVIEW: "rights", RIKAZ_RIGHT_OR_HERITAGE_REVIEW: "rights",
    IRRIGATION_REVIEW: "irrigation", LIABILITIES_REVIEW: "due",
    FITRAH_TARIFF_UNVERIFIED: "local_tariff_region_code",
  };
  const actionable = issues.filter(i => i.severity !== "INFO" && i.code !== "CRITERIA_INCOMPLETE");
  const missingCriterion = a.criteria.find(c => (c.evidence?.status || c.status) === "UNKNOWN" && c.evidence?.applicable);
  const missingField = missingCriterion && ({ haul: paths.history, nisab: "amount", ownership: "owner", lawfulness: "lawful",
    "fitrah-time": "location", "fitrah-surplus": "surplus_declared" })[missingCriterion.criterion_id];
  const renderEdit = (field: string, preferId?: string) => {
    if (!form) return null;
    const memberIds = [preferId, ...a.group_member_ids].filter(Boolean);
    for (const member of memberIds) {
      const id = /^item-\d+/.exec(member)?.[0];
      const row = form.items[Number(id?.split("-")[1]) - 1];
      if (!row) continue;
      if (field === "date") return <button className="btn line" onClick={() => reuse(form,"T3","assessment-date","date")}>Perbaiki tanggal penilaian</button>;
      const {primary, advanced} = splitEntryFields(moduleOf(row.module), row);
      let def = [...primary, ...advanced].find(f => f.key === field);
      if (!def && field === "amount" && row.balance_mode === "COMPONENTS") {
        def = primary.find(f => f.key === "inventory" || f.key === "operating_cash");
      }
      const label = def?.label.replace(/\s*\(.*$/, "");
      if (def) return <button className="btn line" onClick={() => reuse(form,"T3",id,def.key)}>Perbaiki {label}</button>;
    }
    const id = /^item-\d+/.exec(a.group_member_ids[0] || "")?.[0];
    return id && <button className="btn line" onClick={() => reuse(form,"T3",id)}>Perbaiki isian kelompok</button>;
  };
  const incomplete = form && !actionable.length && !questions.length && issues.some(i => i.code === "CRITERIA_INCOMPLETE");
  if (!actionable.length && !questions.length && !incomplete) return null;
  const seenTargets = new Set<string>();
  const resolveTarget = (field: string, preferId?: string) => {
    const memberIds = [preferId, ...a.group_member_ids].filter(Boolean);
    for (const member of memberIds) {
      const id = /^item-\d+/.exec(member)?.[0];
      const row = form?.items[Number(id?.split("-")[1]) - 1];
      if (id && row) return `${id}:${field || ""}`;
    }
    return `:${field || ""}`;
  };
  const renderFitrahOverlap = () => {
    if (!form) return null;
    const rawIds: string[] = operands.overlapping_fitrah_ids || a.group_member_ids || [];
    const itemIds = [...new Set(rawIds.map((m: string) => /^item-\d+/.exec(m)?.[0]).filter(Boolean))] as string[];
    if (!itemIds.length) return null;
    return <div className="actions">
      {itemIds.map((id) => {
        const idx = Number(id.split("-")[1]);
        return <button key={id} type="button" className="btn line" onClick={() => reuse(form, "T3", id)}>
          Tinjau entri fitrah #{idx}
        </button>;
      })}
    </div>;
  };
  return <section className="decision-next">
    <h3>Yang perlu diperiksa</h3>
    {incomplete && renderEdit(missingField || "")}
    {actionable.map((i: any) => {
      if (i.code === "FITRAH_SCOPE_OVERLAP") {
        seenTargets.add(resolveTarget("unit"));
        return <div key={i.issue_id} className="decision-note">
          <p>{i.message}</p>
          {renderFitrahOverlap()}
        </div>;
      }
      const field = codes[i.code] || "";
      const preferId = i.code === "INCOME_AMOUNT_REQUIRED" ? operands.missing_amount_event_ids?.[0] : undefined;
      if (field) seenTargets.add(resolveTarget(field, preferId));
      const msg = i.code === "INCOME_AMOUNT_REQUIRED"
        ? "Nominal penghasilan belum diisi. Isi nominalnya atau hapus entri ini."
        : i.message;
      return <div key={i.issue_id} className="decision-note">
        <p>{msg}</p>
        {i.code !== "INCOME_AMOUNT_REQUIRED" && i.required_action && i.required_action !== i.message && <p>{i.required_action}</p>}
        {(codes[i.code] || !questions.length) && renderEdit(field, preferId)}
      </div>;
    })}
    {questions.filter((q: any) => {
      const tail = q.field_path.split("/").pop();
      const id = tail === "amount_gross" ? operands.missing_amount_event_ids?.[0] :
        tail === "receipt_status" ? operands.expected_event_ids?.[0] : undefined;
      const field = tail === "completeness_declarations" && a.category_id === "income" ? "complete" : paths[tail] || tail;
      return !seenTargets.has(resolveTarget(field, id));
    }).map((q: any) => {
      const tail = q.field_path.split("/").pop();
      const id = tail === "amount_gross" ? operands.missing_amount_event_ids?.[0] :
        tail === "receipt_status" ? operands.expected_event_ids?.[0] : undefined;
      const field = tail === "completeness_declarations" && a.category_id === "income" ? "complete" : paths[tail] || tail;
      return <div key={q.question_id} className="decision-note">
        <strong>{q.question}</strong>
        {(q.why_needed || q.material_effect) && <p>{q.why_needed || q.material_effect}</p>}
        {renderEdit(field, id)}
      </div>;
    })}
  </section>;
}

function Decision({ a, form, r, reuse, prices }: any) {
  const members = (a.group_member_ids || []).map((id: string, idx: number) =>
    entryLabel(id, form, idx + 1),
  );
  const issues = (r.issues || []).filter(i => issueScope(i, r) === a.assessment_id);
  const questions = (r.follow_up_questions || []).filter(q => q.scope_id === a.assessment_id);
  const criterionStatus = c => c.evidence?.status || c.status;
  const attention = a.criteria.filter(c => ["NOT_SATISFIED","NOT_YET_SATISFIED","UNKNOWN","CONFLICT"].includes(criterionStatus(c)));
  const complete = a.criteria.filter(c => !attention.includes(c));
  const classification = (r.classifications || []).filter(c =>
    c.classified_entity_ids?.some(id => a.group_member_ids.includes(id)));
  const method = a.evidence?.method || classification[0]?.explanation;
  const issuerRev = issues.find((i: any) => i.code === "ISSUER_COVERAGE_REVIEW");
  const badgeText =
    a.decision_status === "ESTABLISHED"
      ? "Wajib"
      : a.decision_status === "NOT_ESTABLISHED"
        ? "Belum wajib saat ini"
        : a.status && a.status !== "UNKNOWN"
          ? labels[a.status] || "Perlu telaah"
          : "Menunggu fakta";
  return (
    <section className="sheet result">
      <div className="split">
        <div>
          <div className="eyebrow">
            {names[a.category_id] || a.category_id}
            {members.length > 0 && " · " + members.join(", ")}
          </div>
          <h2>{labels[a.decision_status] || a.decision_status}</h2>
        </div>
        <span className={"pill-badge status-" + String(a.decision_status).toLowerCase()}>
          {badgeText}
        </span>
      </div>
      {method && <p className="decision-method">{method}</p>}
      {!a.evidence && <p>{a.summary}</p>}
      {(() => {
        const actionableMsgs = new Set<string>(
          issues
            .filter((i: any) => i.severity !== "INFO" && i.code !== "CRITERIA_INCOMPLETE")
            .flatMap((i: any) => [
              i.message,
              i.code === "INCOME_AMOUNT_REQUIRED" ? "Nominal penghasilan belum diisi." : "",
            ])
            .filter(Boolean),
        );
        const reasons = [...new Set<string>(attention.map(c => c.evidence?.reason).filter((r: string) => r && !actionableMsgs.has(r)))];
        if (!reasons.length || (issues.some((i: any) => i.code === "INCOME_AMOUNT_REQUIRED") && a.decision_status === "UNDETERMINED")) return null;
        return <div className="summary-narrative">
          {reasons.map(reason => <p key={reason}>{reason}</p>)}
        </div>;
      })()}
      {issuerRev && a.decision_status === "NOT_ESTABLISHED" && (
        <p className="notice">
          <span>
            <strong>Catatan bukti emiten tidak menahan keputusan ini.</strong>{" "}
            Status tetap <em>Belum wajib saat ini</em> karena dasar perhitungan belum mencapai nisab atau syarat utama belum terpenuhi. Lengkapi bukti cakupan &amp; periode zakat emiten hanya jika posisi berubah di atas nisab.
          </span>
        </p>
      )}
      {issuerRev && a.decision_status === "UNDETERMINED" && (
        <p className="notice">
          <span>
            <strong>Catatan bukti emiten menahan keputusan ini.</strong>{" "}
            Lengkapi bukti cakupan dan periode zakat emiten pada formulir saham untuk menutup penilaian.
          </span>
        </p>
      )}
      {a.evidence && (
        <p>
          <button
            type="button"
            className="plain"
            onClick={() => {
              const el = document.getElementById("evidence-" + a.assessment_id) as HTMLDetailsElement | null;
              if (el) {
                el.open = true;
                el.scrollIntoView({ behavior: "smooth", block: "center" });
              }
            }}
          >
            Lihat fakta &amp; sumber bukti kelompok ini →
          </button>
        </p>
      )}
      <NextSteps a={a} form={form} r={r} reuse={reuse} issues={a.decision_status === "NOT_ESTABLISHED" ? issues.filter((i: any) => i.code !== "ISSUER_COVERAGE_REVIEW") : issues} questions={questions}/>
      {(() => {
        const critHelps = db.education?.contextual_help?.criteria || {};
        const helpFor = (cid: string) => critHelps[`${a.category_id}:${cid}`] || critHelps[cid];
        const unmet = (a.criteria || [])
          .filter((c: any) => {
            const st = c.evidence?.status || c.status;
            return (
              ["NOT_SATISFIED", "NOT_YET_SATISFIED", "UNKNOWN", "CONFLICT"].includes(st) &&
              helpFor(c.criterion_id)
            );
          })
          .filter((c: any, idx: number, arr: any[]) => arr.findIndex((x) => x.criterion_id === c.criterion_id) === idx);
        if (!unmet.length) return null;
        return (
          <details className="tech-details criterion-help">
            <summary>Pahami kriteria ini</summary>
            {unmet.slice(0, 2).map((c: any) => {
              const h = helpFor(c.criterion_id);
              return (
                <div key={c.criterion_id} className="edu-callout-item">
                  <strong>{h.title}</strong>
                  <p>{h.explanation}</p>
                  <small>{h.next_step} · <a href={`#panduan/${h.topic_id}`}>Buka panduan {h.title} →</a></small>
                </div>
              );
            })}
          </details>
        );
      })()}
      <Basis a={a} r={r} />
      {a.status && a.status !== a.decision_status && a.status !== "UNKNOWN" && !(a.decision_status === "NOT_ESTABLISHED" && a.status === "REVIEW_REQUIRED" && issues.every((i: any) => i.code === "ISSUER_COVERAGE_REVIEW" || i.severity === "INFO")) && (
        <div className="flag">{labels[a.status] || a.status}</div>
      )}
      {!a.calculations.length && <p><strong>{r.audit?.task==="T2" ? "T2 hanya menilai kewajiban." :
        a.decision_status==="NOT_ESTABLISHED" ? "Tidak ada kewajiban pada penilaian ini." :
        a.decision_status==="ESTABLISHED" ? "Kewajiban ditetapkan. Besaran masih perlu ditelaah." :
        "Besaran belum dapat ditetapkan."}</strong></p>}
      {a.calculations.map((c: any) => {
        const moneyEst = estimateCalculationIdr(a, c, r, prices);
        return (
        <div key={c.calculation_id} className="amount">
          {c.kind === "CONDITIONAL_ESTIMATE" && (
            <small>Estimasi bersyarat</small>
          )}
          {c.kind === "NO_AMOUNT_DUE" && (
            <small>Tidak ada kewajiban yang ditetapkan pada tanggal penilaian ini</small>
          )}
          {["ASSESSED_AMOUNT","IN_KIND_DUE"].includes(c.kind) && (
            <small>
              {c.previously_accounted && Number(c.previously_accounted.value) > 0
                ? "Besaran zakat sebelum pengurang pembayaran terdahulu"
                : "Zakat yang perlu ditunaikan"}
            </small>
          )}
          <strong>{measure(c.display_result)}</strong>
          {c.basis && c.rate && c.display_result.unit===c.basis.unit && c.kind==="ASSESSED_AMOUNT" &&
            <p className="equation">{measure(c.basis)} × {measure({value:c.rate,unit:"RATIO"})} = {measure(c.raw_result)}</p>}
          {c.raw_result?.qualifier && (
            <p>
              {SPECIES_NAMES[c.raw_result.species] || c.raw_result.species} ·{" "}
              {String(c.raw_result.qualifier).replace(/^LB\d+\/[^;]+;\s*/i, "")}
            </p>
          )}
          <div className="calc-meta">
            {!(c.basis && c.rate && c.display_result.unit === c.basis.unit && c.kind === "ASSESSED_AMOUNT") && c.basis && (
              <span>
                Dasar perhitungan:{" "}
                {a.category_id === "fitrah" && c.basis.unit === "HEAD"
                  ? `${format(c.basis.value)} jiwa`
                  : measure(c.basis)}
              </span>
            )}
            {!(c.basis && c.rate && c.display_result.unit === c.basis.unit && c.kind === "ASSESSED_AMOUNT") && c.rate && (
              <span>
                {" "}
                ×{" "}
                {a.category_id === "fitrah" && c.display_result
                  ? c.display_result.unit === "IDR"
                    ? `Rp${format(c.rate)}/jiwa`
                    : `${format(c.rate)} ${units[c.display_result.unit] || c.display_result.unit}/jiwa`
                  : `kadar ${(Number(c.rate) * 100).toLocaleString("id-ID", {
                      maximumFractionDigits: 3,
                    })}%`}
              </span>
            )}
            {c.formula_id && (
              <small>
                {formulaNames[c.formula_id] || "Metode perhitungan terukur"}
              </small>
            )}
          </div>
          {moneyEst && moneyEst.isConverted && moneyEst.netIdr > 0 && (
            <div className="calc-adjustment">
              <span>
                Estimasi setara uang (Rupiah):{" "}
                <strong>≈ Rp{format(String(Math.round(moneyEst.netIdr)))}</strong>
              </span>
              <small>
                {" "}
                ({moneyEst.detailLabel} · {moneyEst.sourceLabel})
              </small>
            </div>
          )}
          {c.previously_accounted && Number(c.previously_accounted.value) > 0 && (
            <div className="calc-adjustment">
              <span>
                Sudah diperhitungkan sebelumnya:{" "}
                <strong>{measure(c.previously_accounted)}</strong>
              </span>
              {c.remaining_payable && (
                <span>
                  {" "}
                  · Sisa setelah pengurang yang dilaporkan{" "}
                  <strong>{measure(c.remaining_payable)}</strong>
                </span>
              )}
            </div>
          )}
        </div>
        );
      })}
      {a.evidence?.recommendations.some(text=>!questions.some(q=>q.question===text) && !issues.some(i=>i.message===text)) && <div className="basis-step">
        <strong>Langkah Anda</strong>
        {a.evidence.recommendations.filter(text=>!r.follow_up_questions?.some(q=>q.question===text)).map(text=><p key={text}>{text}</p>)}
      </div>}
      <details className="tech-details"><summary>Syarat yang diperiksa</summary>
        {[...attention, ...complete].map((c:any)=>{
          const ev=c.evidence;
          const bar=ratioBar(c.basis,c.threshold);
          const status=ev?.status || c.status;
          return <div className="row" key={c.criterion_id}>
            <span className="criterion-cell">
              {ev?.name || labels[c.criterion_id]}
              {ev?.required_condition && <small>{ev.required_condition}</small>}
              {ev && <small>{ev.reason} {ev.applicable && ev.effect}</small>}
              {bar && <div className="progress-track" aria-hidden="true"><div className={"progress-fill"+(bar.met?" met":"")} style={{width:bar.pct+"%"}}/></div>}
            </span>
            <strong>{ev?.applicable===null ? "Menunggu metode" : status==="NOT_YET_SATISFIED" ? "Belum terpenuhi" : (labels[status] || status)}</strong>
          </div>;
        })}
      </details>
      <Evidence a={a} r={r} />
      {(a.category_policy_id || a.calculations?.length > 0) && (
        <details className="tech-details">
          <summary>Diagnostik &amp; kode kebijakan teknis</summary>
          <small>
            Kebijakan: {a.category_policy_id}
            {a.calculations?.[0]?.formula_id
              ? ` · Formula: ${a.calculations[0].formula_id}`
              : ""}
            {a.calculations?.[0]?.parameter_ids?.length
              ? ` · Parameter: ${a.calculations[0].parameter_ids.join(", ")}`
              : ""}
          </small>
        </details>
      )}
    </section>
  );
}

function ObligationSummary({ title, assessments, r, prices }: any) {
  const money = buildMonetarySummary({...r, assessments}, prices);
  const pending = assessments.filter(a => a.decision_status === "UNDETERMINED").length;
  const due = assessments.filter(a => a.decision_status === "ESTABLISHED");
  const issued = due.flatMap(a => a.calculations.filter(c => ["ASSESSED_AMOUNT", "IN_KIND_DUE"].includes(c.kind)));
  const calcIds = new Set(issued.map(c => c.calculation_id));
  // Keep backend subtotals in their original units and never split a subtotal across audiences.
  const totals = (r.totals || []).filter(t => t.member_calculation_ids?.length &&
    t.member_calculation_ids.every(id => calcIds.has(id)));
  return <section className="obligation-summary">
    {title && <h3>{title}</h3>}
    <div className="status-grid">
      <div className="stat-pill"><small>Wajib ditetapkan</small><strong>{due.length} kelompok</strong></div>
      <div className="stat-pill"><small>Tidak / belum wajib</small><strong>{assessments.length - due.length - pending} kelompok</strong></div>
      <div className="stat-pill"><small>Menunggu kelengkapan</small><strong>{pending} kelompok</strong></div>
    </div>
    {money.blockedByOverlap && <p className="notice">Sebagian harta memiliki catatan potensi tumpang tindih atau pemeriksaan lanjutan, sehingga tidak digabungkan ke dalam satu total akhir.</p>}
    {totals.length > 0 && <div className="totals-box">
      {totals.map(t => <div key={t.total_id} className="amount">
        <small>{labels[t.kind] || t.kind} (satuan asli)</small><strong>{measure(t.amount)}</strong>
      </div>)}
    </div>}
    {money.entries.length > 0 && money.netDueTotal > 0 && !(totals.length === 1 && !money.hasConverted && money.unconverted.length === 0 && totals[0]?.amount?.unit === "IDR") && (
      <div className="money-total-card">
        <div className="money-total-head"><div>
          <small className="eyebrow">
            {money.blockedByOverlap
              ? "Kewajiban yang sudah dapat ditetapkan (terpisah dari potensi tumpang tindih)"
              : money.hasConverted
                ? "Taksiran setara rupiah (estimasi konversi — bukan satuan asli)"
                : "Besaran dalam rupiah"}
          </small>
          <strong className="money-total-figure">{money.hasConverted ? "≈ Rp" + format(String(Math.round(money.netDueTotal))) : "Rp" + format(money.netDueExact)}</strong>
          {money.priorPaid > 0 && <small>Sisa setelah Rp{money.hasConverted ? format(String(Math.round(money.priorPaid))) : format(money.priorPaidExact)} yang tercatat dibayar. Besaran awal Rp{money.hasConverted ? format(String(Math.round(money.grossTotal))) : format(money.grossExact)}.</small>}
        </div></div>
        <ul className="money-breakdown">
          {money.entries.map(entry => <li key={entry.id}>
            <span>{entry.category}{entry.est.isConverted ? " (" + entry.original + " · " + entry.est.detailLabel + ")" : ""}</span>
            <strong>{entry.est.isConverted ? "≈ Rp" + format(String(Math.round(entry.est.netIdr))) : "Rp" + format(entry.est.netExact)}</strong>
          </li>)}
        </ul>
        {money.hasDay7Diff && money.day7Date && (
          <details className="tech-details">
            <summary>Lihat proyeksi 7 hari ke depan ({dateText(money.day7Date)})</summary>
            <p className="money-projection">
              ≈ Rp{format(String(Math.round(money.day7Total)))}{" "}
              <span>(rentang Rp{format(String(Math.round(money.day7Low)))}–Rp{format(String(Math.round(money.day7High)))})</span>
              <small> · Simulasi tren statistik berbasis histori harga, bukan ketetapan resmi masa depan.</small>
            </p>
          </details>
        )}
        {money.unconverted.length > 0 && <small className="money-note">Acuan konversi belum tersedia untuk {money.unconverted.map(u => u.category + " (" + u.display + ")").join(", ")}.</small>}
      </div>
    )}
    {(() => {
      const hasInc = assessments.some(a => a.category_id === "income");
      const maalAssessments = assessments.filter(a => ["money", "gold", "silver", "trade", "industrialGoods", "corporate"].includes(a.category_id));
      if (!hasInc || !maalAssessments.length) return null;
      const incM = db.parameters?.P26?.value_decimal || "7640144";
      const incY = db.parameters?.P25?.value_decimal || "91681728";
      const scopeById = new Map<string, any>((r.audit?.scopes || []).map((s: any) => [s.assessment, s]));
      const usedGoldLines: string[] = [];
      for (const a of maalAssessments) {
        const s = scopeById.get(a.assessment_id);
        const conv = s?.operands?.threshold_conversion;
        if (s?.threshold != null && s?.unit === "IDR" && conv?.unit === "G_GOLD" && Number(conv.price) > 1) {
          const srcTxt = s.operands?.price_source === "SELF_REPORT"
            ? `harga emas Rp${format(conv.price)}/g yang Anda isi`
            : s.operands?.price_source === "ADMIN_OFFICIAL"
              ? `harga resmi aktif Rp${format(conv.price)}/g (${s.operands.admin_price_source_name || "Admin"})`
              : `harga acuan Rp${format(conv.price)}/g`;
          usedGoldLines.push(`Nisab ${(names[a.category_id] || a.category_id).toLowerCase()} ini Rp${format(s.threshold)}, berdasarkan ${srcTxt}.`);
        }
      }
      const goldSpot = findCommodityMarket("GOLD_MAAL", r, prices);
      const spotTotal = goldSpot ? Math.round(goldSpot.spot * 85) : null;
      const spotDiffers = spotTotal != null && maalAssessments.some((a) => {
        const s = scopeById.get(a.assessment_id);
        const conv = s?.operands?.threshold_conversion;
        return s?.unit === "IDR" && conv?.unit === "G_GOLD" && Number(conv.price) > 1 && Math.round(Number(s.threshold)) !== spotTotal;
      });
      return <p className="notice">
        <span>
          <strong>Acuan nisab yang digunakan tiap kelompok:</strong>{" "}
          Nisab penghasilan Rp{format(incM)}/bulan (Rp{format(incY)}/tahun) mengikuti ketetapan resmi SK Ketua BAZNAS No. 15 Tahun 2026.{" "}
          {usedGoldLines.length > 0
            ? usedGoldLines.join(" ")
            : `Nisab harta maal dihitung dari 85 g emas (${spotTotal ? "Rp" + format(String(spotTotal)) : "pada harga pasar aktif"}).`}
          {spotDiffers && goldSpot && spotTotal != null && (
            <> Sebagai pembanding umum (bukan yang dipakai kartu manual), harga emas pasar aktif saat ini Rp{format(String(goldSpot.spot))}/g (setara Rp{format(String(spotTotal))}).</>
          )}
        </span>
      </p>;
    })()}
    {!totals.length && issued.length > 0 && <p>Hasil per kelompok tertera pada kartu di bawah.</p>}
    {pending > 0 && <small className="money-note">{pending} kelompok masih perlu diperiksa. Lihat isian yang diminta pada kartu masing-masing.</small>}
  </section>;
}

function Result({ result, example, reuse, simulate }: any) {
  const [index, select] = useState(false),
    [tab, set] = useState("Hasil"),
    [classificationOnly, showClassification] = useState(false),
    [resultQuotes, setResultQuotes] = useState<{ key: string; payload: any }>();
  const r = result.alternative
    ? index
      ? result.alternative
      : result.baseline
    : result;
  const audit = r.audit;
  const form = audit?.submitted_form;
  const resultDate = String(audit?.raw?.context?.assessment_at || form?.date || "").slice(0, 10);
  const resultRegion = audit?.raw?.context?.region_code || form?.region_code || "";
  const resultQuoteKey = r.run_id + "/" + resultDate + "/" + resultRegion;
  const fallbackQuotes =
    livePrices?.prices?.length &&
    livePrices.requestDate === resultDate &&
    (livePrices.requestRegion || "") === resultRegion
      ? livePrices
      : null;
  const prices =
    form?.use_admin_price === false
      ? null
      : resultQuotes?.key === resultQuoteKey
        ? resultQuotes.payload
        : fallbackQuotes;
  useEffect(() => {
    if (!connected() || example || form?.use_admin_price === false) return;
    const qs = new URLSearchParams();
    if (/^\d{4}-\d{2}-\d{2}$/.test(resultDate)) qs.set("at", resultDate);
    if (resultRegion) qs.set("region_code", resultRegion);
    const suffix = qs.toString() ? `?${qs.toString()}` : "";
    let active = true;
    api("prices/current" + suffix)
      .then(p => { if (active && p) setResultQuotes({key: resultQuoteKey, payload: p}); })
      .catch(() => {});
    return () => { active = false; };
  }, [resultQuoteKey, example, form?.use_admin_price]);
  const classifications = r.classifications || [];
  const assessments = r.assessments || [];
  const relationships = r.asset_relationships || [];
  const ungrouped = classifications.filter(c => !c.selected_category_id &&
    c.classified_entity_ids.some(id=>!assessments.some(a=>a.group_member_ids.includes(id))));
  const corporate = assessments.filter(a => a.category_id === "corporate");
  const other = assessments.filter(a => a.category_id !== "corporate");
  const businessSubjects = new Set((audit?.raw?.subjects || []).filter(s => s.subject_type === "BUSINESS").map(s => s.subject_id));
  const businessContexts = new Set((r.contexts || []).filter(c => businessSubjects.has(c.subject_id)).map(c => c.assessment_context_id));
  const personal = other.filter(a => !businessContexts.has(a.assessment_context_id));
  const business = other.filter(a => businessContexts.has(a.assessment_context_id));
  const groups = corporate.length
    ? [{ title: other.length ? "Zakat Badan Usaha (Perusahaan)" : "Kewajiban Zakat Perusahaan", assessments: corporate },
       {title: "Zakat Pribadi (Muzaki Perorangan)", assessments: personal},
       {title: "Zakat Usaha", assessments: business}].filter(group => group.assessments.length)
    : [{ title: null, assessments: other }];
  const classificationSteps = new Set(
    classifications.flatMap((c: any) => c.reasoning_step_ids || []),
  );
  const visibleSteps = classificationOnly
    ? (r.reasoning_steps || []).filter((step: any) =>
        classificationSteps.has(step.step_id),
      )
    : r.reasoning_steps || [];
  return (
    <main className="wrap page">
      {heading(
        example
          ? "Contoh sintetis · hasil tersimpan"
          : r.synthetic
            ? "Contoh hasil simulasi sintetis"
            : "Hasil penilaian pakar",
        example || r.synthetic
          ? "Contoh hasil penilaian"
          : audit.task === "T3" ? "Hasil penilaian Anda" : tasks[audit.task] || "Hasil Zakat",
      )}
      {example && (
        <>
          <p>
            Rekaman uji FastAPI dan Pellet pada ontologi v{db.version}. Memilih
            contoh tidak menjalankan inferensi baru.
          </p>
          <div className="examples">
            {Object.entries({
              ...tasks,
              incomplete: "Data kurang",
              conflict: "Konflik",
            }).map(([k, v]) => (
              <button
                className={"btn " + (example === k ? "" : "line")}
                key={k}
                onClick={() => go("contoh/" + k)}
              >
                {v}
              </button>
            ))}
          </div>
        </>
      )}
      {result.alternative && (
        <section className="sheet">
          <h3>Perubahan hasil (Perbandingan skenario)</h3>
          {result.alternative.audit.submitted_form?.items.map((item,i)=>{
            const before = result.baseline.audit.submitted_form.items[i];
            if (!before) return <p key={i}>Ditambahkan · {entryLabel("item-"+(i+1),result.alternative.audit.submitted_form,i+1)}</p>;
            return moduleOf(item.module).fields.filter(f=>before[f.key]!==item[f.key]).map(f=>{
              const describe = v=>f.options.find(([code])=>code===v)?.[1] || v || "belum diisi";
              return <p key={i+"-"+f.key}>{item.label || moduleOf(item.module).title} · {f.label} · {describe(before[f.key])} → {describe(item[f.key])}</p>;
            });
          })}
          {([result.baseline,result.alternative]).map((scenario,side) => {
            const unmatched = scenario.assessments.filter(a=>!result.comparisons.some(c=>
              a.assessment_id === (side ? c.alternative_assessment_id : c.baseline_assessment_id)));
            return unmatched.length ? <p key={side}><strong>{side ? "Kelompok baru" : "Kelompok awal"}</strong> · {unmatched.map(a=>
              names[a.category_id]+" — "+labels[a.decision_status]+(a.calculations.length ? " "+measure(a.calculations[0].display_result) : "")).join(", ")}.
              Susunan anggota berubah sehingga selisih tidak dihitung.</p> : null;
          })}
          {result.comparisons.map((c: any) => {
            const a = result.baseline.assessments.find(
                (x: any) => x.assessment_id === c.baseline_assessment_id,
              ),
              b = result.alternative.assessments.find(
                (x: any) => x.assessment_id === c.alternative_assessment_id,
              );
            return (
              <div className="row" key={c.comparison_id}>
                <span>
                  <strong>
                    {names[a?.category_id || b?.category_id] ||
                      c.change_summary ||
                      "Kelompok harta"}
                    {c.comparable && c.delta && Number(c.delta.value) !== 0
                      ? " (berubah)"
                      : ""}
                  </strong>
                  <small>
                    Awal:{" "}
                    {a
                      ? (labels[a.decision_status] || a.decision_status) +
                        " · " +
                        measure(a.calculations[0]?.display_result)
                      : "Tidak ada"}
                    {" → "}
                    Alternatif:{" "}
                    {b
                      ? (labels[b.decision_status] || b.decision_status) +
                        " · " +
                        measure(b.calculations[0]?.display_result)
                      : "Tidak ada"}
                  </small>
                  {c.reason_codes?.length > 0 && (
                    <small>{c.reason_codes.includes("INCOMPARABLE_UNITS")
                      ? "Satuan atau jenis hasil berbeda. Selisih tidak dihitung."
                      : !a?.calculations?.length || !b?.calculations?.length
                      ? "Belum ada besaran yang ditetapkan pada kedua sisi untuk dibandingkan."
                      : "Lingkup atau kebijakan perhitungan tidak sepadan. Selisih tidak dihitung."}</small>
                  )}
                </span>
                <strong>
                  {c.comparable
                    ? "Selisih " + measure(c.delta)
                    : "Belum sebanding"}
                </strong>
              </div>
            );
          })}
          {!result.comparisons.length && (
            <p>Pengelompokan berubah atau hasil belum dapat dibandingkan.</p>
          )}
          <div className="seg">
            <button aria-pressed={!index} onClick={() => select(false)}>
              Awal
            </button>
            <button aria-pressed={index} onClick={() => select(true)}>
              Alternatif
            </button>
          </div>
        </section>
      )}
      <div className="tabs">
        {["Hasil", "Klasifikasi & Aset", "Penalaran", "Sumber", "Fakta & mesin"].map(
          (k) => (
            <button
              key={k}
              aria-pressed={tab === k}
              onClick={() => {
                showClassification(false);
                set(k);
              }}
            >
              {k}
            </button>
          ),
        )}
      </div>
      <div className="layout">
        <div>
          {tab === "Hasil" && (
            <>
              <section className="sheet executive-summary">
                <div className="eyebrow">
                  {example || r.synthetic
                    ? "Ringkasan contoh hasil penilaian (bukan data pribadi)"
                    : "Ringkasan keputusan menyeluruh"}
                </div>
                {assessments.some(a=>a.calculations.some(c=>c.previously_accounted?.value)) &&
                  <p>Jumlah di bawah adalah kewajiban sebelum pembayaran terdahulu. Lihat sisa pembayaran di rincian masing-masing.</p>}
                {form
                  ? <p>Per {dateText(form.date)} · {example || r.synthetic ? "Berdasarkan data contoh." : "Berdasarkan data yang Anda masukkan."}</p>
                  : (example || r.synthetic) ? <p>Berdasarkan data contoh sintetis — bukan penilaian pribadi Anda.</p> : null}
                {ungrouped.length>0 && <p className="notice">{ungrouped.length} catatan belum dapat dikelompokkan.
                  Hasil yang tersedia belum mencakup seluruh harta.</p>}
                {form && form.items.map((item,i)=>item.module==="MET" && (!item.purpose || item.purpose==="UNKNOWN") ?
                  <p key={i}>{entryLabel("item-"+(i+1),form,i+1)} · Apakah disimpan, dipakai atau dijual?
                    Tujuan menentukan apakah beratnya dapat digabung dengan simpanan.
                    <button className="plain" onClick={()=>reuse(form,"T3","item-"+(i+1),"purpose")}>Isi tujuan</button></p> : null)}
                <div className="obligation-groups">
                  {groups.map(group => <ObligationSummary key={group.title || "all"} title={group.title}
                    assessments={group.assessments} r={r} prices={prices}/>)}
                </div>
              </section>

              {(r.issues || []).filter(i => !issueScope(i, r) && i.code !== "CRITERIA_INCOMPLETE" &&
                i.severity !== "INFO").map(i => <div key={i.issue_id} className="alert">{i.message}</div>)}

              {(() => {
                const belowMetal = assessments.some(
                  (x) =>
                    ["gold", "silver"].includes(x.category_id) &&
                    x.decision_status === "NOT_ESTABLISHED" &&
                    (x.criteria || []).some((c: any) => c.criterion_id === "nisab" && c.status === "NOT_SATISFIED"),
                );
                const belowMoney = assessments.some(
                  (x) =>
                    x.category_id === "money" &&
                    x.decision_status === "NOT_ESTABLISHED" &&
                    (x.criteria || []).some((c: any) => c.criterion_id === "nisab" && c.status === "NOT_SATISFIED") &&
                    (x.criteria || []).some((c: any) => c.criterion_id === "ownership" && c.status === "SATISFIED"),
                );
                const showDhammul = belowMetal && belowMoney;
                const dedupedRels = (() => {
                  const rawRels = relationships.filter((rel: any) => rel.kind !== "EMBEDDED_CUSTODY_DEDUCTION");
                  const seenPairs = new Map<string, any>();
                  for (const rel of rawRels) {
                    const pairKey = [...(rel.entity_ids || [])].sort().join("|");
                    if (pairKey && seenPairs.has(pairKey)) {
                      const prev = seenPairs.get(pairKey);
                      // Prefer the more specific overlap/anti-double card when both describe the same pair.
                      if (rel.kind === "ECONOMIC_ASSET_OVERLAP" && prev.kind === "ISSUER_EXCLUSION_REVIEW") {
                        seenPairs.set(pairKey, {
                          ...prev,
                          summary: `${prev.summary} Keduanya juga ditautkan sebagai hak ekonomi yang sama sehingga ditahan dari penjumlahan ganda.`,
                          kind: "ECONOMIC_ASSET_OVERLAP",
                        });
                      }
                      continue;
                    }
                    seenPairs.set(pairKey || rel.relationship_id, rel);
                  }
                  return Array.from(seenPairs.values());
                })();
                if (!dedupedRels.length && !showDhammul) return null;
                return (
                <section className="sheet">
                  <div className="eyebrow">Hal yang perlu diperhatikan</div>
                  <h3>Hubungan &amp; interaksi antarharta</h3>
                  {dedupedRels.map((rel: any) => {
                    const targetItemId = (rel.entity_ids || []).find((id: string) => /^item-\d+$/.test(id));
                    const targetField = rel.kind === "ISSUER_EXCLUSION_REVIEW" ? "entity_zakat_settled" : "link";
                    return (
                    <div className="rel-card" key={rel.relationship_id}>
                      <div className="split">
                        <strong>{labels[rel.kind] || rel.kind}</strong>
                        <small>
                          {(rel.entity_ids || [])
                            .map((id: string, idx: number) =>
                              entryLabel(id, form, idx + 1),
                            )
                            .join(", ")}
                        </small>
                      </div>
                      <p>{rel.summary}</p>
                      {rel.causal_effect && <small>{rel.causal_effect}</small>}
                      {form && targetItemId && ["ECONOMIC_ASSET_OVERLAP", "ISSUER_EXCLUSION_REVIEW"].includes(rel.kind) && (
                        <button
                          type="button"
                          className="btn line"
                          onClick={() => {
                            const linkOwner = (rel.entity_ids || []).find((id: string) => {
                              const idx = Number((/^item-(\d+)$/.exec(id) || [])[1]) - 1;
                              return form.items?.[idx]?.link && form.items[idx].link !== "NONE";
                            }) || targetItemId;
                            reuse(form, "T3", linkOwner, linkOwner !== targetItemId ? "link" : targetField);
                          }}
                        >
                          {rel.kind === "ISSUER_EXCLUSION_REVIEW" ? "Perbaiki cakupan / hubungan" : "Perbaiki hubungan entri"}
                        </button>
                      )}
                    </div>
                    );
                  })}
                  {showDhammul && (
                    <div className="rel-card">
                      <strong>Pemisahan uji emas/perak &amp; tabungan (PMA 52/2014 vs dhammul-amwal)</strong>
                      <p>Sesuai profil standar Indonesia (PMA 52/2014 Pasal 4–10), simpanan emas dan tabungan uang pribadi diuji pada kelompok terpisah sehingga masing-masing berstatus belum mencapai nisab.</p>
                      <small>Catatan fikih alternatif: sebagian ulama menggabungkan harta bernilai tukar sejenis (dhammul-amwal) bila digabungkan melampaui nilai 85 g emas. Konsultasikan kepada amil bila ingin mengambil sikap kehati-hatian.</small>
                    </div>
                  )}
                </section>
                );
              })()}

              {[...assessments]
                .sort((x: any, y: any) => {
                  const rank = (s: string) =>
                    s === "ESTABLISHED" ? 0 : s === "NOT_ESTABLISHED" ? 2 : 1;
                  return rank(x.decision_status) - rank(y.decision_status);
                })
                .map((a: any) => (
                  <Decision key={a.assessment_id} a={a} form={form} r={r} reuse={reuse} prices={prices}/>
                ))}

              {(!assessments.length ? classifications : ungrouped).map((c, idx) => (
                <section className="sheet" key={c.classification_id}>
                  <h3>{c.classified_entity_ids.map(id => entryLabel(id, form, idx + 1)).join(", ")}</h3>
                  <ClassificationAdvice c={c} r={r}/>
                </section>
              ))}
              <p className="muted">Penilaian akademik berdasarkan data kasus. Untuk perkara yang memerlukan telaah, konfirmasikan kepada amil atau dewan syariah.</p>
            </>
          )}
          {tab === "Klasifikasi & Aset" && (
            <>
              <div className="split">
                <h2>Klasifikasi entri &amp; konsekuensi perhitungan (T1)</h2>
                {classificationSteps.size > 0 && <button className="plain" onClick={() => {
                  showClassification(true);
                  set("Penalaran");
                  window.scrollTo(0, 0);
                }}>Lihat dasar klasifikasi</button>}
              </div>
              {classifications.length === 0 && (
                <p>Tidak ada entri klasifikasi pada hasil ini.</p>
              )}
              {classifications.map((c: any, idx: number) => (
                <section className="sheet" key={c.classification_id}>
                  <div className="eyebrow">
                    {(c.classified_entity_ids || [])
                      .map((id: string) => entryLabel(id, form, idx + 1))
                      .join(", ")}
                  </div>
                  <h3>
                    {names[c.selected_category_id] ||
                      c.selected_category_id ||
                      "Perlu penentuan kategori"}
                  </h3>
                  <ClassificationAdvice c={c} r={r}/>
                  <details className="tech-details"><summary>Fakta teknis klasifikasi</summary>
                    <p>{c.facts_used.join(" · ")}</p>
                    {c.alternatives_considered?.length>0 && <p>Alternatif · {c.alternatives_considered.map(x=>names[x]||x).join(", ")}</p>}
                  </details>
                </section>
              ))}
              {relationships.length > 0 && (
                <section className="sheet">
                  <h3>Hubungan lintas aset (T4)</h3>
                  {relationships.map((rel: any) => (
                    <div className="rel-card" key={rel.relationship_id}>
                      <strong>{labels[rel.kind] || rel.kind}</strong>
                      <p>{rel.summary}</p>
                      {rel.causal_effect && <small>{rel.causal_effect}</small>}
                    </div>
                  ))}
                </section>
              )}
            </>
          )}
          {tab === "Penalaran" && (
            <>
              <h2>
                {classificationOnly ? "Dasar klasifikasi" : "Jejak keputusan"}
              </h2>
              <p>
                Setiap bukti SWRL mencocokkan premis dengan kesimpulan yang
                dikembalikan Pellet. Urutan ini menunjukkan hubungan bukti,
                bukan waktu aktivasi aturan.
              </p>
              {visibleSteps.map((s: any) => {
                const snippet = String(s.output_statement || "").replace(/\s+/g, " ").trim();
                const shortTitle = snippet.length > 70 ? snippet.slice(0, 67) + "…" : snippet;
                return (
                <details key={s.step_id}>
                  <summary>
                    {labels[s.kind] || s.kind}
                    {shortTitle ? ` — ${shortTitle}` : ""}{" "}
                    <small>{s.rule_ids.join(" · ")}</small>
                  </summary>
                  <p>{s.output_statement}</p>
                  {s.rule_ids.map((k: string) => (
                    <p key={k}>{db.policies[k]?.conclusion_or_action}</p>
                  ))}
                  {s.witness && (
                    <details className="tech-details">
                      <summary>Variabel teknis aturan (Pellet)</summary>
                      <Json obj={s.witness.variable_bindings} />
                    </details>
                  )}
                  <small>{s.input_fact_pointers.join(" · ")}</small>
                  {Array.from(new Set<string>(s.source_passage_ids)).map((k: string) => {
                    const p = r.passages.find((x: any) => x.passage_id === k);
                    return (
                      p && (
                        <small key={k}>
                          {p.source_id} · {p.locator}
                        </small>
                      )
                    );
                  })}
                </details>
                );
              })}
            </>
          )}
          {tab === "Sumber" && (
            <>
              <h2>Rujukan penilaian</h2>
              {assessments.map(a=><section key={a.assessment_id}>
                <h3>{names[a.category_id]} · {a.group_member_ids.map((id,i)=>entryLabel(id,form,i+1)).join(", ")}</h3>
                <Evidence a={a} r={r}/>
              </section>)}
              {!assessments.length && classifications.map(c=><ClassificationAdvice key={c.classification_id} c={c} r={r}/>)}
              <details className="tech-details"><summary>Seluruh petikan untuk audit</summary>
                {r.passages.map((p:any)=><Reference key={p.passage_id} p={p}/>)}
              </details>
              <h2>Parameter terpakai</h2>
              {r.parameters.map((p: any) => (
                <details key={p.parameter_id}>
                  <summary>
                    {p.name} · {p.parameter_id}{" "}
                    <small>
                      Versi {audit.parameter_versions[p.parameter_id]}
                    </small>
                  </summary>
                  <Json obj={p} />
                </details>
              ))}
            </>
          )}
          {tab === "Fakta & mesin" && (
            <>
              <h2>Eksekusi Pellet</h2>
              {audit.pellet.map((x: any) => (
                <details key={x.phase}>
                  <summary>
                    {x.phase}
                    <small>
                      {x.observed.length} hasil kueri · {x.milliseconds} ms ·{" "}
                      {x.consistent ? "Konsisten" : "Konflik"}
                    </small>
                  </summary>
                  <h4>Hasil yang diamati</h4>
                  <Json obj={x.observed} />
                  <h4>Fakta OWL dalam konteks ini</h4>
                  <Json obj={x.assertions} />
                </details>
              ))}
              {Object.entries({
                Formulir: form,
                "Fakta masukan": audit.raw,
                Normalisasi: audit.normalized,
                "Dasar dan operan": audit.scopes,
                Kebijakan: audit.policies,
                "Dukungan SWRL": audit.swrl,
                "Referensi OWL": audit.references,
              }).map(([key, val]) =>
                val ? (
                  <details key={key}>
                    <summary>{key}</summary>
                    <Json obj={val} />
                  </details>
                ) : null,
              )}
              <small>{r.ontology_version}</small>
            </>
          )}
        </div>
        <aside className="summary">
          <div className="eyebrow">Asesmen</div>
          <h3>
            {new Date(r.contexts[0].assessment_at).toLocaleDateString("id-ID", {
              dateStyle: "long",
              timeZone: r.audit.raw.context.timezone,
            })}
          </h3>
          <p>{r.notice}</p>
          <button
            className="btn full"
            onClick={() => save("mizan-hasil", result)}
          >
            <Download />
            Unduh hasil
          </button>
          {form && (
            <>
              <button className="plain" onClick={() => reuse(form)}>
                Ubah fakta
              </button>
              {simulate && (
                <button className="plain" onClick={() => simulate(form)}>
                  <Scale />
                  Bagaimana jika kondisi saya berubah?
                </button>
              )}
            </>
          )}
          <a className="plain" href="#penilaian/menyeluruh">
            Penilaian baru
          </a>
        </aside>
      </div>
    </main>
  );
}
function Panduan({ topic = "" }: { topic?: string }) {
  const ed = db.education || {};
  const concepts = ed.concepts || [];
  const categories = ed.categories || [];
  const examples = ed.comparison_examples || [];
  const [q, search] = useState("");
  const [tab, setTab] = useState("Konsep Dasar");
  const [catId, setCatId] = useState(categories[0]?.id || "penghasilan");
  const [openConcept, setOpenConcept] = useState<string>("");

  useEffect(() => {
    if (!topic) return;
    if (categories.some((c: any) => c.id === topic)) {
      setTab("Panduan Kategori");
      setCatId(topic);
      search("");
    } else if (concepts.some((c: any) => c.id === topic)) {
      setTab("Konsep Dasar");
      setOpenConcept(topic);
      search("");
    } else if (examples.some((e: any) => e.id === topic)) {
      setTab("Simulasi & Contoh");
      search("");
    }
  }, [topic]);

  const norm = q.trim().toLowerCase();
  const match = (obj: any) => !norm || JSON.stringify(obj).toLowerCase().includes(norm);
  const fConcepts = concepts.filter(match);
  const fCats = categories.filter(match);
  const fExamples = examples.filter(match);
  const activeCat = fCats.find((c: any) => c.id === catId) || fCats[0] || categories[0];

  const tabCounts: Record<string, number> = {
    "Konsep Dasar": fConcepts.length,
    "Panduan Kategori": fCats.length,
    "Tabel Perbandingan": fCats.length,
    "Simulasi & Contoh": fExamples.length,
  };

  return (
    <main className="wrap page">
      {heading(
        "Pusat pengetahuan muzakki",
        "Panduan Zakat",
        "Pelajari ketentuan syar'i tetap, parameter periode otoritas, perbedaan pendapat fikih, dan contoh kasus sebelum maupun sesudah menilai kewajiban Anda.",
      )}
      {ed.disclaimer && (
        <div className="notice edu-disclaimer" role="note">
          <span>
            <strong>Catatan keterbukaan ilmiah:</strong> {ed.disclaimer}
          </span>
        </div>
      )}
      <label className="search">
        <Search />
        <input
          aria-label="Cari materi panduan zakat"
          value={q}
          onChange={(e) => search(e.target.value)}
          placeholder="Cari topik: nisab, haul, emas, saham, titipan, rikaz, fitrah…"
        />
      </label>
      <div className="tabs">
        {Object.entries(tabCounts).map(([name, cnt]) => (
          <button
            key={name}
            type="button"
            aria-pressed={tab === name}
            onClick={() => setTab(name)}
          >
            {name} ({cnt})
          </button>
        ))}
      </div>

      {tab === "Konsep Dasar" && (
        <section className="edu-stack">
          <div className="edu-legend">
            {Object.entries(ed.natures || {}).map(([k, v]: any) => (
              <span key={k} className={`edu-badge nature-${k}`}>
                <strong>{v.label}:</strong> {v.description}
              </span>
            ))}
          </div>
          {fConcepts.map((c: any) => (
            <details
              key={c.id}
              id={`topic-${c.id}`}
              className="sheet faq-item"
              open={openConcept === c.id || (norm.length > 0 && fConcepts.length <= 3)}
              onToggle={(e) => {
                if ((e.currentTarget as HTMLDetailsElement).open) setOpenConcept(c.id);
              }}
            >
              <summary>
                <span>{c.question}</span>
                <span className={`edu-badge nature-${c.nature}`}>{c.nature_label}</span>
              </summary>
              <p className="edu-short">{c.short_answer}</p>
              <p><strong>Penjelasan &amp; dasar:</strong> {c.definition}</p>
              <p><strong>Contoh praktis:</strong> {c.example}</p>
              <p><strong>Pengecualian &amp; batas:</strong> {c.exceptions}</p>
              {c.parameters?.length > 0 && (
                <div className="edu-param-strip">
                  {c.parameters.map((p: any) => (
                    <span key={p.parameter_id} className="chip-btn">
                      {p.name}: {p.display_value}
                      {p.effective_from ? ` (berlaku ${p.effective_from})` : ""}
                    </span>
                  ))}
                </div>
              )}
              <div className="edu-source-list">
                <strong>Rujukan:</strong>{" "}
                {(c.sources || []).map((s: any, idx: number) => (
                  <React.Fragment key={s.source_id}>
                    {idx > 0 && " · "}
                    {/^https?:\/\//.test(s.url) ? (
                      <a href={s.url} target="_blank" rel="noreferrer">
                        {s.title} <ExternalLink size={13} />
                      </a>
                    ) : (
                      s.title
                    )}
                  </React.Fragment>
                ))}
              </div>
            </details>
          ))}
          {!fConcepts.length && <p>Tidak ada konsep dasar yang cocok dengan pencarian Anda.</p>}
        </section>
      )}

      {tab === "Panduan Kategori" && (
        <section>
          <div className="edu-pills" role="tablist" aria-label="Pilih kategori zakat">
            {fCats.map((cat: any) => (
              <button
                key={cat.id}
                type="button"
                className={"chip-btn" + (activeCat?.id === cat.id ? " active" : "")}
                onClick={() => setCatId(cat.id)}
              >
                {cat.title}
              </button>
            ))}
          </div>
          {activeCat ? (
            <article className="sheet edu-cat-guide">
              <div className="split">
                <div>
                  <div className="eyebrow">{activeCat.nature_label}</div>
                  <h2>{activeCat.title}</h2>
                  <p>{activeCat.subtitle}</p>
                </div>
                <a className="btn" href={activeCat.cta.href}>
                  <Calculator size={17} /> {activeCat.cta.label}
                </a>
              </div>
              <div className="edu-block">
                <h3>1. Pengertian</h3>
                <p>{activeCat.pengertian}</p>
              </div>
              <div className="edu-grid">
                <div className="edu-block">
                  <h3>2. Objek yang termasuk</h3>
                  <ul>{activeCat.objek_termasuk.map((x: string) => <li key={x}>{x}</li>)}</ul>
                </div>
                <div className="edu-block">
                  <h3>3. Dikecualikan / perlakuan berbeda</h3>
                  <ul>{activeCat.objek_terkecuali.map((x: string) => <li key={x}>{x}</li>)}</ul>
                </div>
              </div>
              <div className="edu-block">
                <h3>4. Syarat kewajiban</h3>
                <ul>{activeCat.syarat_kewajiban.map((x: string) => <li key={x}>{x}</li>)}</ul>
              </div>
              <div className="edu-grid-3">
                <div className="edu-stat">
                  <strong>5. Nisab</strong>
                  <p>{activeCat.nisab}</p>
                </div>
                <div className="edu-stat">
                  <strong>6. Haul / waktu kewajiban</strong>
                  <p>{activeCat.haul_waktu}</p>
                </div>
                <div className="edu-stat">
                  <strong>7. Kadar zakat</strong>
                  <p>{activeCat.kadar}</p>
                </div>
              </div>
              <div className="edu-block">
                <h3>8. Metode dan basis perhitungan</h3>
                <p>{activeCat.metode_perhitungan}</p>
                {activeCat.parameters?.length > 0 && (
                  <div className="edu-param-strip">
                    {activeCat.parameters.map((p: any) => (
                      <span key={p.parameter_id} className="chip-btn">
                        {p.parameter_id} · {p.name}: {p.display_value}
                      </span>
                    ))}
                  </div>
                )}
              </div>
              {activeCat.livestock_tables && (
                <div className="edu-block">
                  <h3>Ringkasan tabel ekor (PMA 69/2015 &amp; Panduan BAZNAS/Hadis)</h3>
                  <div className="table-scroll">
                    <table>
                      <thead>
                        <tr><th>Jenis</th><th>Rentang</th><th>Kewajiban</th><th>Pasal / Rujukan</th></tr>
                      </thead>
                      <tbody>
                        {Object.entries(activeCat.livestock_tables).flatMap(([sp, rows]: any) =>
                          rows.slice(0, 9).map((r: any) => (
                            <tr key={r.band_id}>
                              <td>{{ GOAT: "Kambing", SHEEP: "Domba", CATTLE: "Sapi", BUFFALO: "Kerbau", CAMEL: "Unta" }[sp] || sp}</td>
                              <td>{r.range}</td>
                              <td>{r.due_text}</td>
                              <td>{r.locator}</td>
                            </tr>
                          )),
                        )}
                      </tbody>
                    </table>
                  </div>
                </div>
              )}
              <div className="edu-grid-3">
                <div className="edu-stat">
                  <strong>9. Contoh wajib zakat</strong>
                  <p><em>{activeCat.contoh_wajib.label}</em></p>
                  <p>{activeCat.contoh_wajib.summary}</p>
                  <small><strong>Hitung:</strong> {activeCat.contoh_wajib.calculation}</small>
                </div>
                <div className="edu-stat">
                  <strong>10. Contoh belum wajib zakat</strong>
                  <p><em>{activeCat.contoh_belum_wajib.label}</em></p>
                  <p>{activeCat.contoh_belum_wajib.summary}</p>
                </div>
                <div className="edu-stat">
                  <strong>11. Contoh kondisi khusus</strong>
                  <p><em>{activeCat.contoh_khusus.label}</em></p>
                  <p>{activeCat.contoh_khusus.summary}</p>
                </div>
              </div>
              <div className="edu-grid">
                <div className="edu-block">
                  <h3>12. Kesalahan umum masyarakat</h3>
                  <ul>{activeCat.kesalahan_umum.map((x: string) => <li key={x}>{x}</li>)}</ul>
                </div>
                <div className="edu-block">
                  <h3>13. Perbedaan pendapat fikih</h3>
                  <ul>{activeCat.perbedaan_fikih.map((x: string) => <li key={x}>{x}</li>)}</ul>
                </div>
              </div>
              <div className="edu-block">
                <h3>14. Dasar hukum dan referensi</h3>
                <ul>
                  {(activeCat.passages || []).map((p: any) => (
                    <li key={p.passage_id}>
                      <strong>{p.source_id} ({p.locator}):</strong> {p.summary}
                    </li>
                  ))}
                </ul>
                <div className="edu-source-list">
                  {(activeCat.sources || []).map((s: any, idx: number) => (
                    <React.Fragment key={s.source_id}>
                      {idx > 0 && " · "}
                      {/^https?:\/\//.test(s.url) ? (
                        <a href={s.url} target="_blank" rel="noreferrer">
                          {s.title} <ExternalLink size={13} />
                        </a>
                      ) : (
                        s.title
                      )}
                    </React.Fragment>
                  ))}
                </div>
              </div>
              <div className="actions">
                <a className="btn" href={activeCat.cta.href}>
                  <Calculator size={17} /> {activeCat.cta.label}
                </a>
                <a className="btn line" href="#penilaian/menyeluruh">
                  <Layers size={17} /> Evaluasi bersama seluruh harta
                </a>
              </div>
            </article>
          ) : (
            <p>Tidak ada kategori yang cocok dengan pencarian Anda.</p>
          )}
        </section>
      )}

      {tab === "Tabel Perbandingan" && (
        <section className="sheet">
          <h2>Perbandingan Ringkas Nisab, Haul, dan Kadar</h2>
          <p>Seluruh angka di bawah diturunkan langsung dari parameter resmi yang aktif pada backend.</p>
          <div className="table-scroll">
            <table>
              <thead>
                <tr>
                  <th>Kategori</th>
                  <th>Nisab Aktif</th>
                  <th>Haul / Waktu</th>
                  <th>Kadar</th>
                  <th>Aksi</th>
                </tr>
              </thead>
              <tbody>
                {fCats.map((cat: any) => (
                  <tr key={cat.id}>
                    <td>
                      <strong>{cat.title}</strong>
                      <div><small>{cat.nature_label}</small></div>
                    </td>
                    <td>{cat.nisab}</td>
                    <td>{cat.haul_waktu}</td>
                    <td>{cat.kadar}</td>
                    <td><a href={cat.cta.href}>Nilai →</a></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {tab === "Simulasi & Contoh" && (
        <section className="edu-grid">
          {fExamples.map((ex: any) => (
            <article key={ex.id} className="sheet">
              <div className="eyebrow">Simulasi hipotetis</div>
              <h3>{ex.title}</h3>
              <p>{ex.scenario}</p>
              <div className="edu-stat">
                <strong>{ex.outcome_label}</strong>
                <p>{ex.amount_display}</p>
              </div>
              <p><small>{ex.explanation}</small></p>
              <div className="edu-meta-links">
                <a href={`#panduan/${ex.topic_id}`}>Pelajari konsep terkait →</a>
              </div>
            </article>
          ))}
          {!fExamples.length && <p>Tidak ada contoh simulasi yang cocok dengan pencarian Anda.</p>}
        </section>
      )}
    </main>
  );
}
function MarketReference() {
  const [date, setDate] = useState(todayWib);
  const [quote, setQuote] = useState<any>(() =>
    livePrices?.prices?.length && livePrices.requestDate === todayWib() && !livePrices.requestRegion
      ? livePrices
      : null,
  );
  const ready = connected();
  useEffect(() => {
    if (!ready || !date) return;
    let active = true;
    if (livePrices?.prices?.length && livePrices.requestDate === date && !livePrices.requestRegion) {
      setQuote(livePrices);
    } else {
      setQuote(null);
    }
    api("prices/current?at=" + encodeURIComponent(date))
      .then(value => { if (active) setQuote(value); })
      .catch(() => { if (active) setQuote((prev: any) => prev || { prices: [] }); });
    return () => { active = false; };
  }, [ready, date]);
  return <section className="sheet market-reference">
    <h2>Harga acuan komoditas</h2>
    <label>Tanggal acuan harga <input type="date" value={date} onChange={e => setDate(e.target.value)}/></label>
    {!ready || !date ? <p>Gunakan koneksi FastAPI dan tanggal acuan untuk melihat data harga.</p> :
      !quote ? <p>Memuat harga nasional…</p> :
      !quote.prices?.length ? <p>Harga acuan belum tersedia untuk tanggal ini.</p> :
      quote.projections?.length ? <ProjectionTable projections={quote.projections}/> :
      <ul>{quote.prices.map(p => <li key={p.commodity}>
        {COMMODITY_SHORT_LABELS[p.commodity] || p.commodity} · Rp{format(p.value_idr)}{COMMODITY_UNIT_SHORT[p.unit] || ""}
      </li>)}</ul>}
  </section>;
}

function Knowledge() {
  const [q, search] = useState(""),
    [tab, set] = useState("Sumber"),
    [count, limit] = useState(15);
  const groups: Record<string, any[]> = {
    Sumber: Object.values(db.sources),
    Parameter: Object.values(db.parameters),
    Kebijakan: Object.values(db.policies),
    SWRL: Object.values(db.rules),
    "Aturan logis": db.logical,
    "Tabel ternak": db.bands,
    "Matriks kompetensi": db.competency_matrix?.domains || [],
  };
  const rows = groups[tab].filter((x) =>
    JSON.stringify(x).toLowerCase().includes(q.toLowerCase()),
  );
  return (
    <main className="wrap page">
      {heading(
        "Basis pengetahuan",
        "Referensi zakat",
        "Periksa ketentuan dalam profil akademik Indonesia, matriks kompetensi, sumber yang mendasarinya, dan batas penerapannya.",
      )}
      <MarketReference/>
      <div className="tabs">
        {Object.keys(groups).map((k) => (
          <button
            key={k}
            aria-pressed={tab === k}
            onClick={() => {
              set(k);
              limit(15);
              search("");
            }}
          >
            {k} · {groups[k].length}
          </button>
        ))}
      </div>
      <div className="layout">
        <div>
          <div className="search">
            <Search />
            <input
              aria-label="Cari referensi"
              placeholder="Cari nama, ID, atau kata kunci"
              value={q}
              onChange={(e) => {
                search(e.target.value);
                limit(15);
              }}
            />
          </div>
          {rows.slice(0, count).map((x: any, i: number) => {
            const id =
              x.domain_id || x.id || x.parameter_id || x.band_id || x.source_id;
            const sources =
              x.passages || x.sources || db.parametersToPassages[id] || [];
            return (
              <details key={tab + id + i}>
                <summary>
                  {x.title || x.name_id || x.label || x.name || id}{" "}
                  <small>
                    {x.label ? "" : id} {x.version && " · v" + x.version}{" "}
                    {x.value_decimal &&
                      " · " + format(x.value_decimal) + " " + x.unit}
                    {x.competency_questions &&
                      " · " + x.competency_questions.length + " CQ"}
                  </small>
                </summary>
                {x.competency_questions && (
                  <div className="cq-list">
                    <p>
                      Kebijakan:{" "}
                      <code>{(x.category_policies || []).join(", ")}</code>
                    </p>
                    {x.competency_questions.map((cq: any) => (
                      <div className="rel-card" key={cq.cq_id}>
                        <strong>
                          {cq.cq_id} · {cq.question}
                        </strong>
                        <p>{cq.final_decision}</p>
                        <small>
                          Inferensi: {cq.intermediate_inference}
                          <br />
                          OWL/SWRL/Policy: {(cq.owl_swrl_policy || []).join(", ")}
                          <br />
                          Fakta wajib: {(cq.required_facts || []).join(", ")}
                          {cq.acceptance_tests?.length
                            ? " · Uji: " + cq.acceptance_tests.join(", ")
                            : ""}
                        </small>
                      </div>
                    ))}
                  </div>
                )}
                {x.source_id && <Reference p={x} />}
                {x.input_conditions && (
                  <>
                    <h4>Kondisi</h4>
                    <p>{x.input_conditions}</p>
                    <h4>Tindakan</h4>
                    <p>{x.conclusion_or_action}</p>
                  </>
                )}
                {x.activation_reason && <p>{x.activation_reason}</p>}
                {sources.map(
                  (k: string) =>
                    db.passages[k] && <Reference p={db.passages[k]} key={k} />,
                )}
                <details>
                  <summary>Data lengkap</summary>
                  <Json obj={x} />
                </details>
              </details>
            );
          })}
          {rows.length === 0 && <p>Tidak ditemukan. Coba istilah lain.</p>}
          {count < rows.length && (
            <button className="plain" onClick={() => limit(count + 25)}>
              Tampilkan lebih banyak
            </button>
          )}
        </div>
        <aside className="summary">
          <h3>
            <BookOpen /> Ontologi v{db.version}
          </h3>
          <p>
            Daftar ini menunjukkan pengetahuan terdaftar. Bukti inferensi tiap
            kasus ada pada hasil penilaian.
          </p>
          <a
            className="btn line"
            href={hosted ? "/zakat-integrated.owl" : "/v1/knowledge/ontology"}
            download
          >
            <Download />
            Unduh OWL
          </a>
          <small>SHA-256 · {db.sha256}</small>
        </aside>
      </div>
    </main>
  );
}
function Runs({ config, done }) {
  const [rows, set] = useState<any[]>([]),
    [hasMore, setHasMore] = useState(false),
    [loading, setLoading] = useState<boolean>(connected()),
    [msg, error] = useState("");
  const reload = (offset = 0, append = false) => {
    setLoading(true);
    return api(`runs?limit=50&offset=${offset}`)
      .then((res) => {
        const list = Array.isArray(res) ? res : res?.runs || [];
        set((cur) => (append ? [...cur, ...list] : list));
        setHasMore(list.length === 50);
        error("");
      })
      .catch((e) => error(e.message))
      .finally(() => setLoading(false));
  };
  useEffect(() => {
    if (connected()) reload(0, false);
    else setLoading(false);
  }, [current()]);
  const formatRunTitle = (x: any) => {
    const catNames = [...new Set<string>((x.categories || []).map((c: string) => names[c] || c))];
    const mainName = x.primary_label || (catNames.length ? catNames.slice(0, 2).join(" & ") + (catNames.length > 2 ? ` (+${catNames.length - 2})` : "") : (x.task ? tasks[x.task] : x.state));
    const datePart = x.assessment_date ? dateText(x.assessment_date) : "";
    const statusPart = x.has_conflict
      ? "Konflik fakta"
      : x.statuses?.length
        ? x.statuses.every((s: string) => s === "ESTABLISHED")
          ? "Wajib ditetapkan"
          : x.statuses.every((s: string) => s === "NOT_ESTABLISHED")
            ? "Belum wajib"
            : x.statuses.includes("UNDETERMINED")
              ? "Menunggu kelengkapan"
              : "Campuran"
        : "";
    return [mainName, datePart, statusPart].filter(Boolean).join(" · ");
  };
  return (
    <main className="wrap page">
      {heading(
        "Ruang pribadi",
        "Riwayat penilaian",
        "Hasil tersimpan untuk sesi perangkat ini. Menghapus kasus juga menghapus hasil terkait.",
      )}
      {!connected() && <Offline config={config} />}
      <p>{msg}</p>
      {loading && !rows.length && (
        <section className="sheet">
          <p>Memuat riwayat penilaian…</p>
        </section>
      )}
      {!loading && !rows.length && (
        <section className="sheet">
          <h3>
            <History />
            Belum ada hasil
          </h3>
          <p>
            Setelah menjalankan penilaian, Anda bisa melihat kembali fakta dan
            rujukannya di sini.
          </p>
          <a className="btn" href="#penilaian">
            Mulai penilaian
          </a>
        </section>
      )}
      {rows.map((x) => (
        <div className="row" key={x.run_id}>
          <div>
            <strong>
              {formatRunTitle(x)}
              {x.task === "T4"
                ? x.baseline
                  ? " · Alternatif"
                  : " · Awal"
                : ""}
            </strong>
            <small>
              {x.task ? tasks[x.task] : x.state} · {new Date(x.created_at).toLocaleString("id-ID")} · {x.run_id}
            </small>
          </div>
          <div className="actions">
            <button
              className="plain"
              onClick={async () => {
                try {
                  let r = await api("runs/" + x.run_id + "/result");
                  if (x.baseline) {
                    const b = await api("runs/" + x.baseline + "/result");
                    r = {
                      baseline: b,
                      alternative: r,
                      comparisons: r.comparisons,
                    };
                  }
                  done(r);
                } catch (e: any) {
                  error(e.message);
                }
              }}
            >
              Buka
            </button>
            <button
              className="plain"
              aria-label="Hapus kasus"
              onClick={async () => {
                if (!confirm("Hapus kasus dan seluruh hasil terkait?")) return;
                try {
                  await api("cases/" + x.case_id, undefined, "", "DELETE");
                  set((cur) => cur.filter((item) => item.case_id !== x.case_id));
                } catch (e: any) {
                  error(e.message);
                }
              }}
            >
              <Trash2 />
            </button>
          </div>
        </div>
      ))}
      {hasMore && (
        <p>
          <button className="btn line" disabled={loading} onClick={() => reload(rows.length, true)}>
            {loading ? "Memuat…" : "Muat lebih banyak riwayat"}
          </button>
        </p>
      )}
    </main>
  );
}
function Operator({ config }) {
  const [token, auth] = useState(""),
    [data, set] = useState<any>(),
    [msg, error] = useState(""),
    [okMsg, setOkMsg] = useState(""),
    [note, setNote] = useState({}),
    [proposal, prop] = useState<any>({ kind: "parameter" }),
    [pricesInfo, setPricesInfo] = useState<any>(livePrices);
  const yyyymmdd = (d: string) => Number(d.replace(/-/g, ""));
  const yearStr = todayWib().slice(0, 4);
  const [priceForm, setPriceForm] = useState<any>({
    commodity: "GOLD_MAAL",
    region_code: "ID-NASIONAL",
    value_idr: "",
    valid_from_int: String(yyyymmdd(todayWib())),
    valid_until_int: `${yearStr}1231`,
    source_name: "",
    source_url: "",
  });
  const [fitrahForm, setFitrahForm] = useState<any>({
    region_code: "ID-32",
    label: "",
    cash_per_person_idr: "",
    rice_price_per_kg_idr: "",
    source_name: "",
    source_url: "",
  });
  const refresh = async () => {
    try {
      const [qData, pData] = await Promise.all([
        api("operator/queue", undefined, token),
        api("prices/current").catch(() => null),
      ]);
      set(qData);
      if (pData) {
        livePrices = pData;
        setPricesInfo(pData);
      }
      error("");
    } catch (e: any) {
      error(e.message);
    }
  };
  return (
    <main className="wrap page">
      {heading(
        "Akses terbatas",
        "Ruang operator",
        "Catat harga pasar resmi (Antam/Bapanas), tarif fitrah daerah, telaah kasus, dan usulan perubahan.",
      )}
      {!connected() && <Offline config={config} />}
      {msg && <p className="error">{msg}</p>}
      {okMsg && <p className="assumed">{okMsg}</p>}
      {!data ? (
        <form
          className="sheet"
          onSubmit={(e) => {
            e.preventDefault();
            refresh();
          }}
        >
          <label>
            Token operator
            <input
              required
              type="password"
              value={token}
              onChange={(e) => auth(e.target.value)}
            />
          </label>
          <button className="btn">Masuk</button>
        </form>
      ) : (
        <>
          <div className="split">
            <h2>Kelola harga komoditas &amp; tarif fitrah daerah</h2>
            <button
              className="plain"
              onClick={() => {
                auth("");
                set(null);
              }}
            >
              Keluar
            </button>
          </div>
          <form
            className="sheet"
            onSubmit={async (e) => {
              e.preventDefault();
              setOkMsg("");
              try {
                await api(
                  "operator/prices",
                  {
                    commodity: priceForm.commodity,
                    region_code: priceForm.region_code,
                    value_idr: parseHumanNumber(priceForm.value_idr, "price", "MON"),
                    valid_from_int: Number(priceForm.valid_from_int),
                    valid_until_int: Number(priceForm.valid_until_int),
                    source_name: priceForm.source_name,
                    source_url: priceForm.source_url || null,
                  },
                  token,
                );
                setPriceForm({ ...priceForm, value_idr: "", source_name: "", source_url: "" });
                await refresh();
                setOkMsg("Harga komoditas resmi tersimpan.");
              } catch (e: any) {
                error(e.message);
              }
            }}
          >
            <h3>Catat harga komoditas resmi (Antam / Bapanas)</h3>
            <div className="fields">
              <label>
                Komoditas
                <span className="select">
                  <select
                    value={priceForm.commodity}
                    onChange={(e) => setPriceForm({ ...priceForm, commodity: e.target.value })}
                  >
                    {(db.commodities || []).map((c: any) => (
                      <option key={c.code} value={c.code}>
                        {c.label} ({c.unit})
                      </option>
                    ))}
                  </select>
                  <ChevronDown />
                </span>
              </label>
              <label>
                Wilayah berlaku
                <span className="select">
                  <select
                    value={priceForm.region_code}
                    onChange={(e) => setPriceForm({ ...priceForm, region_code: e.target.value })}
                  >
                    {(db.regions || []).map((r: any) => (
                      <option key={r.code} value={r.code}>
                        {r.label} ({r.code})
                      </option>
                    ))}
                  </select>
                  <ChevronDown />
                </span>
              </label>
              <Field
                def={{ key: "value_idr", label: "Nominal harga (Rp)", type: "decimal", hint: "Contoh: 1.500.000 atau 25.000.000" }}
                d={{ ...priceForm, module: "CORP" }}
                change={(_k: string, v: string) => setPriceForm({ ...priceForm, value_idr: v })}
              />
              <label>
                Berlaku dari (YYYYMMDD)
                <input
                  value={priceForm.valid_from_int}
                  onChange={(e) => setPriceForm({ ...priceForm, valid_from_int: e.target.value })}
                />
              </label>
              <label>
                Berlaku sampai (YYYYMMDD)
                <input
                  value={priceForm.valid_until_int}
                  onChange={(e) => setPriceForm({ ...priceForm, valid_until_int: e.target.value })}
                />
              </label>
              <label>
                Sumber resmi (mis. Logam Mulia Antam / Bapanas)
                <input
                  required
                  value={priceForm.source_name}
                  onChange={(e) => setPriceForm({ ...priceForm, source_name: e.target.value })}
                />
              </label>
              <label>
                Tautan sumber (opsional)
                <input
                  value={priceForm.source_url}
                  onChange={(e) => setPriceForm({ ...priceForm, source_url: e.target.value })}
                />
              </label>
            </div>
            <button className="btn">Simpan harga resmi</button>
          </form>
          <form
            className="sheet"
            onSubmit={async (e) => {
              e.preventDefault();
              setOkMsg("");
              try {
                await api(
                  "operator/fitrah-tariffs",
                  {
                    region_code: fitrahForm.region_code,
                    label: fitrahForm.label,
                    cash_per_person_idr: parseHumanNumber(fitrahForm.cash_per_person_idr, "amount", "INC"),
                    rice_price_per_kg_idr: parseHumanNumber(fitrahForm.rice_price_per_kg_idr, "amount", "INC"),
                    source_name: fitrahForm.source_name,
                    source_url: fitrahForm.source_url || null,
                  },
                  token,
                );
                setFitrahForm({ ...fitrahForm, label: "", cash_per_person_idr: "", rice_price_per_kg_idr: "", source_name: "", source_url: "" });
                await refresh();
                setOkMsg("Tarif fitrah daerah tersimpan.");
              } catch (e: any) {
                error(e.message);
              }
            }}
          >
            <h3>Catat / perbarui tarif zakat fitrah daerah</h3>
            <div className="fields">
              <label>
                Provinsi / Wilayah
                <span className="select">
                  <select
                    value={fitrahForm.region_code}
                    onChange={(e) => setFitrahForm({ ...fitrahForm, region_code: e.target.value })}
                  >
                    {(db.regions || []).map((r: any) => (
                      <option key={r.code} value={r.code}>
                        {r.label} ({r.code})
                      </option>
                    ))}
                  </select>
                  <ChevronDown />
                </span>
              </label>
              <label>
                Judul / Keterangan SK (mis. SK BAZNAS Jabar 2026)
                <input
                  required
                  value={fitrahForm.label}
                  onChange={(e) => setFitrahForm({ ...fitrahForm, label: e.target.value })}
                />
              </label>
              <Field
                def={{ key: "cash_per_person_idr", label: "Nominal uang per jiwa (Rp)", type: "decimal" }}
                d={{ ...fitrahForm, module: "CORP" }}
                change={(_k: string, v: string) => setFitrahForm({ ...fitrahForm, cash_per_person_idr: v })}
              />
              <Field
                def={{ key: "rice_price_per_kg_idr", label: "Harga beras acuan per kg (Rp)", type: "decimal" }}
                d={{ ...fitrahForm, module: "CORP" }}
                change={(_k: string, v: string) => setFitrahForm({ ...fitrahForm, rice_price_per_kg_idr: v })}
              />
              <label>
                Rujukan surat keputusan / instansi
                <input
                  required
                  value={fitrahForm.source_name}
                  onChange={(e) => setFitrahForm({ ...fitrahForm, source_name: e.target.value })}
                />
              </label>
            </div>
            <button className="btn">Simpan tarif fitrah daerah</button>
          </form>
          {(pricesInfo?.prices?.length > 0 || pricesInfo?.regional_fitrah_tariffs?.length > 0) && (
            <section className="sheet">
              <h3>Catatan harga &amp; tarif aktif saat ini</h3>
              {(pricesInfo.prices || []).map((p: any) => (
                <div className="row" key={p.id}>
                  <span>{p.commodity} ({p.region_label}) · {p.source_name} ({p.valid_from_int}–{p.valid_until_int})</span>
                  <strong>Rp{format(p.value_idr)}</strong>
                </div>
              ))}
              {(pricesInfo.regional_fitrah_tariffs || []).map((t: any) => (
                <div className="row" key={t.tariff_id}>
                  <span>{t.label} ({t.region_code})</span>
                  <strong>Rp{format(t.cash_per_person_idr)}/jiwa</strong>
                </div>
              ))}
              <ProjectionTable projections={pricesInfo.projections || []} />
            </section>
          )}
          <div className="split">
            <h2>Antrean telaah</h2>
            <button
              className="plain"
              onClick={() => {
                auth("");
                set(null);
              }}
            >
              Keluar
            </button>
          </div>
          {!data.queue.length && !data.proposals.length && (
            <p>Antrean kosong.</p>
          )}
          {[...data.queue, ...data.proposals].map((x) => (
            <details key={x.id}>
              <summary>
                {x.issues?.[0]?.code || x.resource}
                <small>
                  {x.id} · {x.review?.state || x.state || "Belum ditelaah"}
                </small>
              </summary>
              {x.issues?.map((s) => (
                <p key={s.issue_id}>{s.message}</p>
              ))}
              <Json obj={x.payload ? JSON.parse(x.payload) : x.assessments} />
              <label>
                Catatan telaah
                <textarea
                  value={note[x.id] ?? x.review?.note ?? x.note ?? ""}
                  onChange={(e) => setNote({ ...note, [x.id]: e.target.value })}
                />
              </label>
              <div className="actions">
                {Object.entries({
                  REVIEWED: "Sudah ditelaah",
                  NEEDS_FACTS: "Minta kelengkapan",
                  ESCALATED: "Rujuk ke pakar",
                }).map(([state, label]) => (
                  <button
                    key={state}
                    className="btn line"
                    onClick={async () => {
                      try {
                        await api(
                          "operator/review",
                          {
                            resource: x.id,
                            state,
                            note: note[x.id] || x.review?.note || x.note || "",
                          },
                          token,
                        );
                        await refresh();
                      } catch (e: any) {
                        error(e.message);
                      }
                    }}
                  >
                    {label}
                  </button>
                ))}
              </div>
            </details>
          ))}
          <form
            className="sheet"
            onSubmit={async (e) => {
              e.preventDefault();
              try {
                await api("operator/proposals", proposal, token);
                prop({ kind: "parameter" });
                await refresh();
              } catch (e: any) {
                error(e.message);
              }
            }}
          >
            <h3>Usulkan perubahan</h3>
            <div className="fields">
              {Object.entries({
                kind: "Jenis",
                resource: "ID parameter atau kategori",
                proposed_value: "Nilai usulan",
                reason: "Alasan",
                source_id: "ID sumber",
                locator: "Bagian sumber",
              }).map(([key, label]) => (
                <Field
                  key={key}
                  def={{
                    label,
                    key,
                    type: key === "kind" ? "select" : "text",
                    options: [
                      ["parameter", "Parameter"],
                      ["policy", "Kebijakan"],
                    ],
                  }}
                  d={proposal}
                  change={(k, v) => prop({ ...proposal, [k]: v })}
                />
              ))}
            </div>
            <button className="btn">Kirim usulan</button>
          </form>
        </>
      )}
    </main>
  );
}
function App() {
  const [path, route] = useState(location.hash.slice(1)),
    [modal, config] = useState(false),
    [result, show] = useState<any>(),
    [prior, reuse] = useState<any>(),
    [startTask, setStartTask] = useState("T3"),
    [rev, bump] = useState(0);
  const [page, key] = path.split("/");
  useEffect(() => {
    const on = () => {
      route(location.hash.slice(1));
      window.scrollTo(0, 0);
      if (location.hash !== "#penilaian/edit") {
        reuse(undefined);
        setStartTask("T3");
      }
    };
    window.addEventListener("hashchange", on);
    return () => window.removeEventListener("hashchange", on);
  }, []);
  const shared = {
    config: () => config(true),
    done: (v) => {
      show(v);
      go("hasil");
    },
  };
  const [editTarget, setEditTarget] = useState<{id:string; field?:string}>();
  useEffect(() => {
    if (path !== "penilaian/edit" || !editTarget) return;
    const section = document.getElementById(editTarget.id);
    const input = editTarget.field
      ? section?.querySelector<HTMLElement>('[data-field="' + CSS.escape(editTarget.field) + '"]')
      : section?.querySelector<HTMLElement>('input[data-field], select[data-field]');
    for (let details = input?.closest("details"); details; details = details.parentElement?.closest("details")) {
      details.open = true;
    }
    input?.focus({preventScroll:true});
    (input || section)?.scrollIntoView({block:"center"});
    setEditTarget(undefined);
  }, [path, editTarget]);
  const useCase = (d, targetTask = "T3", id?, field?) => {
    setEditTarget(id ? {id, field} : undefined);
    reuse(structuredClone(d));
    setStartTask(targetTask);
    go("penilaian/edit");
  };
  const simulateCase = (d) => useCase(d, "T4");
  return (
    <>
      <Header key={page} page={page || "beranda"} config={shared.config} />
      {page === "penilaian" ? (
        <Assessment
          key={key || "new"}
          initial={key === "MON_SHARE" ? "MON_SHARE" : moduleOf(key)?.key}
          initialTask={key === "edit" ? startTask : "T3"}
          comprehensive={key === "menyeluruh" || key === "studi-kasus"}
          prior={
            key === "studi-kasus" && db.master_case_template
              ? structuredClone(db.master_case_template)
              : prior
          }
          {...shared}
        />
      ) : page === "panduan" ? (
        <Panduan topic={key || ""} />
      ) : page === "hasil" && result ? (
        <Result result={result} reuse={useCase} simulate={simulateCase} />
      ) : page === "riwayat" ? (
        <Runs key={rev} {...shared} />
      ) : page === "operator" ? (
        <Operator config={shared.config} />
      ) : page === "referensi" ? (
        <Knowledge />
      ) : page === "contoh" &&
        ["T1", "T2", "T3", "T4", "conflict", "incomplete"].includes(key) ? (
        <Replay key={key} id={key} reuse={useCase} simulate={simulateCase} />
      ) : (
        <Home
          onStartSituations={(items: any[]) =>
            useCase(
              {
                date: todayWib(),
                profile: db.profile,
                items,
              },
              "T3",
            )
          }
        />
      )}
      <footer>
        <div className="wrap split">
          <Brand />
          <div>
            <small>Profil akademik Indonesia · v{db.version}</small>
            <small>Hasil penilaian memerlukan verifikasi ahli.</small>
          </div>
          <div className="footer-actions">
            <a className="plain" href="#operator">
              <UserRound size={15} />
              Ruang operator
            </a>
            {hosted && (
              <button className="plain" onClick={shared.config}>
                {connected() ? "Kelola koneksi" : "Hubungkan FastAPI"}
              </button>
            )}
          </div>
        </div>
      </footer>
      {modal && (
        <Connection
          close={() => {
            config(false);
            bump(rev + 1);
          }}
        />
      )}
    </>
  );
}
function Replay({ id, reuse, simulate }: any) {
  const [result, set] = useState(),
    [failed, fail] = useState(false);
  useEffect(() => {
    fetch("/" + id + ".json")
      .then((r) => r.json())
      .then(set)
      .catch(() => fail(true));
  }, []);
  return result ? (
    <Result result={result} example={id} reuse={reuse} simulate={simulate} />
  ) : (
    <main className="wrap page">
      {failed ? "Contoh tidak tersedia." : "Memuat bukti…"}
    </main>
  );
}
const root = createRoot(document.getElementById("root")!);
Promise.all([
  load(),
  fetch("/examples.json").then((r) => r.json()),
  connected() ? api("prices/current").catch(() => ({ prices: [], regional_fitrah_tariffs: [] })) : Promise.resolve({ prices: [], regional_fitrah_tariffs: [] }),
])
  .then(([data, samples, prices]) => {
    db = data;
    examples = samples;
    livePrices = prices ? { ...prices, requestDate: todayWib(), requestRegion: "" } : { prices: [], regional_fitrah_tariffs: [] };
    root.render(<App />);
  })
  .catch(() =>
    root.render(
      <main className="wrap page">
        Basis pengetahuan tidak tersedia.{" "}
        <button onClick={() => location.reload()}>Muat ulang</button>
      </main>,
    ),
  );
