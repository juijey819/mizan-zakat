"""Sync campus Quick Tunnel URL to Vercel Global Config or Project Env + Redeploy."""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request


def _request(url: str, token: str, method: str = "GET", payload: dict | None = None):
    headers = {"Authorization": f"Bearer {token}"}
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return resp.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        try:
            body = json.loads(raw) if raw else {}
        except ValueError:
            body = {"raw": raw}
        return exc.code, body


def _team_suffix(team_id: str) -> str:
    return f"?teamId={urllib.parse.quote(team_id)}" if team_id else ""


def _repo_commit_sha(repo_dir: Path) -> str:
    try:
        out = subprocess.run(
            ["git", "-C", str(repo_dir), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
            timeout=5,
        )
        return out.stdout.strip()
    except Exception:
        return ""


def sync_backend_url(
    backend_url: str,
    *,
    env: dict[str, str] | None = None,
    repo_dir: Path | None = None,
    request_fn=_request,
    sleep_fn=time.sleep,
) -> tuple[bool, str]:
    cfg = env if env is not None else os.environ
    token = (cfg.get("VERCEL_TOKEN") or "").strip()
    edge_id = (cfg.get("VERCEL_EDGE_CONFIG_ID") or "").strip()
    project_id = (cfg.get("VERCEL_PROJECT_ID") or "").strip()
    project_name = (cfg.get("VERCEL_PROJECT_NAME") or "mizan-zakat").strip()
    team_id = (cfg.get("VERCEL_TEAM_ID") or "").strip()
    config_key = (cfg.get("GLOBAL_CONFIG_BACKEND_KEY") or "mizan_backend_url").strip()
    api_base = (cfg.get("VERCEL_API_BASE") or "https://api.vercel.com").rstrip("/")
    root = repo_dir or Path(__file__).resolve().parents[1]

    if not token:
        return True, f"SKIP_SYNC VERCEL_TOKEN belum diisi. URL={backend_url}"

    # 1. Preferred zero-redeploy path: update Vercel Global Config if token permits.
    if edge_id:
        gc_url = f"{api_base}/v1/edge-config/{urllib.parse.quote(edge_id)}/items{_team_suffix(team_id)}"
        payload = {"items": [{"operation": "upsert", "key": config_key, "value": backend_url}]}
        last_code, last_body = 0, {}
        for attempt in range(3):
            last_code, last_body = request_fn(gc_url, token, "PATCH", payload)
            if last_code in (200, 201):
                return True, f"SYNC_OK global-config {edge_id} -> {config_key}={backend_url}"
            if last_code in (401, 403, 404):
                break
            if attempt < 2:
                sleep_fn(2)
        if not project_id:
            return False, f"SYNC_ERR global-config code={last_code} body={json.dumps(last_body)[:240]}"

    # 2. Fallback for project-scoped tokens (vcp_*): upsert BACKEND_URL + trigger production deploy.
    if not project_id:
        return True, f"SKIP_SYNC VERCEL_EDGE_CONFIG_ID dan VERCEL_PROJECT_ID belum diisi. URL={backend_url}"

    team_q = f"&teamId={urllib.parse.quote(team_id)}" if team_id else ""
    env_url = f"{api_base}/v10/projects/{urllib.parse.quote(project_id)}/env?upsert=true{team_q}"
    env_payload = {
        "key": "BACKEND_URL",
        "value": backend_url,
        "type": "plain",
        "target": ["production", "preview", "development"],
    }
    code, body = request_fn(env_url, token, "POST", env_payload)
    if code not in (200, 201):
        return False, f"SYNC_ERR project-env code={code} body={json.dumps(body)[:240]}"

    # Resolve latest deployed commit metadata so redeploy never rolls back Vercel code.
    list_url = f"{api_base}/v6/deployments?projectId={urllib.parse.quote(project_id)}&target=production&state=READY&limit=1{team_q}"
    lcode, lbody = request_fn(list_url, token, "GET", None)
    meta = {}
    if lcode == 200 and isinstance(lbody.get("deployments"), list) and lbody["deployments"]:
        meta = lbody["deployments"][0].get("meta") or {}

    org = (cfg.get("VERCEL_GIT_ORG") or meta.get("githubOrg") or "juijey819").strip()
    repo = (cfg.get("VERCEL_GIT_REPO") or meta.get("githubRepo") or "mizan-zakat").strip()
    ref = (cfg.get("VERCEL_GIT_REF") or meta.get("githubCommitRef") or "main").strip()
    sha = (meta.get("githubCommitSha") or _repo_commit_sha(root)).strip()

    git_source = {"type": "github", "org": org, "repo": repo, "ref": ref}
    if sha:
        git_source["sha"] = sha

    dep_url = f"{api_base}/v13/deployments?forceNew=1{team_q}"
    dep_payload = {
        "name": project_name,
        "project": project_id,
        "target": "production",
        "gitSource": git_source,
    }
    dcode, dbody = request_fn(dep_url, token, "POST", dep_payload)
    if dcode not in (200, 201):
        return False, f"SYNC_ERR redeploy code={dcode} body={json.dumps(dbody)[:240]}"

    return True, f"SYNC_OK project-env -> BACKEND_URL={backend_url} deploy={dbody.get('id', '')}"


if __name__ == "__main__":
    if len(sys.argv) < 2 or not sys.argv[1].strip():
        print("Usage: python -m scripts.sync_vercel <backend_url>", file=sys.stderr)
        sys.exit(2)
    ok, msg = sync_backend_url(sys.argv[1].strip())
    print(msg, flush=True)
    sys.exit(0 if ok else 1)
