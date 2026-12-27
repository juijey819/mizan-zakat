"""Local FastAPI application with revisioned inputs and isolated assessment jobs."""

from contextlib import asynccontextmanager, contextmanager
import hmac
import json
import os
from pathlib import Path
import secrets
import sqlite3
from uuid import uuid4

from fastapi import BackgroundTasks, FastAPI, Header, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from .backend_policies import POLICIES, VERSION
from .contracts import ContractError, INPUT, SCENARIO, validate_case
from .engine import EngineError, PELLET_POOL, ROOT
from .kb import REGION_BY_CODE
from .price_store import (
    COMMODITY_UNITS,
    current_catalog,
    ensure_tables,
    normalize_region_code,
    record_fitrah_tariff,
    record_price,
)
from .reasoner import compare, evaluate, scenario_case
from .registry import (
    DATASET,
    FIT_ALT_PROFILE,
    HIST_2025_PROFILE,
    LIV_BAZNAS_PROFILE,
    METHODS,
    PARAMETERS,
    PROFILE,
    SOURCES,
    read,
)
from .rules import RULES
from .trace import fingerprint, stamp

DATABASE = Path(os.environ.get("ZAKAT_DB", ROOT / "data/zakat.sqlite3"))


@asynccontextmanager
async def lifespan(_app: FastAPI):
    if os.environ.get("ZAKAT_PREWARM") == "1":
        PELLET_POOL.warm_async(count=2)
    try:
        yield
    finally:
        if os.environ.get("ZAKAT_PREWARM") == "1":
            PELLET_POOL.close()


APP = FastAPI(title="Zakat Expert System", version=VERSION, lifespan=lifespan)
APP.mount("/assets", StaticFiles(directory=ROOT / "web/dist/assets", check_dir=False), name="assets")


def identifier(prefix):
    return prefix + "-" + uuid4().hex


def jd(value):
    return json.dumps(value, ensure_ascii=False)


@contextmanager
def database():
    DATABASE.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE, timeout=12)
    connection.row_factory = sqlite3.Row
    try:
        with connection:
            connection.executescript("""
                CREATE TABLE IF NOT EXISTS cases(
                    owner TEXT, id TEXT, revision INTEGER, facts TEXT, PRIMARY KEY(owner,id,revision));
                CREATE TABLE IF NOT EXISTS runs(
                    id TEXT PRIMARY KEY, owner TEXT, case_id TEXT, revision INTEGER, facts TEXT,
                    state TEXT, result TEXT, created TEXT, issue TEXT, scenario TEXT, base_run TEXT);
                CREATE TABLE IF NOT EXISTS requests(
                    owner TEXT, route TEXT, key TEXT, digest TEXT, resource TEXT,
                    PRIMARY KEY(owner,route,key));
                CREATE TABLE IF NOT EXISTS audit(
                    id INTEGER PRIMARY KEY, event TEXT, timestamp TEXT, resource TEXT);
                CREATE TABLE IF NOT EXISTS proposals(
                    id TEXT PRIMARY KEY, kind TEXT, resource TEXT, payload TEXT, created TEXT);
                """)
            ensure_tables(connection)
            yield connection
    finally:
        connection.close()


@APP.middleware("http")
async def session(request: Request, call_next):
    proxy_secret = os.environ.get("MIZAN_PROXY_SECRET", "").strip()
    if proxy_secret and request.url.path.startswith("/v1/") and request.method != "OPTIONS":
        provided = request.headers.get("x-mizan-proxy-secret", "")
        if not hmac.compare_digest(provided, proxy_secret):
            return JSONResponse(status_code=403, content={"detail": "Forbidden"})
    token = request.headers.get("x-zakat-session") or request.cookies.get("zakat_session")
    created = not token or len(token) != 64 or any(c not in "0123456789abcdef" for c in token)
    if created:
        token = secrets.token_hex(32)
    request.state.owner = fingerprint(token)
    response = await call_next(request)
    if created:
        forwarded_proto = request.headers.get("x-forwarded-proto", "").split(",")[0].strip().lower()
        response.set_cookie(
            "zakat_session",
            token,
            httponly=True,
            samesite="strict",
            secure=request.url.scheme == "https" or forwarded_proto == "https",
        )
    if request.url.path.startswith("/v1/"):
        response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


