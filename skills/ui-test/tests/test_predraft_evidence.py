"""P1 draft handoff and read-only history using offline, published stage fixtures."""
import json
from pathlib import Path

import pytest

from test_p1_probe import approve, batch, collect_facts, missing, original, review_captures
from test_evidence_query import digest, write, publish
from test_stage_delivery import _index, _missing_capture, sample
from ui_test_core.case_intake import fingerprint
from ui_test_core.evidence_query import index_stage, query_history


@pytest.mark.parametrize("constraint", [
    {"object_ref": "other"}, {"page": "other"}, {"action": "other"},
    {"attempt_id": "other"}, {"source_branch_id": "other"}, {"version": "other"},
    {"result_id": "not-the-recorded-result"},
])
def test_incompatible_existing_step_is_not_a_new_fact(tmp_path, constraint):
    request = batch(original(tmp_path, "r1"))
    request["facts"][0].update(constraint)
    calls = []
    answer = collect_facts(request, executor=calls.append)
    assert not answer["probe_plan"] and not answer["prior"] and not calls
    assert answer["restricted"]["shared"]["observed"][0]["actual"] == "ready"
    assert answer["actions_taken"] == 0


def test_old_approval_cannot_dispatch_against_a_replacement_report(tmp_path):
    request = missing(batch(original(tmp_path, "r1")))
    receipt = approve(tmp_path, collect_facts(request))
    request["sources"] = [original(tmp_path, "r2")]
    calls = []
    result = collect_facts(request, executor=calls.append, approval=receipt)
    assert not calls and not result["actions_taken"]
    assert result["items"][0]["status"] == "evidenced"


def bound(root, *, level="P0", missing=False, multiple=False, failed=False, required=False):
    if missing:
        source, doc, refs = _missing_capture(root)
    else:
        source = sample(root)
        doc = json.loads(source.read_bytes())
        refs = json.loads((source.parent / "step-evidence.json").read_bytes())
    plan = json.loads((root / "input.json").read_bytes())["plan"]
    plan.pop("plan_sha256")
    plan["cases"][0]["level"] = level
    case = doc["cases"][0]
    step = case["steps"][0]
    step["action_count"] = 1
    if failed:
        step["status"] = refs["steps"][0]["status"] = "failed"
        step["reason"] = "original failure"
    if required:
        step["evidence_required"] = "original-page"
    checks = plan["cases"][0]["steps"][0]["checks"]
    if multiple:
        checks.append(dict(checks[0], id="second", source="independent rule"))
        case["planned_steps"][0]["result_checks"] = checks
    plan["plan_sha256"] = fingerprint(plan)
    write(root / "input.json", {"plan": plan})
    for planned in case["planned_steps"]:
        planned["case_plan_sha256"] = plan["plan_sha256"]
    values = root / "values.json"
    first = json.loads(values.read_bytes())[0]
    write(values, [dict(first, id=c["id"], case_plan_sha256=plan["plan_sha256"]) for c in checks])
    step["results"] = [dict(step["results"][0], result_id=c["id"],
                             evidence=dict(file="values.json", pointer=f"/{i}/value", sha256=digest(values)))
                       for i, c in enumerate(checks)]
    request = batch(_index(source, doc, refs))
    request["facts"][0].update(case_id="C1", result_id="available", criterion=False,
                               object_id="42", page="create", source_branch_id="main",
                               branch_id="stock", attempt_id="1")
    return request


def test_level_comes_from_verified_plan_and_type_is_not_coerced(tmp_path):
    request = bound(tmp_path)
    assert collect_facts(request)["prior"]["shared"]["actual"] is False
    request["facts"][0]["criterion"] = 0
    result = collect_facts(request)
    assert not result["prior"] and result["differences"]["shared"]["actual"] is False
    assert not result["probe_plan"]
    request = bound(tmp_path / "wrong", level="P2")
    request["sources"][0]["level"] = "P0"
    result = collect_facts(request)
    assert not result["prior"] and not result["probe_plan"]
    history = query_history(request["sources"], {"level": "P2"})
    assert history["hits"][0]["level"] == "P2"


