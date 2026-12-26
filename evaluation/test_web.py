"""Build artifact and API parity checks. No UI side calculation permitted."""

from .test_guided import samples
from fastapi.testclient import TestClient
from zakat.api import APP
from zakat.kb import HASH, RULES, POLICIES, PARAMETERS, LIVESTOCK
from zakat.service import catalog
from pathlib import Path
from hashlib import sha256
import json


def run():
    dist = Path("web/dist")
    assert json.loads((dist / "knowledge.json").read_text()) == json.loads(json.dumps(catalog()))
    assert sha256((dist / "zakat-integrated.owl").read_bytes()).hexdigest() == HASH
    assert set(json.loads((dist / "examples.json").read_text())) == set(samples) - {"SHARE"}
    with TestClient(APP) as c:
        for asset in [
            "",
            "assets/app.js",
            "assets/style.css",
            "assets/landscape.png",
            "assets/mark.svg",
            "examples.json",
            "v1/health",
        ]:
            assert c.get("/" + asset).status_code == 200, asset
        for key in ("T1", "T2", "T3", "T4", "conflict", "incomplete"):
            assert (
                c.get("/" + key + ".json").json()
                == json.loads(Path("evaluation/acceptance/" + key + ".json").read_text())["result"]
            )
        assert c.get("/v1/knowledge/LB01/sources").json()
        assert c.get("/v1/knowledge/ontology").content == (dist / "zakat-integrated.owl").read_bytes()
        assert c.get(
            "/v1/health", headers={"origin": "https://zakat-ahaf-132.ahaf-co-6219.chatgpt.site"}
        ).headers.get("access-control-allow-origin")
    assert all(
        catalog()["parametersToPassages"][k] for k in [*PARAMETERS, *[b["band_id"] for b in LIVESTOCK]]
    )
    print("PASS web assets, evidence parity, catalog, CORS")
    Path("evaluation/parity.json").write_text(
        json.dumps(
            dict(
                status="PASS",
                ontology_sha256=HASH,
                web_api_same_snapshot=True,
                replayed_api_examples=6,
                module_count=len(catalog()["modules"]),
                swrl=len(RULES),
                policies=len(POLICIES),
                parameters=len(PARAMETERS),
                livestock_bands=len(LIVESTOCK),
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    run()
