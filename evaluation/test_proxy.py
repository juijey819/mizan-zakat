"""Checks for optional MIZAN_PROXY_SECRET and X-Forwarded-Proto cookie behavior."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi.testclient import TestClient

from zakat import api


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

    print("PASS proxy secret guard & forwarded-proto cookie")


if __name__ == "__main__":
    run()
