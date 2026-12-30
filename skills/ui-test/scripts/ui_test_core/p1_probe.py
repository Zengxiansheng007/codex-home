"""Acquire pre-draft facts from published P0 stages; never click or invoke a model here."""
import hashlib
import json
import sqlite3
from pathlib import Path
from copy import deepcopy

from .evidence_query import query_history
from .result_checks import same_value
from .task_journal import TaskJournal, packed


def read_receipt(ref):
    """A host-recorded decision must be re-openable and byte-identical."""
    if not ref:
        return {}
    path = Path(ref["path"])
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != ref["sha256"]:
        raise ValueError("Decision changed")
    return json.loads(data)


def _digest(identity):
    return hashlib.sha256(packed(identity).encode()).hexdigest()


def _journal_path(job):
    project = Path(job["direct_source"]["directory"])
    if project.parent.name != "运行" or not project.is_dir():
        raise ValueError("No project for a durable dispatch")
    journal_path = project.parent.parent / "p1-probe.sqlite3"
    if journal_path.resolve().parent != project.parent.parent:
        raise ValueError("Invalid journal path")
    return journal_path


def _reserve(job, approval, object_id):
    """Keep the pre-draft dispatch in the source project's existing operation journal format."""
    source = job["direct_source"]
    journal_path = _journal_path(job)
    identity = {k: job[k] for k in ("project", "environment", "module", "case_id", "step_id")}
    identity["source_branch_id"] = source["source_branch_id"]
    task = _digest(identity)
    operation = task if object_id is None else _digest(dict(identity, object_id=object_id))

    def conflicts(previous_task, name, attempt):
        if previous_task == task:
            # An unbound object overlaps every object of the same effect.
            return name == task or operation == task
        # Pre-fix journals recorded run + attempt instead of a stable object.
        legacy = dict(identity, run_id=attempt["run"], attempt_id=attempt["attempt"])
        return previous_task == name == _digest(legacy)

    grant = dict(task=task, project=job["project"], environment=job["environment"],
                 target=job["step_id"], role="p1-probe", policy="pre-draft-read",
                 plan=approval["sha256"], task_plan=task, allowed=[operation],
                 run=source["run_id"], attempt=source["attempt_id"], strategy=job["strategy"],
                 model_scope=job.get("model_scope"))
    journal = TaskJournal(journal_path, grant)
    reservation = journal.begin(operation, conflicts=conflicts)
    journal.dispatch(reservation)
    return journal, reservation


def _verified_receipt(job, rows, count):
    """A new probe must use the approved executor, even for cross-route P0 reuse."""
    stage = {"explore": "midscene", "explore-chrome": "explore-chrome"}[job["strategy"]]
    return (count == len(job["steps"]) and [r["step_id"] for r in rows] == job["steps"]
            and all(_usable(r) and r["action_count"] == 1 and r["level"] == "P0"
                    and r["stage_type"] == r["observation_stage"] == stage
                    and job["version"] in (r["version"], r["case_version"])
                    and _matches(r, job, ("project", "module", "environment", "case_id"))
                    and _matches(r, job["direct_source"], ("branch_id", "source_branch_id"))
                    for r in rows)
            and _matches(rows[-1], job, _TARGET)
            and same_value(rows[-1]["actual"], job["criterion"]))