@pytest.mark.parametrize("options", [
    {"multiple": True}, {"missing": True}, {"failed": True}, {"missing": True, "required": True},
])
def test_restricted_fact_does_not_affect_independent_items(tmp_path, options):
    request = bound(tmp_path, **options)
    request["sources"].append(original(tmp_path, "good"))
    request["facts"].append(dict(id="independent", case_id="P0", step_id="A", version="v2",
                                 criterion="ready", kind="read"))
    request["items"][1]["requires"] = ["independent"]
    result = collect_facts(request, executor=lambda _: pytest.fail("no dispatch"))
    assert [i["status"] for i in result["items"]] == ["waiting", "evidenced"]
    assert not result["probe_plan"]
    observed = result["restricted"]["shared"]["observed"]
    assert observed[0]["actual"] is False and observed[0]["result_pointer"]
    assert len(observed) == (2 if options.get("multiple") else 1)
    if options.get("failed"):
        assert observed[0]["step_reason"] == "original failure"
    if options.get("required"):
        assert observed[0]["essential_image_missing"] is True
    assert all(row["level"] == "P0" for row in observed)
    assert query_history(request["sources"][:1], {})["observed_actions"] == 1


def test_one_claim_blocks_replay_after_unknown_receipt(tmp_path):
    request = missing(batch(original(tmp_path, "r1")))
    receipt = approve(tmp_path, collect_facts(request))
    calls = []
    def lost(job):
        calls.append(job)
        raise OSError("lost receipt")
    first = collect_facts(request, executor=lost, approval=receipt)
    assert first["actions_taken"] is None
    copy = tmp_path / "copied.json"
    copy.write_bytes(Path(receipt["path"]).read_bytes())
    again = collect_facts(request, executor=lost, approval=dict(receipt, path=str(copy)))
    assert len(calls) == 1 and again["stops"] and not again["probe_results"]


def test_execution_version_legacy_request_and_original_plan_version_are_both_pinned(tmp_path):
    request = bound(tmp_path)
    stage = Path(request["sources"][0]["path"])
    manifest = json.loads((stage / "stage.json").read_bytes())
    manifest["cases"][0]["attempts"][0]["version"] = "sha256:execution"
    write(stage / "stage.json", manifest)
    request["sources"][0]["artifact_sha256"]["stage.json"] = digest(stage / "stage.json")
    fact = request["facts"][0]
    fact.update(version="sha256:execution", case_version="v2")
    result = collect_facts(request)
    assert result["prior"]["shared"]["case_version"] == "v2"
    fact["case_version"] = "v3"
    assert not collect_facts(request)["prior"]


def test_unknown_previous_count_blocks_new_plan_and_two_distinct_actions_stay_distinct(tmp_path):
    stage = publish(tmp_path, "legacy", case="P0")
    index = index_stage(dict(path=stage, level="P0", context_ref="legacy P0"))
    assert query_history([index], {})["observed_actions"] is None
    assert not collect_facts(missing(batch(index)))["probe_plan"]
    fresh = original(tmp_path, "fresh", step="X", arrival=True)
    assert query_history([fresh], {})["observed_actions"] == 2


def test_approval_with_coerced_result_id_and_replay_after_success_do_not_dispatch(tmp_path):
    request = missing(batch(original(tmp_path, "r1")))
    request["items"][1]["result_ids"] = [1]
    plan = collect_facts(request)
    grant = approve(tmp_path, plan)
    calls = []
    def receive(job):
        calls.append(job)
        return original(tmp_path, "checked", step="X", arrival=True, stage_type="explore-chrome")
    request["items"][1]["result_ids"] = [True]
    assert not collect_facts(request, executor=receive, approval=grant)["probe_results"]
    assert not calls
    request["items"][1]["result_ids"] = [1]
    assert collect_facts(request, executor=receive, approval=grant)["actions_taken"] == 2
    replay = collect_facts(request, executor=receive, approval=grant)
    assert not replay["probe_results"] and len(calls) == 1