@APP.exception_handler(ContractError)
async def contract_error(request, error):
    conflict = error.code in {"STALE_SCENARIO", "SCENARIO_TARGET", "DATASET_PROFILE_MISMATCH"}
    return JSONResponse(
        status_code=409 if conflict else 422,
        content={
            "error_id": identifier("error"),
            "code": error.code,
            "message": str(error),
            "field_pointers": error.pointers,
            "retryable": False,
            "policies": [v for v in POLICIES.values() if error.code in v["guard_codes"]],
        },
    )


def missing():
    return HTTPException(404, "Data tidak ditemukan.")


def case_row(con, owner, case_id, revision=None):
    row = con.execute(
        """SELECT * FROM cases WHERE owner=? AND id=? AND (? IS NULL OR revision=?)
                         ORDER BY revision DESC LIMIT 1""",
        (owner, case_id, revision, revision),
    ).fetchone()
    if row is None:
        raise missing()
    return row


def run_row(con, owner, run_id):
    row = con.execute("SELECT * FROM runs WHERE owner=? AND id=?", (owner, run_id)).fetchone()
    if row is None:
        raise missing()
    return row


def result_of(row):
    if row["state"] != "SUCCEEDED":
        raise HTTPException(409, row["issue"] or "Hasil belum tersedia.")
    return json.loads(row["result"])


def audit(con, event, resource):
    con.execute("INSERT INTO audit(event,timestamp,resource) VALUES(?,?,?)", (event, stamp(), resource))


def job(row):
    parsed = json.loads(row["result"]) if row["result"] else None
    summary_cats = []
    summary_statuses = []
    assessment_date = None
    if parsed:
        summary_cats = [a.get("category_id") for a in parsed.get("assessments", []) if a.get("category_id")]
        summary_statuses = [a.get("decision_status") for a in parsed.get("assessments", []) if a.get("decision_status")]
        raw_ctx = (parsed.get("audit") or {}).get("raw", {}).get("context") or {}
        if raw_ctx.get("assessment_at"):
            assessment_date = str(raw_ctx["assessment_at"])[:10]
    return {
        "run_id": row["id"],
        "case_id": row["case_id"],
        "case_revision": row["revision"],
        "baseline": row["base_run"],
        "task": parsed.get("audit", {}).get("task") if parsed else None,
        "state": row["state"],
        "created_at": row["created"],
        "issue": row["issue"],
        "categories": summary_cats,
        "statuses": summary_statuses,
        "assessment_date": assessment_date,
        "has_conflict": any(i.get("code") == "CONFLICT" for i in (parsed or {}).get("issues", [])),
        "primary_label": (
            ((parsed or {}).get("audit") or {}).get("submitted_form", {}).get("items", [{}])[0].get("label")
            if (((parsed or {}).get("audit") or {}).get("submitted_form", {}).get("items"))
            else None
        ),
    }


def submit(con, owner, facts, scenario=None, base_run=None):
    run = identifier("run")
    con.execute(
        "INSERT INTO runs VALUES(?,?,?,?,?,'QUEUED',NULL,?,NULL,?,?)",
        (
            run,
            owner,
            facts["case_id"],
            facts["case_revision"],
            jd(facts),
            stamp(),
            jd(scenario) if scenario else None,
            base_run,
        ),
    )
    audit(con, "RUN_QUEUED", run)
    return run


def process(owner, run_id):
    with database() as con:
        if (
            con.execute(
                "UPDATE runs SET state='RUNNING' WHERE owner=? AND id=? AND state='QUEUED'", (owner, run_id)
            ).rowcount
            != 1
        ):
            return
        row = run_row(con, owner, run_id)
    try:
        scenario = json.loads(row["scenario"]) if row["scenario"] else {}
        result = evaluate(json.loads(row["facts"]), run_id=run_id, scenario_id=scenario.get("scenario_id"))
        if row["base_run"]:
            with database() as con:
                before = result_of(run_row(con, owner, row["base_run"]))
            attach_comparison(before, result, scenario["comparison_kind"])
        state, output, issue = "SUCCEEDED", jd(result), None
    except ContractError as err:
        state, output, issue = "FAILED", None, err.code
    except (EngineError, ValueError, HTTPException) as err:
        state, output, issue = (
            "FAILED",
            None,
            "TRACE_INCOMPLETE" if "TRACE_INCOMPLETE" in str(err) else "ENGINE_FAILURE",
        )
    except Exception:
        state, output, issue = "FAILED", None, "ENGINE_FAILURE"
    with database() as con:
        updated = con.execute(
            "UPDATE runs SET state=?,result=?,issue=? WHERE owner=? AND id=?",
            (state, output, issue, owner, run_id),
        ).rowcount
        if updated:
            audit(con, f"RUN_{state}", run_id)


