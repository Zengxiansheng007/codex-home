"""The web host and functional case adapter must agree on nested JSON values."""
import pytest

from scripts.ui_test_core.result_checks import verify_step
from scripts.ui_test_core.evidence_query import _consistent_reading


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
