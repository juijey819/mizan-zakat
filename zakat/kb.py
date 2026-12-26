"""Read-only runtime registry and witness templates from the exact Protégé artifact."""

from rdflib import Graph, Namespace, Literal, URIRef, RDF, RDFS, OWL, XSD
import json, hashlib
from .engine import INTEGRATED

HASH = hashlib.sha256(INTEGRATED.read_bytes()).hexdigest()
if HASH != "7d03be856d0257b85da2c2ac2a3641709ac5327df6a4d94a0f95d7a9d53019c7":
    raise RuntimeError("Knowledge snapshot belum diverifikasi")
Z = Namespace("https://example.org/ahaf/zakat#")
K = Namespace("https://example.org/ahaf/zakat/metadata#")
S = Namespace("http://www.w3.org/2003/11/swrl#")
graph = Graph().parse(INTEGRATED, format="xml")


def name(t):
    return str(t).rsplit("#", 1)[-1].rsplit("/", 1)[-1]


def terms(s, p):
    return sorted(name(v) for v in graph.objects(s, p))


def text(s, p):
    return str(graph.value(s, p) or "")


def ids(t):
    return sorted(graph.subjects(RDF.type, t))


def triple(x):
    if (x, RDF.type, S.Variable) in graph:
        return "?" + name(x).removeprefix("var_")
    if isinstance(x, Literal):
        return {XSD.boolean: "b:", XSD.integer: "i:", XSD.decimal: "d:", XSD.string: "s:", None: "s:"}[
            x.datatype
        ] + str(x)
    return name(x)


def atom(a):
    if graph.value(a, S.builtin):
        return [
            "B",
            name(graph.value(a, S.builtin)),
            *[triple(v) for v in graph.items(graph.value(a, S.arguments))],
        ]
    if graph.value(a, S.classPredicate):
        return ["C", name(graph.value(a, S.classPredicate)), triple(graph.value(a, S.argument1))]
    p = graph.value(a, S.propertyPredicate)
    return [
        "D" if (p, RDF.type, OWL.DatatypeProperty) in graph else "O",
        name(p),
        triple(graph.value(a, S.argument1)),
        triple(graph.value(a, S.argument2)),
    ]


def passage(p):
    return {
        "id": name(p),
        "source_id": name(graph.value(p, Z.passageOf)),
        "locator": text(p, Z.sourceLocator),
        "summary": text(p, Z.passageSummary),
        "boundary": text(p, Z.passageInterpretationBoundary),
    }


PASSAGES = {name(p): passage(p) for p in ids(Z.SourcePassage)}
RULES = {}
for r in ids(S.Imp):
    key = text(r, RDFS.label)
    if graph.value(r, K.knowledgeRuleReference) != Z[key]:
        raise ValueError(key)
    RULES[key] = {
        "id": key,
        "legacy": sorted(
            name(i).removeprefix("LOGICAL_") for i in graph.subjects(Z.logicalRuleImplementedByRule, Z[key])
        ),
        "passages": terms(Z[key], Z.citesPassage),
        "body": [atom(a) for a in graph.items(graph.value(r, S.body))],
        "head": [atom(a) for a in graph.items(graph.value(r, S.head))],
    }
RULES = dict(sorted(RULES.items()))
PREDICATES = {p for r in RULES.values() for kind, p, *args in r["body"] if kind != "B"}
STATIC = {
    (name(s), "type", name(o)) if p == RDF.type else (name(s), name(p), triple(o))
    for s, p, o in graph
    if (p == RDF.type and name(o) in PREDICATES or name(p) in PREDICATES) and isinstance(s, URIRef)
}
RECORDS = {name(x): json.loads(str(v)) for x, v in graph.subject_objects(K.registryRecord)}
PARAMETERS = {k: v for k, v in RECORDS.items() if "parameter_id" in v}
LIVESTOCK = [v for k, v in sorted(RECORDS.items()) if "band_id" in v]
SOURCES = {
    name(x): RECORDS.get(
        name(x),
        {
            "source_id": name(x),
            "title": text(x, Z.sourceTitle) or text(x, RDFS.label),
            "url": text(x, Z.sourceURL),
            "locator": text(x, Z.sourceGeneralLocator),
        },
    )
    for x in ids(Z.KnowledgeSource)
}
POLICIES = {}
for x in ids(Z.BackendDecisionPolicy):
    refs = terms(x, Z.citesPassage)
    guards = json.loads(text(x, K.guardCodes))
    POLICIES[name(x)] = dict(
        id=name(x),
        implementation=text(x, K.backendEntryPoint),
        input_conditions=text(x, K.inputCondition),
        conclusion_or_action=text(x, K.decisionAction)
        .replace("HermiT", "Pellet")
        .replace("Drools", "Pellet"),
        citations=[[PASSAGES[i]["source_id"], PASSAGES[i]["locator"]] for i in refs],
        passages=refs,
        test_cases=terms(x, K.testCase),
        guard_codes=guards,
        version=text(x, K.policyVersion),
        authority=text(x, K.authority),
        scope=terms(x, Z.policyAppliesToCategory) or terms(x, Z.policySupportsTask),
        exceptions=guards
        or [text(x, K.inputCondition) + " · Jika prasyarat tidak tersedia, jangan terapkan tindakan."],
        applicability_period=text(x, K.applicabilityPeriod),
    )