def attach_comparison(before, after, kind):
    after["comparisons"] = compare(before, after, kind)
    from .trace import Trace
    from .kb import PASSAGES

    policy = POLICIES["BP-SCENARIO"]
    record = Trace(
        after["run_id"],
        after["parameter_dataset_ids"][0],
        after["audit"]["raw"]["context"]["jurisdiction_id"],
        after["synthetic"],
    )
    references = record.evidence(policy["citations"])
    after["passages"].extend(
        p for k, p in record.passages.items() if k not in {x["passage_id"] for x in after["passages"]}
    )
    if not any(p["id"] == policy["id"] for p in after["audit"]["policies"]):
        after["audit"]["policies"].append(policy)
    after["audit"]["references"].update({k: PASSAGES[k] for k in policy["passages"]})
    after["audit"]["compared_with"] = {"run_id": before["run_id"], "input_hash": before["input_hash"]}
    for item in after["comparisons"]:
        linked = next(
            a["reasoning_step_ids"]
            for a in after["assessments"]
            if a["assessment_id"] == item["alternative_assessment_id"]
        )
        step_id = f"step-{len(after['reasoning_steps']) + 1}"
        after["reasoning_steps"].append(
            {
                "step_id": step_id,
                "kind": "SCENARIO_COMPARISON",
                "execution_state": "EXECUTED",
                "rule_ids": ["BP-SCENARIO"],
                "axiom_ids": [],
                "input_fact_pointers": [],
                "input_step_ids": linked,
                "output_statement": f"Perbandingan {before['run_id']} → {after['run_id']}. {item['change_summary']}",
                "parameter_ids": [],
                "source_passage_ids": references,
                "evidence_basis": "INSTRUMENTED_OPERATION",
                "engine_evidence_ref": None,
                "witness": None,
            }
        )
        item["reasoning_step_ids"] = [step_id]
        item["evidence"] = {
            "decision_id": item["comparison_id"], "task": "T4",
            "policy": policy["id"], "version": policy["version"], "source_passage_ids": references,
            "depends_on": [{"run_id": r["run_id"], "assessment_id": item[key + "_assessment_id"]}
                           for r, key in ((before, "baseline"), (after, "alternative"))],
            "comparable": item["comparable"], "delta": item["delta"], "reason_codes": item["reason_codes"],
        }
    from .contracts import schema_validate

    schema_validate("result", after)


def reuse(con, owner, route, key, digest):
    if key is None:
        return None
    if not 1 <= len(key) <= 200:
        raise HTTPException(422, "Idempotency-Key tidak valid.")
    row = con.execute(
        "SELECT * FROM requests WHERE owner=? AND route=? AND key=?", (owner, route, key)
    ).fetchone()
    if not row:
        return None
    if row["digest"] != digest:
        raise HTTPException(409, "Idempotency-Key telah dipakai untuk input berbeda.")
    return row["resource"]


def save_key(con, owner, route, key, digest, resource):
    if key is not None:
        con.execute("INSERT INTO requests VALUES(?,?,?,?,?)", (owner, route, key, digest, resource))


@APP.get("/")
def index():
    return FileResponse(ROOT / "web/dist/index.html", media_type="text/html")


@APP.get("/v1/health")
def health():
    return {
        "service": "zakat-kbr",
        "version": VERSION,
        "sha256": HASH,
        "engine": "Pellet",
        "profile": PROFILE,
        "engine_built": (ROOT / "engine/build/Worker.class").exists(),
    }


@APP.get("/v1/contracts/case")
def contract():
    return INPUT


