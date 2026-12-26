from zakat.engine import ROOT, PELLET
from zakat.kb import *
import subprocess
import os


def run():
    subprocess.run(
        [
            "java",
            "-Xmx1400m",
            "-Dfile.encoding=UTF-8",
            "-Dlogback.configurationFile=engine/logback.xml",
            "-cp",
            os.pathsep.join(["engine/build", "engine/build/*"]),
            "Profile",
            str(INTEGRATED),
        ],
        check=True,
    )
    profile = json.loads((ROOT / "evaluation/profile.json").read_text())
    assert (
        profile["consistent"]
        and profile["coreDL"]
        and profile["rules"] == 55
        and not profile["imports"]
        and profile["unsatisfiable"] == "[]"
        and profile["CashAsset_subclass_MoneyAsset"]
    )
    assert (
        len(RULES) == 55
        and len(PARAMETERS) == 47
        and len(LIVESTOCK) == 51
        and len(POLICIES) == 22
        and len(REGIONS) == 39
        and len(FITRAH_TARIFFS) == 4
        and len(ids(Z.LogicalKnowledgeRule)) == 144
    )
    assert len(ids(Z.AssessmentTask)) == 4 and not any(
        name(s).startswith("CASE_AGR_") for s in ids(OWL.NamedIndividual)
    )
    assert all(p["source_id"] in SOURCES and p["locator"] for p in PASSAGES.values())
    assert all(r["passages"] for r in RULES.values()) and len(sources_for("SW_R035")) == 2
    assert all(
        p["input_conditions"] and p["test_cases"] and p["passages"] and p["exceptions"]
        for p in POLICIES.values()
    )
    print("PASS M0", profile, flush=True)


if __name__ == "__main__":
    run()
