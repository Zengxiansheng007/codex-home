"""Project an approved selection onto a sealed stage, never onto a page."""
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from .case_intake import fingerprint, _strict_object
from .case_session import _bound, _validate


def _snapshot(root, binding, digest, route, *, preflight=False):
    relative = Path(binding["plan_file"])
    if relative.anchor:
        raise ValueError("E_CASE_PLAN_PATH")
    source = (root / relative).resolve()
    if not source.is_relative_to(root) or source.suffix != ".json":
        raise ValueError("E_CASE_PLAN_PATH")
    data = json.loads(source.read_bytes(), object_pairs_hook=_strict_object if preflight else None)
    plan = data.get("plan", data)
    if (plan.get("gaps") != [] or plan.get("schema_version") != "case-plan.v1"
            or plan.get("strategy") != route or plan.get("plan_sha256") != digest
            or fingerprint({k: v for k, v in plan.items() if k != "plan_sha256"}) != digest):
        raise ValueError("E_CASE_PLAN_DIGEST")
    return plan, source


def _write(path, data):
    with NamedTemporaryFile(dir=path.parent, delete=False, mode="w", encoding="utf8") as output:
        json.dump(data, output, ensure_ascii=False, indent=2)
    os.replace(output.name, path)


def project_bindings(source, batch, *, levels=None):
    source = Path(source).resolve(strict=True)
    stage = source.parent
    if source.name != "observations.json" or stage.parent.name != "运行":
        raise ValueError("E_CASE_STAGE_PATH")
    return _bindings(stage.parent.parent, batch, stage, levels=levels)


def validate_projection(project, batch):
    """Preflight the host's approved case projection before creating a stage."""
    root = Path(project)
    if not root.is_absolute() or str(root).startswith(("//", "\\\\")) or not root.is_dir():
        raise ValueError("E_CASE_PROJECT_REQUIRED")
    _bindings(root.resolve(), batch, None)


def _originals(plan):
    """Consult the frozen sources, never the runner's proposed check values."""
    _validate(plan)
    pair = {}
    for name in ("markdown", "agent"):
        path = Path(plan["originals"][name])
        if not path.is_absolute() or str(path).startswith(("//", "\\\\")) or not path.is_file():
            raise ValueError("E_CASE_SOURCE_PATH")
        content = path.read_bytes()
        if not content or fingerprint(content) != plan["sources"][name]:
            raise ValueError("E_CASE_SOURCE_CHANGED")
        pair[name] = content
    agent = json.loads(pair["agent"], object_pairs_hook=_strict_object)
    if agent.get("format") == "reviewed-authoring.v1":
        return {cid: agent["entries"][cid]["entry"].get("case", agent["entries"][cid]["entry"])
                for cid in plan["selection"]}
    if agent.get("content_version", agent.get("version")) != plan["version"]:
        raise ValueError("E_CASE_SOURCE_VERSION")
    cases = agent["cases"]
    if isinstance(cases, dict):
        return cases
    result = {case["id"]: case for case in cases}
    if len(result) != len(cases):
        raise ValueError("E_CASE_PLAN_IDENTITY")
    return result


def _preflight(plan, batch):
    originals = _originals(plan)
    sequence = list(dict.fromkeys(case["case_id"] for case in batch["cases"]))
    if sequence != plan["selection"]:
        raise ValueError("E_CASE_SELECTION")
    attempts = set()
    selected = {row["id"]: row for row in plan["cases"]}
    for case in batch["cases"]:
        cid = case["case_id"]
        branch = case["source_branch_id"]
        identity = (cid, case["branch_id"], case["attempt_ref"])
        if (not all(isinstance(k, str) and k.strip() for k in (*identity, branch, batch["run_id"]))
                or identity in attempts):
            raise ValueError("E_CASE_ATTEMPT")
        attempts.add(identity)
        selected_case, declared = selected[cid], originals[cid]
        expected = [s["id"] for s in selected_case["steps"]]
        if not expected or expected != [s["step_id"] for s in case["planned_steps"]]:
            raise ValueError("E_CASE_STEPS")
        declared_steps = declared.get("steps", [])
        for actual, original in zip(case["planned_steps"], selected_case["steps"]):
            link = actual["case_binding"]
            branches = [declared, selected_case, original, *original["checks"]]
            if isinstance(declared_steps, list):
                for step in declared_steps:
                    if step["id"] == original["id"]:
                        execution = step.get("execution", {})
                        branches.extend([step, execution, *step.get("checks", []), *execution.get("checks", [])])
            if link["branch_id"] != branch or any(row.get("branch_id", branch) != branch for row in branches):
                raise ValueError("E_CASE_BRANCH")


def _bindings(root, batch, stage, *, levels=None):
    route = {"midscene": "explore", "explore-chrome": "explore-chrome"}[batch["stage"]]
    bindings = []
    meta = {"path": str(stage)} if stage else {}
    snapshot = None
    for case in batch["cases"]:
        for step in case.get("planned_steps", []):
            link = step.get("case_binding")
            if link is None:
                continue
            identity = (link["plan_file"], step["case_plan_sha256"])
            if snapshot is None:
                snapshot = identity
                plan, path = _snapshot(root, link, identity[1], route, preflight=stage is None)
                if stage is None:
                    _preflight(plan, batch)
                if levels is not None:
                    originals = _originals(plan) if "originals" in plan else {}
                    for entry in plan["cases"]:
                        cid, level = entry["id"], entry.get("level")
                        if originals and originals[cid].get("level", level) != level:
                            raise ValueError("E_CASE_SOURCE_LEVEL")
                        levels[cid] = level
                meta.update(project=plan["project"], environment=plan["environment"],
                            module=plan["module"], context_ref=str(path),
                            case_version=plan["version"], case_plan_sha256=identity[1])
            cid, sid = case["case_id"], step["step_id"]
            if snapshot != identity or link["case_id"] != cid or cid not in plan["selection"]:
                raise ValueError("E_CASE_PLAN_IDENTITY")
            selected, = [row for row in plan["cases"] if row["id"] == cid]
            original, = [s for s in selected["steps"] if s["id"] == sid]
            values = link.get("values", {})
            used = {}
            checks = _bound(original["checks"], values, used)
            if stage is None and fingerprint(used) != fingerprint(values):
                raise ValueError("E_CASE_VALUES")
            if fingerprint(checks) != fingerprint(step["result_checks"]):
                raise ValueError("E_CASE_PLAN_CHECKS")
            for check in checks:
                key = dict(run_id=batch["run_id"], attempt_id=case["attempt_ref"], case_id=cid,
                           source_branch_id=case["branch_id"], step_id=sid,
                           branch_id=check.get("branch_id", link["branch_id"]),
                           result_id=check["id"], expected=check["expected"], clause_ref=check["source"])
                if "object_id" in link:
                    key["object_id"] = link["object_id"]
                bindings.append(key)
    if not bindings:
        raise ValueError("E_CASE_PLAN_BINDINGS")
    return meta, bindings


def deliver(source):
    from .evidence_query import index_stage, query_history
    source = Path(source).resolve(strict=True)
    stage = source.parent
    meta, bindings = project_bindings(source, json.loads(source.read_bytes()))
    index = index_stage(meta, bindings=bindings)
    history = query_history([index], {})
    index_path, history_path = stage / "case-index.json", stage / "case-history.json"
    _write(index_path, index)
    _write(history_path, history)
    return dict(case_index=str(index_path), case_history=str(history_path),
                case_gaps=history["gaps"], case_results=len(bindings))