@APP.get("/v1/profiles")
def profiles():
    return [
        {"profile_id": PROFILE, "label": "Standar Utama Indonesia 2026 (SK 15/2026 & PMA 52/2014)", "review": "ACADEMIC", "dataset": DATASET},
        {"profile_id": LIV_BAZNAS_PROFILE, "label": "Peternakan Indonesia BAZNAS & Hadis 30/40 (Sapi, Kerbau, Domba aktif)", "review": "ACADEMIC", "dataset": DATASET},
        {"profile_id": HIST_2025_PROFILE, "label": "Historis Penghasilan 2025 (SK 13/2025)", "review": "HISTORICAL", "dataset": DATASET},
        {"profile_id": FIT_ALT_PROFILE, "label": "Alternatif Fitrah Fatwa MUI 65/2022", "review": "CONDITIONAL", "dataset": DATASET},
    ]


@APP.get("/v1/prices/current")
def prices_current(at: str | None = None, region_code: str | None = None):
    assess_day = None
    if at:
        clean = at.strip().replace("-", "")
        if len(clean) == 8 and clean.isdigit():
            assess_day = int(clean)
        else:
            raise HTTPException(422, "Format tanggal parameter at harus YYYY-MM-DD atau YYYYMMDD.")
    if region_code and not normalize_region_code(region_code):
        raise HTTPException(422, "Kode wilayah tidak dikenal di daftar provinsi Mizan.")
    return current_catalog(assess_day=assess_day, region_code=region_code)


@APP.get("/v1/methods")
def methods():
    return METHODS


@APP.get("/v1/parameters")
def parameters():
    return list(PARAMETERS.values())


@APP.get("/v1/sources/{key}")
def source(key: str):
    if key not in SOURCES:
        raise missing()
    return SOURCES[key]


@APP.get("/v1/rules/{key}")
def rule(key: str):
    record = RULES.get(key) or POLICIES.get(key)
    if record is None:
        raise missing()
    return record


@APP.get("/v1/examples/{name}")
def example(name: str):
    if name not in {
        "panen",
        "fitrah",
        "penghasilan",
        "logam",
        "uang",
        "niaga",
        "ternak",
        "ikan",
        "tambang",
        "industri",
        "rikaz",
    }:
        raise missing()
    return json.loads((ROOT / "evaluation/fixtures" / (name + ".json")).read_text())


@APP.post("/v1/cases", status_code=201)
def create_case(request: Request, facts: dict):
    owner, case_id = request.state.owner, identifier("case")
    validate_case(facts)
    facts = facts | {"case_id": case_id, "case_revision": 1}
    with database() as con:
        con.execute("INSERT INTO cases VALUES(?,?,?,?)", (owner, case_id, 1, jd(facts)))
    return JSONResponse(
        status_code=201, content={"case_id": case_id, "case_revision": 1}, headers={"ETag": '"1"'}
    )


@APP.get("/v1/cases")
def cases(request: Request):
    with database() as con:
        rows = con.execute(
            "SELECT id,max(revision) AS revision FROM cases WHERE owner=? GROUP BY id", (request.state.owner,)
        ).fetchall()
    return [{"case_id": r["id"], "case_revision": r["revision"]} for r in rows]


@APP.get("/v1/cases/{case_id}")
def get_case(request: Request, case_id: str):
    with database() as con:
        row = case_row(con, request.state.owner, case_id)
        return JSONResponse(content=json.loads(row["facts"]), headers={"ETag": f'"{row["revision"]}"'})


@APP.put("/v1/cases/{case_id}")
def update_case(request: Request, case_id: str, facts: dict, if_match: str | None = Header(default=None)):
    if if_match is None:
        raise HTTPException(428, "If-Match wajib untuk perubahan revisi.")
    validate_case(facts)
    owner = request.state.owner
    with database() as con:
        con.execute("BEGIN IMMEDIATE")
        row = case_row(con, owner, case_id)
        if if_match != f'"{row["revision"]}"':
            raise HTTPException(412, "Revisi telah berubah.")
        revision = row["revision"] + 1
        facts = facts | {"case_id": case_id, "case_revision": revision}
        con.execute("INSERT INTO cases VALUES(?,?,?,?)", (owner, case_id, revision, jd(facts)))
    return JSONResponse(
        content={"case_id": case_id, "case_revision": revision}, headers={"ETag": f'"{revision}"'}
    )