def test_zero_after_dispatch_is_unknown_and_blocked_claim_leaves_independent_item(tmp_path):
    request = missing(batch(original(tmp_path, "r1")))
    receipt = approve(tmp_path, collect_facts(request))
    def zero(job):
        stage = publish(tmp_path, "bad", case="P0", step="X")
        source = stage / "observations.json"
        rows = json.loads(source.read_bytes())
        rows["cases"][0]["steps"][0]["action_count"] = 0
        write(source, rows)
        proof = stage / "step-evidence.json"
        write(proof, dict(json.loads(proof.read_bytes()), source_sha256=digest(source)))
        return index_stage({"path": stage, "level": "P0", "context_ref": "controlled"})
    result = collect_facts(request, executor=zero, approval=receipt)
    assert result["actions_taken"] is None and not result["probe_results"]
    request["facts"].append(dict(id="different", case_id="P0", version="v2", step_id="Y",
                                 kind="read", criterion="ready"))
    request["items"][0]["requires"].append("different")
    receipt = approve(tmp_path, collect_facts(request))
    calls = []
    def send(job):
        calls.append(job["step_id"])
        return original(tmp_path, "distinct", step="Y", stage_type="explore-chrome")
    after = collect_facts(request, executor=send, approval=receipt)
    assert calls == ["Y"]
    assert [i["status"] for i in after["items"]] == ["evidenced", "waiting"]


@pytest.mark.parametrize("replacement", ["run", "attempt", "route", "labels", "object"])
def test_probe_ownership_follows_the_original_object_across_new_approvals(tmp_path, replacement):
    request = missing(batch(original(tmp_path, "r1")))
    request.update(task="draft-1")
    request["facts"][1]["object_id"] = "42"
    calls = []

    def lost(job):
        calls.append(job["direct_source"]["run_id"])
        raise OSError("lost receipt")

    grant = approve(tmp_path, collect_facts(request))
    assert collect_facts(request, executor=lost, approval=grant)["actions_taken"] is None
    if replacement == "route":
        request.update(strategy="explore", model_scope="offline")
    elif replacement == "attempt":
        # A reissued attempt of the same run, retaining the original attempt files.
        stage = tmp_path / "运行" / "r1"
        preserved = tmp_path / "original-attempt"
        stage.rename(preserved)
        request["sources"] = [original(tmp_path, "r1", attempt_id="2")]
    else:
        target = "43" if replacement == "object" else "42"
        request["sources"] = [original(tmp_path, "r2", obj=target)]
        request["facts"][1]["object_id"] = target
        if replacement in ("labels", "object"):
            request.update(task="draft-2", version="new-review")
    old = collect_facts(request, executor=lost, approval=grant)
    assert old["stops"][0]["code"] == "approval_required" and calls == ["r1"]
    renewed = approve(tmp_path, collect_facts(request))
    result = collect_facts(request, executor=lost, approval=renewed)
    if replacement == "object":
        assert calls == ["r1", "r2"] and result["actions_taken"] is None
    else:
        assert calls == ["r1"] and result["actions_taken"] == 0
        assert result["stops"][0]["code"] == "dispatch_not_reserved"


def test_preexisting_unresolved_journal_still_blocks_a_replacement_source(tmp_path):
    # The first adapter candidate keyed its retained event by run and attempt.
    from ui_test_core.task_journal import TaskJournal
    import hashlib

    encoded = ('{"attempt_id": "1", "case_id": "P0", "environment": "qa", "module": "sales", '
               '"project": "shop", "run_id": "r1", "source_branch_id": "main", "step_id": "X"}')
    name = hashlib.sha256(encoded.encode()).hexdigest()
    grant = dict(task=name, project="shop", environment="qa", target="X", role="p1-probe",
                 policy="pre-draft-read", plan="previous", task_plan=name, allowed=[name],
                 run="r1", attempt="1", strategy="explore-chrome")
    journal = TaskJournal(tmp_path/"p1-probe.sqlite3", grant)
    first = journal.begin(name)
    journal.dispatch(first)
    journal.record(first, "unknown", {"count": None})
    before = journal.events()
    request = missing(batch(original(tmp_path, "r2")))
    permission = approve(tmp_path, collect_facts(request))
    calls = []
    result = collect_facts(request, approval=permission, executor=calls.append)
    assert not calls and result["stops"][0]["code"] == "dispatch_not_reserved"
    assert journal.events() == before


