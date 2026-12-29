"""The web host and functional case adapter must agree on nested JSON values."""
import hashlib
import json

import pytest

from scripts.ui_test_core.case_intake import _checks
from scripts.ui_test_core.evidence_query import _consistent_reading, _reading
from scripts.ui_test_core.result_checks import verify_step


@pytest.mark.parametrize("route", ["explore", "explore-chrome"])
@pytest.mark.parametrize("compare,actual,expected", [
    ("equal", {"id": True}, {"id": 1}),
    ("at-least", [0], [False]),
    ("at-most", [True], [1]),
    ("contains", [[True]], [1]),
])
def test_do_not_verify_a_number_with_a_boolean(route, compare, actual, expected):
    check = dict(id="value", expected=expected, compare=compare, wait="ready", area="List", target="Field")
    fact = dict(id="value", ready=True, controls=1, evidence="snapshot", area="List", label="Field", value=actual)
    result = verify_step(route, [check], [fact])["results"][0]
    assert result["status"] == "unreadable" and result["evidence"] == "snapshot"
    assert _consistent_reading(result, check)
    forged = dict(result, status="passed", actual=actual, evidence={"file": "raw.json"})
    assert not _consistent_reading(forged, check)
    control = [expected] if compare == "contains" else expected
    assert verify_step(route, [check], [dict(fact, value=control)])["status"] == "passed"


def test_claim_coverage_preserves_nested_types():
    check = dict(id="field", expected={"id": [1]}, source="s", wait="soon", target="State")
    step = dict(expected={"id": [True]}, checks=[check])
    gaps = []
    _checks(step, "step", "List", gaps)
    assert any("not bound" in g for g in gaps)
    assert any("uncovered" in g for g in gaps)


@pytest.mark.parametrize("field", ["value", "object_id", "assertion", "expected", "wait", "source"])
@pytest.mark.parametrize("missing_capture", [False, True])
def test_history_does_not_upgrade_an_inconsistent_fact(tmp_path, field, missing_capture):
    nested = {"id": [0]}
    different = {"id": [False]}
    proof = dict(tool="take_snapshot", execution_ref="r", passed=True, details=nested)
    keys = dict(run_id="r", attempt_id="a", case_id="c", step_id="s", case_plan_sha256="a"*64)
    fact = dict(keys, id="field", verification_actor="codex", strategy="explore-chrome",
                branch_id="run", source_branch_id="author", object_id=nested, assertion=proof, value=nested)
    binding = dict(result_id="field", expected=nested)
    check = dict(id="field", expected=nested, source=nested, wait=nested)
    row = dict(binding, verification_actor="codex", assertion=proof, status="passed",
               actual=nested, source=nested, wait=nested)

    def inspect():
        raw = json.dumps([fact]).encode()
        (tmp_path / "raw.json").write_bytes(raw)
        row["evidence"] = dict(file="raw.json", sha256=hashlib.sha256(raw).hexdigest(), pointer="/0/value")
        path = tmp_path / "运行" / "run" / "observations.json"
        item = dict(keys, status="passed", result_id="field", version="1.3", object_id=nested,
                    stage_type="explore-chrome", observation_stage="explore-chrome", verification_actor="codex",
                    source_branch_id="run", branch_id="author", pointer="/steps/0", gaps=[],
                    artifacts={"observations.json": {"path": str(path)}})
        if missing_capture:
            item["gaps"].append(dict(code="missing_screenshot", missing_reason="capture unavailable",
                                     path=str(path), pointer="/steps/0/images/0"))
        gaps = []
        _reading(item, binding, [row], False, gaps, check)
        return item["result_status"], gaps

    assert inspect() == ("passed", [])
    if field == "assertion":
        fact["assertion"] = dict(proof, details=different)
    elif field in ("expected", "source", "wait"):
        row[field] = different
    else:
        fact[field] = different
    status, gaps = inspect()
    assert status == "pending" and gaps