@APP.post("/v1/cases/{case_id}/validate")
def validate_saved(request: Request, case_id: str):
    with database() as con:
        facts = json.loads(case_row(con, request.state.owner, case_id)["facts"])
    validate_case(facts)
    return {"schema_valid": True, "phase": "RAW_FACTS"}


@APP.delete("/v1/cases/{case_id}", status_code=204)
def delete_case(request: Request, case_id: str):
    owner = request.state.owner
    with database() as con:
        con.execute("BEGIN IMMEDIATE")
        case_row(con, owner, case_id)
        con.execute(
            "DELETE FROM requests WHERE owner=? AND resource IN (SELECT id FROM runs WHERE owner=? AND case_id=?)",
            (owner, owner, case_id),
        )
        review_table(con)
        con.execute(
            "DELETE FROM reviews WHERE resource IN (SELECT id FROM runs WHERE owner=? AND case_id=?)",
            (owner, case_id),
        )
        con.execute(
            "UPDATE runs SET base_run=NULL WHERE owner=? AND base_run IN (SELECT id FROM runs WHERE owner=? AND case_id=?)",
            (owner, owner, case_id),
        )
        con.execute("DELETE FROM runs WHERE owner=? AND case_id=?", (owner, case_id))
        con.execute("DELETE FROM cases WHERE owner=? AND id=?", (owner, case_id))


@APP.post("/v1/runs", status_code=202)
def start(
    request: Request,
    background: BackgroundTasks,
    payload: dict,
    idempotency_key: str | None = Header(default=None),
):
    if (
        set(payload) != {"case_id", "case_revision"}
        or not isinstance(payload["case_id"], str)
        or type(payload["case_revision"]) is not int
    ):
        raise HTTPException(422, "Kirim case_id dan case_revision.")
    owner, digest = request.state.owner, fingerprint(payload)
    with database() as con:
        con.execute("BEGIN IMMEDIATE")
        old = reuse(con, owner, "run", idempotency_key, digest)
        if old:
            return job(run_row(con, owner, old))
        facts = json.loads(case_row(con, owner, payload["case_id"], payload["case_revision"])["facts"])
        run_id = submit(con, owner, facts)
        save_key(con, owner, "run", idempotency_key, digest, run_id)
        response = job(run_row(con, owner, run_id))
    background.add_task(process, owner, run_id)
    return response


@APP.get("/v1/runs")
def history(request: Request, limit: int = 50, offset: int = 0):
    safe_limit = max(1, min(200, int(limit)))
    safe_offset = max(0, int(offset))
    with database() as con:
        rows = con.execute(
            "SELECT * FROM runs WHERE owner=? ORDER BY created DESC LIMIT ? OFFSET ?",
            (request.state.owner, safe_limit, safe_offset),
        ).fetchall()
    return [job(r) for r in rows]


@APP.get("/v1/runs/{run_id}")
def get_run(request: Request, run_id: str):
    with database() as con:
        return job(run_row(con, request.state.owner, run_id))


@APP.get("/v1/runs/{run_id}/result")
def get_result(request: Request, run_id: str):
    with database() as con:
        return result_of(run_row(con, request.state.owner, run_id))


@APP.get("/v1/runs/{run_id}/explanation")
def explanation(request: Request, run_id: str):
    result = get_result(request, run_id)
    return {
        key: result[key]
        for key in ("run_id", "assessments", "reasoning_steps", "passages", "parameters", "issues")
    }


@APP.get("/v1/runs/{run_id}/export")
def export(request: Request, run_id: str):
    return JSONResponse(
        get_result(request, run_id), headers={"Content-Disposition": f'attachment; filename="{run_id}.json"'}
    )


@APP.post("/v1/scenarios", status_code=201)
def scenario(
    request: Request,
    background: BackgroundTasks,
    payload: dict,
    idempotency_key: str | None = Header(default=None),
):
    from .contracts import schema_validate

    schema_validate("scenario", payload)
    owner, digest = request.state.owner, fingerprint(payload)
    with database() as con:
        con.execute("BEGIN IMMEDIATE")
        old = reuse(con, owner, "scenario", idempotency_key, digest)
        if old:
            return job(run_row(con, owner, old))
        baseline = run_row(con, owner, payload["baseline_run_id"])
        result_of(baseline)
        alternative = scenario_case(json.loads(baseline["facts"]), payload)
        run_id = submit(con, owner, alternative, payload, baseline["id"])
        save_key(con, owner, "scenario", idempotency_key, digest, run_id)
        response = job(run_row(con, owner, run_id))
    background.add_task(process, owner, run_id)
    return response


