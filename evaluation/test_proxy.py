"""Checks for optional MIZAN_PROXY_SECRET and X-Forwarded-Proto cookie behavior."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi.testclient import TestClient

from zakat import api
from scripts.sync_vercel import sync_backend_url


def test_sync_vercel():
    calls = []

    def fake_global_ok(url, token, method="GET", payload=None):
        calls.append((method, url, payload))
        return 200, {}

    ok, msg = sync_backend_url(
        "https://abc.trycloudflare.com",
        env={
            "VERCEL_TOKEN": "tok",
            "VERCEL_EDGE_CONFIG_ID": "ecfg_1",
            "VERCEL_PROJECT_ID": "prj_1",
            "VERCEL_TEAM_ID": "team_1",
        },
        request_fn=fake_global_ok,
        sleep_fn=lambda _: None,
    )
    assert ok and "SYNC_OK global-config" in msg and len(calls) == 1
    assert calls[0][0] == "PATCH" and "ecfg_1/items" in calls[0][1]

    # Fallback when vcp_* project-scoped token lacks Global Config write permission (403)
    calls.clear()

    def fake_project_fallback(url, token, method="GET", payload=None):
        calls.append((method, url, payload))
        if "/v1/edge-config/" in url:
            return 403, {"error": {"code": "forbidden"}}
        if "/v10/projects/" in url:
            return 200, {"key": "BACKEND_URL"}
        if "/v6/deployments" in url:
            return 200, {
                "deployments": [
                    {
                        "meta": {
                            "githubOrg": "juijey819",
                            "githubRepo": "mizan-zakat",
                            "githubCommitRef": "main",
                            "githubCommitSha": "deadbeef",
                        }
                    }
                ]
            }
        if "/v13/deployments" in url:
            return 201, {"id": "dpl_new123"}
        raise AssertionError(url)

    ok2, msg2 = sync_backend_url(
        "https://xyz.trycloudflare.com",
        env={
            "VERCEL_TOKEN": "vcp_proj",
            "VERCEL_EDGE_CONFIG_ID": "ecfg_1",
            "VERCEL_PROJECT_ID": "prj_1",
            "VERCEL_PROJECT_NAME": "mizan-zakat",
            "VERCEL_TEAM_ID": "team_1",
        },
        request_fn=fake_project_fallback,
        sleep_fn=lambda _: None,
    )
    assert ok2 and "SYNC_OK project-env" in msg2 and "dpl_new123" in msg2
    assert calls[1][2]["value"] == "https://xyz.trycloudflare.com"
    assert calls[3][2]["gitSource"]["sha"] == "deadbeef"


def run():
    old_db = api.DATABASE
    old_secret = os.environ.get("MIZAN_PROXY_SECRET")
    try:
        with TemporaryDirectory() as root:
            api.DATABASE = Path(root) / "proxy.sqlite3"
            os.environ["MIZAN_PROXY_SECRET"] = "secret-kampus-123"
            with TestClient(api.APP) as c:
                # 1. Missing or wrong proxy secret must be rejected on /v1/*
                assert c.get("/v1/health").status_code == 403
                assert c.get("/v1/health", headers={"X-Mizan-Proxy-Secret": "wrong"}).status_code == 403

                # 2. Valid secret passes on first session creation and sets Secure cookie for HTTPS proxy
                ok = c.get(
                    "/v1/health",
                    headers={
                        "X-Mizan-Proxy-Secret": "secret-kampus-123",
                        "X-Forwarded-Proto": "https",
                    },
                )
                assert ok.status_code == 200
                assert ok.json()["engine"] == "Pellet"
                set_cookie = ok.headers.get("set-cookie", "").lower()
                assert "zakat_session=" in set_cookie and "secure" in set_cookie

                # 3. Root static UI remains accessible without proxy secret
                assert c.get("/").status_code == 200

            # 4. When MIZAN_PROXY_SECRET is unset, /v1/* stays open for local usage
            os.environ.pop("MIZAN_PROXY_SECRET", None)
            with TestClient(api.APP) as c:
                assert c.get("/v1/health").status_code == 200
    finally:
        api.DATABASE = old_db
        if old_secret is None:
            os.environ.pop("MIZAN_PROXY_SECRET", None)
        else:
            os.environ["MIZAN_PROXY_SECRET"] = old_secret

    test_sync_vercel()
    print("PASS proxy secret guard, forwarded-proto cookie, & vercel sync")


if __name__ == "__main__":
    run()