def _probe(stages, plan, executor, approval, saved, objects):
    if not plan:
        return {}, [], {}, 0
    decision = read_receipt(approval)
    ok = (decision.get("action") == "probe" and isinstance(decision.get("reply"), str)
          and decision["reply"].strip() and same_value(decision.get("scope"), plan))
    if not ok or (saved is None and not callable(executor)):
        return {}, [{"code": "executor_required" if ok else "approval_required",
                     "step_id": plan[0]["steps"][0]}], {}, 0
    found, captures, stops = {}, {}, []
    seen_runs = {stage["run_id"] for stage in stages}
    actions, blocked = 0, set()
    for job in plan:
        key = job["id"]
        users = {item["case_id"] for item in job["selection"]}
        if blocked & users:
            stops.append(dict(code="dependency_blocked", id=key, step_id=job["step_id"]))
            blocked.update(users)
            continue
        rows, count, verified = [], None, False
        try:
            if saved is None:
                journal, reservation = _reserve(job, approval, objects.get(key))
            elif key not in saved:
                raise ValueError("No original dispatch")
        except (OSError, ValueError, KeyError, TypeError, sqlite3.Error):
            stops.append(dict(code="dispatch_not_reserved", id=key, step_id=job["step_id"]))
            blocked.update(users)
            continue
        captures[key] = None
        try:
            delivery = saved[key] if saved is not None else executor(deepcopy(job))
            captures[key] = delivery
            repeated = (saved is not None and isinstance(delivery, dict)
                        and delivery.get("kind") == "ui-test.repeated-probe.v1")
            if repeated:
                delivery = delivery["stage"]
            if not isinstance(delivery, dict) or delivery.get("kind") != "ui-test.stage-index.v1":
                raise ValueError("Missing sealed stage")
            history = query_history([delivery], {})
            rows = [h for h in history["hits"] if h["status"] != "not-executed"]
            runs = {stage["run_id"] for stage in history["stages"]}
            fresh = len(runs) == 1 and runs.isdisjoint(seen_runs)
            # A returned run belongs to this dispatch even if its facts fail verification.
            seen_runs.update(runs)
            if fresh and not repeated:
                run_id, = runs
                owner = dict(approval_sha256=approval["sha256"], fact_id=key, stage_sha256=_digest(delivery))
                if saved is None:
                    previous = journal.claim_receipt(reservation, run_id, owner)
                    if previous is not None:
                        # Keep the original rejection even in an offline copy without a journal.
                        captures[key] = dict(kind="ui-test.repeated-probe.v1", stage=delivery, owner=previous)
                        repeated = True
                else:
                    previous = TaskJournal.receipt_owner(_journal_path(job), run_id)
                    repeated = previous is not None and not _matches(owner, previous, owner)
            attempts = {(r["run_id"], r["attempt_id"], r["source_branch_id"]) for r in rows}
            if fresh and not repeated and len(attempts) == 1:
                count = history["observed_actions"] or None
                verified = _verified_receipt(job, rows, count)
        except (OSError, ValueError, KeyError, TypeError, RuntimeError, sqlite3.Error):
            count = None
        if saved is None:
            receipt = dict(approval_sha256=approval["sha256"], count=count)
            if count is None:
                journal.record(reservation, "unknown", receipt)
            else:
                journal.record(reservation, "triggered", receipt)
                journal.record(reservation, "verified" if verified else "failed",
                               dict(receipt, run_id=rows[0]["run_id"]))
        actions = None if count is None or actions is None else actions + count
        if not verified:
            stops.append(dict(code="probe_unverified", id=key, step_id=job["step_id"], observed=rows))
            blocked.update(users)
            continue
        found[key] = dict(rows[-1], arrival_evidence=rows[:-1])
    return found, stops, captures, actions


_ORIGIN = ("run_id", "attempt_id", "source_branch_id", "branch_id", "case_version",
           "execution_version", "case_plan_sha256")
_TARGET = ("object_id", "object_ref", "page", "action", "result_id")


def _matches(row, fact, fields):
    return all(same_value(row.get(k), fact[k]) for k in fields if k in fact)


def _usable(hit):
    return (hit["status"] == "passed" and not hit["gaps"] and hit["actual"] not in (None, "")
            and hit["page"] and (hit["object_ref"] or hit["object_id"])
            and not hit["essential_image_missing"] and hit["result_count"] <= 1
            and (hit["result_id"] is None and not hit["result_count"] or hit.get("result_status") == "passed")
            and all(it["verified"] for it in hit["artifacts"].values())
            and hit["screenshots"] and all(pic["verified"] for pic in hit["screenshots"]))


def _anchor(row):
    return dict(run_id=row["run_id"], attempt_id=row["attempt_id"], branch_id=row["branch_id"],
                source_branch_id=row["source_branch_id"], version=row["version"],
                case_version=row["case_version"], case_plan_sha256=row["case_plan_sha256"],
                directory=str(Path(row["artifacts"]["stage.json"]["path"]).parent),
                originals={k: ref["sha256"] for k, ref in row["artifacts"].items()})