@APP.post("/v1/comparisons")
def comparisons(request: Request, payload: dict):
    if set(payload) != {"baseline_run_id", "alternative_run_id"} or not all(
        isinstance(x, str) for x in payload.values()
    ):
        raise HTTPException(422, "Kirim dua ID eksekusi.")
    with database() as con:
        results = [
            result_of(run_row(con, request.state.owner, payload[k]))
            for k in ("baseline_run_id", "alternative_run_id")
        ]
    return compare(*results)


def require_admin(authorization):
    token = os.environ.get("ZAKAT_ADMIN_TOKEN")
    if not token or not authorization or not hmac.compare_digest("Bearer " + token, authorization):
        raise HTTPException(401, "Token operator diperlukan.")


@APP.get("/v1/operator/audit")
def operator_audit(authorization: str | None = Header(default=None)):
    require_admin(authorization)
    with database() as con:
        return {
            "events": [dict(r) for r in con.execute("SELECT * FROM audit ORDER BY id DESC LIMIT 100")],
            "proposals": [
                dict(r)
                for r in con.execute(
                    "SELECT id,kind,resource,created FROM proposals ORDER BY created DESC LIMIT 100"
                )
            ],
        }


@APP.post("/v1/operator/proposals", status_code=201)
def operator_proposal(payload: dict, authorization: str | None = Header(default=None)):
    require_admin(authorization)
    if set(payload) != {"kind", "resource", "reason", "source_id", "locator", "proposed_value"}:
        raise HTTPException(422, "Lengkapi perubahan, alasan, dan locator sumber.")
    if (
        not all(isinstance(v, str) and 0 < len(v) <= 1000 for v in payload.values())
        or payload["source_id"] not in SOURCES
    ):
        raise HTTPException(422, "Proposal memerlukan referensi di registry.")
    registry = {"parameter": PARAMETERS, "policy": METHODS["categories"]}.get(payload["kind"], {})
    if payload["resource"] not in registry:
        raise HTTPException(422, "Parameter atau kategori policy tidak dikenal.")
    key = identifier("proposal")
    with database() as con:
        con.execute(
            "INSERT INTO proposals VALUES(?,?,?,?,?)",
            (key, payload["kind"], payload["resource"], jd(payload), stamp()),
        )
        audit(con, "PROPOSAL_CREATED", key)
    return {"proposal_id": key, "state": "DRAFT_REVIEW"}


@APP.get("/v1/runs/{run_id}/graph")
def export_graph(request: Request, run_id: str):
    from fastapi.responses import PlainTextResponse
    from .graph import graph_for

    result = get_result(request, run_id)
    return PlainTextResponse(graph_for(result).serialize(format="turtle"), media_type="text/turtle")


@APP.get("/v1/runs/{run_id}/evidence")
def graph_evidence(request: Request, run_id: str):
    from .graph import source_rows

    return source_rows(get_result(request, run_id))


from .service import catalog, execute_task, HASH
from .kb import sources_for, PASSAGES
from fastapi.middleware.cors import CORSMiddleware
from .engine import INTEGRATED

origins = os.environ.get("ZAKAT_ORIGINS", "https://zakat-ahaf-132.ahaf-co-6219.chatgpt.site").split(",")
APP.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["GET", "POST", "DELETE", "PUT"],
    allow_headers=["Authorization", "Content-Type", "X-Zakat-Session", "Idempotency-Key", "If-Match"],
)


@APP.exception_handler(EngineError)
async def engine_error(request, err):
    return JSONResponse(
        status_code=503,
        content={
            "execution_status": "FAILED",
            "code": "TRACE_INCOMPLETE",
            "message": "Pellet tidak dapat memberikan bukti lengkap. Hasil ditahan.",
        },
    )


@APP.get("/v1/knowledge")
def knowledge():
    return catalog()


@APP.get("/v1/knowledge/ontology")
def download_owl():
    return FileResponse(INTEGRATED, filename=INTEGRATED.name)


