from pathlib import Path
from zakat.service import catalog
from evaluation.test_guided import sample
import json, shutil

target = Path("web/dist")


def write(name, payload):
    (target / name).write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")))


write("knowledge.json", catalog())
write("examples.json", {m["key"]: sample(m["key"]) for m in catalog()["modules"]})
proof = Path("evaluation/acceptance")
for name in ["T1", "T2", "T3", "T4", "conflict", "incomplete"]:
    if (proof / (name + ".json")).exists():
        write(name + ".json", json.loads((proof / (name + ".json")).read_text())["result"])
shutil.copyfile("ontology/zakat-integrated.owl", target / "zakat-integrated.owl")