def _inventory(request):
    scope = {k: request[k] for k in ("project", "environment", "module")}
    if not all(scope.values()) or not request["version"] or request["strategy"] not in ("explore", "explore-chrome"):
        raise ValueError("Pin a module, reviewed version, environment and executor")
    history = query_history(request["sources"], scope)
    facts = {f["id"]: f for f in request["facts"]}
    if not facts or len(facts) != len(request["facts"]):
        raise ValueError("Expected unique facts")
    prior, anchors, differences, restricted = {}, {}, {}, {}
    objects = {}
    for key, fact in facts.items():
        allowed = {"id", "case_id", "version", "step_id", "kind", "criterion", "arrival",
                   *_ORIGIN, *_TARGET}
        if (set(fact) - allowed or not key or fact.get("kind") not in {"entry", "option", "data", "read", "wait", "operation"}
                or not fact.get("version") or not fact.get("case_id") or not fact.get("step_id")
                or fact.get("criterion") in (None, "")):
            raise ValueError("Pin the required P0 case, step, version and fact")
        case = [r for r in history["hits"] if r["case_id"] == fact["case_id"]]
        direct = [r for r in case if r["level"] == "P0"
                  and fact["version"] in (r["version"], r["case_version"])
                  and _matches(r, fact, _ORIGIN)]
        # Inspect the whole original step before selecting a result or comparing a value.
        hits = [r for r in direct if r["step_id"] == fact["step_id"]]
        existing = [r for r in case if r["step_id"] == fact["step_id"]]
        usable = [r for r in direct if _usable(r)]
        origins = [_anchor(r) for r in usable]
        if (origins and all(anchor == origins[0] for anchor in origins)
                and all(type(r["action_count"]) is int and r["action_count"] >= 0 for r in direct)):
            anchors[key] = origins[0]
            # Only a stable ID proven by the direct originals can distinguish a new target.
            # Request labels, version, executor and attempt are not proof of independence.
            target = fact.get("object_id")
            if (target not in (None, "") and all(same_value(target, r["object_id"]) for r in usable)
                    and not any(same_value(target, s.get("object_id")) for s in history["sources"])):
                # An index may supply a fallback label even when the original has no object ID.
                objects[key] = target
        if len(hits) == 1 and _matches(hits[0], fact, _TARGET) and _usable(hits[0]):
            hit = hits[0]
            anchors[key] = _anchor(hit)
            if same_value(hit["actual"], fact["criterion"]):
                prior[key] = hit
            else:
                differences[key] = hit
        elif existing or key not in anchors or fact["kind"] == "operation":
            reason = ("identity_mismatch" if not hits or not any(_matches(r, fact, _TARGET) for r in hits)
                      else "multiple_results_or_attempts" if len(hits) > 1 else "review_only")
            restricted[key] = dict(reason=reason, observed=hits or existing or case)
    return facts, prior, anchors, history["stages"], differences, restricted, objects


def collect_facts(request, *, executor=None, approval=None):
    return _collect(request, executor, approval, None)


def review_captures(request, captures, approval):
    """Reopen sealed returns. This path has neither a dispatch callback nor a reservation."""
    if type(captures) is not dict:
        raise ValueError("Expected saved probe captures")
    return _collect(request, None, approval, captures)


def _collect(request, executor, approval, saved):
    if request.get("draft", {}).get("status") == "complete":
        raise ValueError("Use the selected executor's completed draft comparison and p1_handoff")
    facts, prior, anchors, stages, differences, restricted, objects = _inventory(request)
    items = []
    if not request["items"] or len({i["case_id"] for i in request["items"]}) != len(request["items"]):
        raise ValueError("Identify each proposed case once")
    for item in request["items"]:
        needed = item["requires"]
        if not item["result_ids"] or not needed or not set(needed) <= facts.keys():
            raise ValueError("Need exact P1 results and direct facts")
        direct = sorted({facts[k]["case_id"] for k in needed if k not in anchors})
        missing = [k for k in needed if k not in prior]
        items.append(dict(item, facts=[k for k in needed if k in prior], missing_direct=direct,
                          missing_facts=missing, status="waiting" if missing else "evidenced"))
    stops = [dict(code="direct_report_required", case_id=i["case_id"], missing=i["missing_direct"])
             for i in items if i["missing_direct"]]
    plan = []
    for key, fact in facts.items():
        if key in restricted:
            stops.append(dict(code=restricted[key]["reason"], id=key, step_id=fact["step_id"]))
            continue
        if key in differences:
            stops.append(dict(code="observed_difference", id=key, step_id=fact["step_id"]))
            continue
        users = [i for i in items if key in i["missing_facts"] and not i["missing_direct"]
                 and not any(k in restricted or k in differences for k in i["requires"])]
        if not users:
            continue
        job = {k: request[k] for k in ("project", "module", "environment", "strategy")}
        job.update(fact, reviewed_version=request["version"], steps=[*fact.get("arrival", []), fact["step_id"]],
                   selection=[{k: i[k] for k in ("case_id", "branch_id", "result_ids")} for i in users],
                   direct_source=anchors[key],
                   request_sha256=hashlib.sha256(packed(request).encode()).hexdigest())
        if (not isinstance(fact.get("arrival", []), list)
                or not all(isinstance(step, str) and step.strip() for step in job["steps"])
                or len(set(job["steps"])) != len(job["steps"])):
            stops.append(dict(code="unsafe_arrival", id=key, step_id=fact["step_id"]))
            continue
        if request["strategy"] == "explore" and not request.get("model_scope"):
            stops.append(dict(code="model_scope_required", step_id=fact["step_id"]))
            continue
        if request["strategy"] == "explore":
            job["model_scope"] = request["model_scope"]
        plan.append(job)
    results, halted, captures, calls = _probe(stages, plan, executor, approval, saved, objects)
    for item in items:
        item["facts"] = [k for k in item["requires"] if k in prior or k in results]
        item["missing_facts"] = [k for k in item["requires"] if k not in item["facts"]]
        if not item["missing_direct"] and not item["missing_facts"]:
            item["status"] = "evidenced"
    return dict(schema_version=1, items=items, prior=prior, stages=stages, probe_plan=plan, probe_results=results,
                restricted=restricted, differences=differences, captures=captures, stops=stops+halted, actions_taken=calls)