@APP.get("/v1/knowledge/{key}/sources")
def sparql(key: str):
    if key not in RULES and key not in POLICIES and key not in catalog()["parametersToPassages"]:
        raise missing()
    return [{str(k): str(v) for k, v in x.items()} for x in sources_for(key)]


def save_evaluated(con, owner, result, base=None):
    facts = result["audit"]["raw"]
    case_id = identifier("case")
    # Preserve the submitted ID in the immutable trace. Use a separate, unique storage key.
    con.execute("INSERT INTO cases VALUES (?,?,?,?)", (owner, case_id, result["case_revision"], jd(facts)))
    con.execute(
        "INSERT INTO runs VALUES(?,?,?,?,?,'SUCCEEDED',?,?,NULL,NULL,?)",
        (result["run_id"], owner, case_id, result["case_revision"], jd(facts), jd(result), stamp(), base),
    )
    audit(con, "RUN_SUCCEEDED", result["run_id"])


@APP.post("/v1/tasks/{task}")
def tasks(task: str, payload: dict, request: Request):
    result = execute_task(task, payload)
    with database() as con:
        if "baseline" in result:
            save_evaluated(con, request.state.owner, result["baseline"])
            save_evaluated(con, request.state.owner, result["alternative"], result["baseline"]["run_id"])
        else:
            save_evaluated(con, request.state.owner, result)
    return result


def review_table(con):
    con.execute(
        "CREATE TABLE IF NOT EXISTS reviews(resource TEXT PRIMARY KEY,state TEXT,note TEXT,created TEXT)"
    )


@APP.get("/v1/operator/queue")
def operator_queue(authorization: str | None = Header(default=None)):
    require_admin(authorization)
    with database() as con:
        review_table(con)
        rows = []
        for row in con.execute(
            "SELECT id,created,result FROM runs WHERE state='SUCCEEDED' ORDER BY created DESC LIMIT 200"
        ):
            result = result_of(dict(row, state="SUCCEEDED"))
            if not result["issues"]:
                continue
            r = con.execute("SELECT * FROM reviews WHERE resource=?", (row["id"],)).fetchone()
            rows.append(
                dict(
                    id=row["id"],
                    created=row["created"],
                    issues=result["issues"],
                    assessments=result["assessments"],
                    review=dict(r) if r else None,
                )
            )
        proposals = [
            dict(r)
            for r in con.execute(
                "SELECT proposals.*, reviews.state,reviews.note FROM proposals LEFT JOIN reviews ON reviews.resource=proposals.id ORDER BY proposals.created DESC LIMIT 100"
            )
        ]
        return dict(queue=rows, proposals=proposals)


@APP.post("/v1/operator/review")
def review(payload: dict, authorization: str | None = Header(default=None)):
    require_admin(authorization)
    if (
        set(payload) != {"resource", "state", "note"}
        or not all(isinstance(x, str) and 0 < len(x.strip()) <= 1200 for x in payload.values())
        or payload["state"] not in ("REVIEWED", "NEEDS_FACTS", "ESCALATED")
    ):
        raise HTTPException(422, "Pilih status dan tulis catatan penelaahan.")
    with database() as con:
        review_table(con)
        key = payload["resource"]
        if not con.execute(
            "SELECT id FROM runs WHERE id=? UNION SELECT id FROM proposals WHERE id=?", (key, key)
        ).fetchone():
            raise missing()
        con.execute(
            "INSERT OR REPLACE INTO reviews VALUES (?,?,?,?)",
            (key, payload["state"], payload["note"], stamp()),
        )
        audit(con, payload["state"], key)
    return payload


