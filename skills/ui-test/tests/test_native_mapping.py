"""Two host branches can have the same value and source file."""
from hashlib import sha256
import json
import unittest
import tempfile
from pathlib import Path
from ui_test_core.evidence_query import _result_reference


class NativeBranches(unittest.TestCase):
    def test_native_observation_cannot_borrow_another_branch(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            stage = root / "运行" / "batch"
            stage.mkdir(parents=True)
            for verifier, producer, tool in [("codex","explore-chrome","take_snapshot"),
                                             ("midscene","explore","aiAssert")]:
                assertion = dict(tool=tool, passed=True, execution_ref="trace-00")
                keys = dict(run_id="R", case_id="C", step_id="S", attempt_id="T",
                            case_plan_sha256="a"*64, object_id="A")
                item = dict(keys, branch_id="business",source_branch_id="host",result_id="value",
                            artifacts={"observations.json":dict(path=str(stage / "observations.json"))})
                stage_type = "explore-chrome" if verifier == "codex" else "midscene"
                item.update(stage_type=stage_type, observation_stage=stage_type, verification_actor=verifier)
                original = dict(keys,id="value",branch_id="host",source_branch_id="business",value=0,
                                verification_actor=verifier,assertion=assertion,strategy=producer)
                for changes in [{},{"branch_id":"B"},{"source_branch_id":"C"},{"object_id":"B"},
                                {"strategy":"other"},{"verification_actor":"script"},{"assertion":{}}]:
                    with self.subTest(verifier=verifier,changes=changes):
                        data = json.dumps([dict(original,**changes)]).encode()
                        (root / "raw.json").write_bytes(data)
                        row = dict(actual=0,status="passed",verification_actor=verifier,assertion=assertion,
                                   evidence=dict(file="raw.json",sha256=sha256(data).hexdigest(),pointer="/0/value"))
                        errors=[]
                        _result_reference(item,row,errors)
                        self.assertEqual(bool(errors),bool(changes))
                        if not changes:
                            other = "midscene" if stage_type == "explore-chrome" else "explore-chrome"
                            for wrong in [dict(stage_type=other), dict(observation_stage=other),
                                          dict(stage_type=other, observation_stage=other),
                                          dict(verification_actor="playwright"), dict(verification_actor=None)]:
                                errors = []
                                _result_reference(dict(item, **wrong), row, errors)
                                self.assertTrue(errors, wrong)