@pytest.mark.parametrize("level,branch,accepted", [
    ("P0", "main", True), ("P2", "main", False), ("P0", "stock", False),
])
def test_frozen_receipt_preserves_real_level_and_authoring_branch(tmp_path, level, branch, accepted):
    request = batch(original(tmp_path, "prior", case="C1", step="origin"))
    request.update(strategy="explore", model_scope="offline sample")
    request["facts"][0].update(case_id="C1", criterion=False, result_id="available")
    grant = approve(tmp_path, collect_facts(request))
    sample_request = bound(tmp_path / "fresh", level=level)
    stage = Path(sample_request["sources"][0]["path"])
    source = stage / "observations.json"
    doc = json.loads(source.read_bytes())
    refs = json.loads((stage / "step-evidence.json").read_bytes())
    for planned in doc["cases"][0]["planned_steps"]:
        planned["case_binding"]["branch_id"] = branch
    index = _index(source, doc, refs)
    observed = query_history([index], {})["hits"][0]
    assert observed["actual"] is False and observed["level"] == level and not observed["gaps"]
    result = collect_facts(request, approval=grant, executor=lambda _: index)
    assert result["actions_taken"] == 1
    assert bool(result["probe_results"]) is accepted
    assert all(item["status"] == ("evidenced" if accepted else "waiting") for item in result["items"])


def test_frozen_receipt_cannot_satisfy_a_second_approved_step(tmp_path):
    request = batch(original(tmp_path, "prior", case="C1", step="origin"))
    request.update(strategy="explore", model_scope="offline sample")
    fact = request["facts"][0]
    fact.update(case_id="C1", criterion=False, result_id="available", step_id="X")
    stage = bound(tmp_path / "fresh")["sources"][0]
    source = Path(stage["path"]) / "observations.json"
    doc = json.loads(source.read_bytes())
    for planned in doc["cases"][0]["planned_steps"]:
        planned["case_binding"]["branch_id"] = "main"
    index = _index(source, doc, json.loads((source.parent / "step-evidence.json").read_bytes()))
    for step, count in (("X", 1), ("A", None)):
        fact["step_id"] = step
        grant = approve(tmp_path, collect_facts(request))
        result = collect_facts(request, approval=grant, executor=lambda _: index)
        assert not result["probe_results"] and result["actions_taken"] == count
        assert result["stops"][0]["observed"][0]["actual"] is False
        assert review_captures(request, result["captures"], grant) == result


def test_relabeling_legacy_context_without_an_original_id_cannot_reset_a_claim(tmp_path):
    stage = publish(tmp_path, "r1", case="P0")
    source = stage / "observations.json"
    rows = json.loads(source.read_bytes())
    step = rows["cases"][0]["steps"][0]
    del step["object_id"]
    step["action_count"] = 1
    write(source, rows)
    proof = stage / "step-evidence.json"
    write(proof, dict(json.loads(proof.read_bytes()), source_sha256=digest(source)))
    calls = []
    for label in ("42", "43"):
        index = index_stage(dict(path=stage, level="P0", context_ref="legacy", object_id=label))
        request = missing(batch(index))
        request["facts"][1]["object_id"] = label
        grant = approve(tmp_path, collect_facts(request))
        result = collect_facts(request, executor=calls.append, approval=grant)
    assert len(calls) == 1 and result["actions_taken"] == 0
    assert result["stops"][0]["code"] == "dispatch_not_reserved"