@APP.post("/v1/operator/prices", status_code=201)
def operator_post_price(payload: dict, authorization: str | None = Header(default=None)):
    from decimal import Decimal, InvalidOperation

    require_admin(authorization)
    if not isinstance(payload, dict):
        raise HTTPException(422, "Payload harga komoditas harus berupa objek JSON.")
    commodity = payload.get("commodity")
    if commodity not in COMMODITY_UNITS:
        raise HTTPException(422, f"Komoditas tidak didukung: {commodity}.")
    unit = payload.get("unit") or COMMODITY_UNITS[commodity]
    if unit != COMMODITY_UNITS[commodity]:
        raise HTTPException(422, f"Satuan untuk {commodity} harus {COMMODITY_UNITS[commodity]}.")
    reg = normalize_region_code(payload.get("region_code") or "ID-NASIONAL")
    if not reg or reg not in REGION_BY_CODE:
        raise HTTPException(422, "Kode wilayah tidak valid.")
    role = payload.get("price_role") or "SPOT_NISAB"
    if role not in {"SPOT_NISAB", "BUYBACK_VALUATION"}:
        raise HTTPException(422, "price_role harus SPOT_NISAB atau BUYBACK_VALUATION.")
    try:
        val = Decimal(str(payload.get("value_idr", "")))
        vfrom = int(payload["valid_from_int"])
        vuntil = int(payload["valid_until_int"])
    except (KeyError, TypeError, ValueError, InvalidOperation):
        raise HTTPException(422, "Nilai harga dan masa berlaku YYYYMMDD harus valid.")
    if val <= 0 or vfrom >= vuntil:
        raise HTTPException(422, "Harga harus positif dan tanggal berlaku awal harus sebelum tanggal kedaluwarsa.")
    src_name = (payload.get("source_name") or "").strip()
    if not src_name or len(src_name) > 300:
        raise HTTPException(422, "Nama sumber rujukan harga wajib diisi (maksimal 300 karakter).")
    with database() as con:
        row = record_price(
            con,
            {
                "commodity": commodity,
                "unit": unit,
                "region_code": reg,
                "value_idr": str(val),
                "price_role": role,
                "valid_from_int": vfrom,
                "valid_until_int": vuntil,
                "source_name": src_name,
                "source_url": payload.get("source_url"),
            },
        )
        audit(con, "PRICE_RECORDED", row["id"])
    return row


@APP.post("/v1/operator/fitrah-tariffs", status_code=201)
def operator_post_fitrah_tariff(payload: dict, authorization: str | None = Header(default=None)):
    from decimal import Decimal, InvalidOperation

    require_admin(authorization)
    if not isinstance(payload, dict):
        raise HTTPException(422, "Payload tarif fitrah harus berupa objek JSON.")
    reg = normalize_region_code(payload.get("region_code"))
    if not reg or reg not in REGION_BY_CODE:
        raise HTTPException(422, "Kode wilayah provinsi/nasional (mis. ID-32) wajib valid.")
    label = (payload.get("label") or "").strip()
    src_name = (payload.get("source_name") or "").strip()
    if not label or not src_name:
        raise HTTPException(422, "Label tarif dan nama SK/sumber wajib diisi.")
    try:
        cash_val = Decimal(str(payload.get("cash_per_person_idr", "")))
        rice_val = Decimal(str(payload.get("rice_price_per_kg_idr", "")))
        yr = int(payload.get("year_hijri") or 1447)
    except (TypeError, ValueError, InvalidOperation):
        raise HTTPException(422, "Nominal tarif, harga beras, dan tahun Hijriah harus berupa angka valid.")
    if cash_val <= 0 or rice_val <= 0:
        raise HTTPException(422, "Nominal tarif dan harga beras harus lebih dari nol.")
    staple = payload.get("staple_commodity") or "CommodityRiceMedium"
    if staple not in {"CommodityRiceMedium", "CommodityRicePremium"}:
        raise HTTPException(422, "Komoditas pokok fitrah harus CommodityRiceMedium atau CommodityRicePremium.")
    with database() as con:
        row = record_fitrah_tariff(
            con,
            {
                "region_code": reg,
                "label": label,
                "cash_per_person_idr": str(cash_val),
                "rice_price_per_kg_idr": str(rice_val),
                "staple_commodity": staple,
                "year_hijri": yr,
                "source_name": src_name,
                "source_url": payload.get("source_url"),
                "enabled": bool(payload.get("enabled", True)),
            },
        )
        audit(con, "FITRAH_TARIFF_RECORDED", row["id"])
    return row


@APP.get("/{artifact}.json")
def artifact(artifact: str):
    if artifact not in ("examples", "T1", "T2", "T3", "T4", "incomplete", "conflict", "knowledge"):
        raise missing()
    return FileResponse(ROOT / "web/dist" / (artifact + ".json"))
