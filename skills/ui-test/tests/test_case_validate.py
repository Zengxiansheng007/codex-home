"""No browser, publishing or runtime directory required to check the host's projection."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys

import pytest

from scripts.ui_test_core.case_intake import fingerprint, plan_cases
from test_execution_bridge import material

ENTRY = Path(__file__).resolve().parents[1] / "scripts/ui_test_suite.py"


def prepare(root, stage="midscene"):
    md, agent, request = material(root)
    request["strategy"] = "explore" if stage == "midscene" else stage
    for step in request["steps"].values():
        step["checks"][0]["branch_id"] = "stock"
    plan = plan_cases(md, agent, request)
    assert not plan["gaps"]
    (root / "plan.json").write_text(json.dumps({"plan": plan}), encoding="utf8")
    batch = dict(stage=stage, run_id="r1", cases=[])
    for case in plan["cases"]:
        steps = [dict(step_id=s["id"], result_checks=deepcopy(s["checks"]),
                      case_binding=dict(case_id=case["id"], branch_id="stock", plan_file="plan.json"),
                      case_plan_sha256=plan["plan_sha256"]) for s in case["steps"]]
        batch["cases"].append(dict(case_id=case["id"], branch_id="primary", source_branch_id="stock", attempt_ref="a",
                                   planned_steps=steps))
    return plan, batch


def validate(root, batch, *, ok=False):
    before = {p: p.read_bytes() if p.is_file() else None for p in root.rglob("*")}
    run = subprocess.run([sys.executable, "-B", "-X", "utf8", str(ENTRY), "case-validate", str(root)],
                         input=json.dumps(batch), encoding="utf8", capture_output=True)
    assert before == {p: p.read_bytes() if p.is_file() else None for p in root.rglob("*")}
    if ok:
        assert run.returncode == 0 and json.loads(run.stdout) == {"validated": True}, run.stderr
    else:
        assert run.returncode == 2 and "E_CASE_" in run.stderr and run.stdout == "", run


@pytest.mark.parametrize("stage", ["midscene", "explore-chrome"])
def test_preflight_before_stage_exists(tmp_path, stage):
    _, batch = prepare(tmp_path, stage)
    validate(tmp_path, batch, ok=True)
    assert not (tmp_path / "运行").exists()


def test_preflight_requires_the_original_pair_and_branch(tmp_path):
    plan, batch = prepare(tmp_path)
    validate(tmp_path, batch, ok=True)
    for name in ("agent", "markdown"):
        path = Path(plan["originals"][name])
        before = path.read_bytes()
        path.write_bytes(before + b" ")
        validate(tmp_path, batch)
        path.write_bytes(before)
    case = batch["cases"][0]
    step = case["planned_steps"][0]
    for row, key, wrong in [
        (case, "source_branch_id", "other"), (step["case_binding"], "branch_id", "other"),
        (step["case_binding"], "case_id", "other"), (step, "step_id", "none"),
        (step["result_checks"][0], "expected", "wrong"), (step, "case_plan_sha256", "f"*64),
        (step["case_binding"], "values", {"unrelated": False}), (case, "planned_steps", []),
        (batch, "stage", "explore-chrome"),
    ]:
        saved = dict(row)
        row[key] = wrong
        validate(tmp_path, batch)
        row.clear()
        row.update(saved)
    case["source_branch_id"] = step["case_binding"]["branch_id"] = "other"
    validate(tmp_path, batch)


def test_preflight_keeps_independent_attempts_but_no_omissions(tmp_path):
    _, batch = prepare(tmp_path)
    first, second = batch["cases"]
    retry = dict(first, attempt_ref="retry")
    validate(tmp_path, dict(batch, cases=[first, retry, second]), ok=True)
    for cases in ([first], [second, first], [first, first, second]):
        validate(tmp_path, dict(batch, cases=cases))


def test_declared_agent_branch_is_independent_of_the_projection(tmp_path):
    plan, batch = prepare(tmp_path)
    agent = Path(plan["originals"]["agent"])
    original = json.loads(agent.read_bytes())
    original["cases"][0]["branch_id"] = "other"
    agent.write_text(json.dumps(original), encoding="utf8")
    plan["sources"]["agent"] = fingerprint(agent.read_bytes())
    reseal(tmp_path, plan, batch)
    validate(tmp_path, batch)


def reseal(root, plan, batch):
    plan.pop("plan_sha256")
    plan["plan_sha256"] = fingerprint(plan)
    for case in batch["cases"]:
        for step in case["planned_steps"]:
            step["case_plan_sha256"] = plan["plan_sha256"]
    (root / "plan.json").write_text(json.dumps(plan), encoding="utf8")


def test_dynamic_expectations_match_exact_json_types(tmp_path):
    plan, batch = prepare(tmp_path)
    step = batch["cases"][0]["planned_steps"][0]
    plan["cases"][0]["steps"][0]["checks"][0]["expected"] = "$flag"
    step["result_checks"][0]["expected"] = False
    step["case_binding"]["values"] = {"flag": False}
    reseal(tmp_path, plan, batch)
    validate(tmp_path, batch, ok=True)
    step["case_binding"]["values"]["flag"] = 0
    validate(tmp_path, batch)
    step["case_binding"].pop("values")
    validate(tmp_path, batch)
