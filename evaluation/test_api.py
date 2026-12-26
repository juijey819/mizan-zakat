from .test_guided import sample
from zakat import api
from zakat.service import catalog
from fastapi.testclient import TestClient
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
import json, os


def run():
    old = api.DATABASE
    os.environ["ZAKAT_ADMIN_TOKEN"] = "test-only"
    headers = {"Authorization": "Bearer test-only"}
    evidence = Path("evaluation/acceptance")
    evidence.mkdir(exist_ok=True)
    report = []
    with TemporaryDirectory() as root, TestClient(api.APP) as c, TestClient(api.APP) as stranger:
        api.DATABASE = Path(root) / "cases.sqlite3"

        def task(key, task, body):
            res = c.post("/v1/tasks/" + task, json=body)
            if res.status_code != 200:
                raise AssertionError(res.text[:450])
            data = res.json()
            (evidence / (key + ".json")).write_text(
                json.dumps({"input": body, "result": data}, indent=2, ensure_ascii=False)
            )
            for run in [data["baseline"], data["alternative"]] if "alternative" in data else [data]:
                assert all(
                    x["rules"] == 55 and x["consistent"] and x["engine"] == "Pellet"
                    for x in run["audit"]["pellet"]
                )
                assert (
                    run["audit"]["pellet"]
                    and run["audit"]["normalized"]
                    and run["reasoning_steps"]
                    and run["passages"]
                )
                assert run["audit"]["task"] == task
                assert stranger.get("/v1/runs/" + run["run_id"] + "/result").status_code == 404
            print(key, "executed", flush=True)
            report.append(key)
            return data

        agr = sample("AGR")
        for k in ["T1", "T2", "T3"]:
            r = task(k, k, dict(guided=agr))
            assert r["classifications"][0]["selected_category_id"] == "agriculture"
            if k == "T1":
                assert not r["assessments"]
            else:
                a = r["assessments"][0]
                assert a["status"] == "ESTABLISHED"
                if k == "T2":
                    assert not a["calculations"]
                else:
                    assert a["calculations"][0]["raw_result"]["value"] == "65.3"
        two = deepcopy(agr)
        two["items"].append(deepcopy(sample("MET")["items"][0]))
        alt = deepcopy(two)
        alt["items"][0]["amount"] = "652"
        r = task("T4", "T4", dict(guided=two, alternative=alt))
        assert len(r["comparisons"]) == 2 and any(
            x["delta"] and x["delta"]["value"] == "-65.3" for x in r["comparisons"]
        )
        assert (
            r["alternative"]["contexts"][0]["assessment_context_id"]
            != r["baseline"]["contexts"][0]["assessment_context_id"]
        )
        missing = deepcopy(agr)
        missing["items"][0]["amount"] = ""
        r = task("incomplete", "T3", dict(guided=missing))
        assert r["assessments"][0]["status"] == "UNKNOWN" and not r["assessments"][0]["calculations"]
        conflict = deepcopy(r["audit"]["raw"])
        conflict["harvests"].append(deepcopy(conflict["harvests"][0]))
        conflict["harvests"][1]["quantity"]["value"] = "770"
        r = task("conflict", "T3", dict(input=conflict))
        assert any(x["code"] == "CONFLICT" for x in r["issues"]) and not r["assessments"]
        assert c.post("/v1/tasks/T1", json=dict(guided=agr | dict(nisab=True))).status_code == 422
        assert c.get("/v1/operator/queue").status_code == 401
        queue = c.get("/v1/operator/queue", headers=headers).json()["queue"]
        assert queue
        assert (
            c.post(
                "/v1/operator/review",
                headers=headers,
                json=dict(resource=queue[0]["id"], state="NEEDS_FACTS", note="Bukti perlu dilengkapi."),
            ).status_code
            == 200
        )
        assert (
            c.get("/v1/operator/queue", headers=headers).json()["queue"][0]["review"]["state"]
            == "NEEDS_FACTS"
        )
        assert (
            c.post(
                "/v1/operator/proposals",
                headers=headers,
                json=dict(
                    kind="parameter",
                    resource="P10",
                    reason="Uji review",
                    source_id="S02",
                    locator="Pasal 14",
                    proposed_value="uji",
                ),
            ).status_code
            == 201
        )
        assert len(c.get("/v1/knowledge/SW_R035/sources").json()) == 2
        assert c.get("/v1/knowledge").json()["sha256"] == catalog()["sha256"]
        assert c.get("/v1/knowledge/ontology").content == api.INTEGRATED.read_bytes()
        assert len(c.get("/v1/runs").json()) == 7
        assert stranger.get("/v1/runs").json() == []
    api.DATABASE = old
    print("PASS", report, "operator SPARQL history scope")
    (evidence / "status.json").write_text(
        json.dumps(
            dict(status="PASS", tasks=report, other=["operator", "SPARQL", "history", "scope", "injection"]),
            indent=2,
        )
    )


if __name__ == "__main__":
    run()