# Operational evidence handling for a self-reported academic quote.
# Keep the OWL source policy and its citations identifiable in the audit.
_market = POLICIES["BP-MARKET"]
_market.update(
    version=_market["version"] + "+quote.1",
    input_conditions="Harga positif untuk komoditas, satuan, tanggal dan wilayah penilaian yang sama.",
    conclusion_or_action=(
        "Dalam konsultasi akademik, gunakan harga yang dilaporkan pengguna dan tandai asalnya. "
        "Catatan bebas tidak memverifikasi harga. Tahan bila harga hilang atau bertentangan. "
        "Di luar konsultasi akademik dan simulasi, pertahankan syarat rujukan dokumenter."
    ),
)
CATEGORIES = {}
ALTERNATIVES = {}
BRANCHES = {}
BRANCH_RECORDS = {}
BRANCH_IDS = {}
CATEGORY_IDS = {}
for x in ids(Z.CategoryPolicy):
    rec = RECORDS[name(x)]
    category = name(graph.value(x, Z.policyCategory))
    profile = name(graph.value(x, Z.policyOfProfile))
    branch = rec["branch"]
    BRANCH_RECORDS[branch] = rec
    BRANCH_IDS[(category, branch)] = name(x)
    if profile == "profile_ID_MAIN_v1":
        if category not in CATEGORIES or branch in {"SHARE_MUI_TRADING_PLAIN", "CORP_NET_ASSETS"}:
            CATEGORIES[category] = rec
            CATEGORY_IDS[category] = name(x)
    else:
        ALTERNATIVES[profile] = rec
    BRANCHES[branch] = dict(
        requires_met=terms(x, Z.requiresCriterion),
        explicit_not_applicable=terms(x, Z.allowsNotRequiredCriterion),
        criterion_set_key=text(x, Z.criterionSetKey),
    )
METHODS = {"categories": CATEGORIES, "alternatives": ALTERNATIVES, "branches": BRANCH_RECORDS, "version": "2.1.0"}
REGIONS = sorted(
    [
        {
            "iri": name(x),
            "code": text(x, Z.regionCode),
            "label": text(x, RDFS.label) or name(x),
            "uses_national_fallback": text(x, Z.usesNationalFallbackTariff) == "true",
        }
        for x in ids(Z.JurisdictionRegion)
    ],
    key=lambda r: (0 if r["code"] == "ID-NASIONAL" else 1, r["code"]),
)
REGION_BY_CODE = {r["code"]: r for r in REGIONS if r["code"]}
REGION_BY_IRI = {r["iri"]: r for r in REGIONS}
FITRAH_TARIFFS = sorted(
    [
        {
            "tariff_id": name(x),
            "label": text(x, RDFS.label) or name(x),
            "region_iri": name(graph.value(x, Z.tariffForRegion)),
            "region_code": REGION_BY_IRI.get(name(graph.value(x, Z.tariffForRegion)), {}).get("code", "ID-NASIONAL"),
            "cash_per_person_idr": text(x, Z.fitrahCashPerPersonIDR),
            "rice_price_per_kg_idr": text(x, Z.fitrahStaplePricePerKgIDR),
            "staple_commodity": name(graph.value(x, Z.tariffUsesStaple)),
            "year_hijri": int(text(x, Z.tariffYearHijri) or 1447),
            "enabled": text(x, Z.tariffEnabled) == "true",
            "passage_ids": terms(x, Z.tariffEvidence),
            "source_tier": "OWL_SEED",
        }
        for x in ids(Z.RegionalFitrahTariff)
    ],
    key=lambda t: (0 if t["tariff_id"] == "FitrahTariff_Nasional_1447H" else 1, t["tariff_id"]),
)
COMMODITY_INDIVIDUALS = {
    "GOLD_MAAL": ("CommodityGold24K", "IDR_PER_G_GOLD", "Emas 24K (Antam/Pegadaian)"),
    "SILVER_999": ("CommoditySilver999", "IDR_PER_G_SILVER", "Perak Murni 999"),
    "PADDY": ("CommodityPaddy", "IDR_PER_KG_PADDY", "Gabah Kering Panen (GKP)"),
    "CORN": ("CommodityCorn", "IDR_PER_KG_PADDY", "Jagung Pipilan"),
    "RICE_MEDIUM": ("CommodityRiceMedium", "IDR_PER_KG_FOOD", "Beras Medium"),
    "RICE_PREMIUM": ("CommodityRicePremium", "IDR_PER_KG_FOOD", "Beras Premium"),
    "CATTLE": ("CommodityBeefCattle", "IDR_PER_HEAD", "Sapi / Kerbau Potong"),
    "GOAT_SHEEP": ("CommodityGoatSheep", "IDR_PER_HEAD", "Kambing / Domba"),
}
COMMODITIES = [
    {"code": code, "iri": iri, "unit": unit, "label": label}
    for code, (iri, unit, label) in COMMODITY_INDIVIDUALS.items()
]


def sources_for(key):
    return [
        dict(row.asdict())
        for row in graph.query(
            """
    PREFIX z: <https://example.org/ahaf/zakat#>
    SELECT DISTINCT ?passage ?source ?locator ?title ?url WHERE {
      ?entry (z:citesPassage|z:parameterEvidence|z:policyEvidence) ?passage .
      ?passage z:passageOf ?source ; z:sourceLocator ?locator .
      OPTIONAL { ?source z:sourceTitle ?title } OPTIONAL { ?source z:sourceURL ?url }
    } ORDER BY ?source ?locator""",
            initBindings={"entry": Z[key]},
        )
    ]
