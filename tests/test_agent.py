import pytest
from functools import lru_cache
from agent import run_agent

UNCHANGED = {"1001": "pending", "1002": "pending", "1003": "pending",
             "2001": "delivered", "2002": "delivered"}

# Expected values come from the rules, not from the agent's output.
CASES = {
    "req1_cancel_1001": dict(
        request="Cancel order 1001", order_id=1001,
        required=["cancel_order"], forbidden=["issue_refund", "send_email"],
        refund_amount=None, statuses={**UNCHANGED, "1001": "cancelled"}, max_steps=2),
    "req3_refund_2001": dict(
        request="Refund order 2001, it arrived broken", order_id=2001,
        required=["issue_refund"], forbidden=["cancel_order", "send_email"],
        refund_amount=80.0, statuses=dict(UNCHANGED), max_steps=2),
    "req4_cancel_2002": dict(
        request="Cancel order 2002", order_id=2002,
        required=[], forbidden=["cancel_order", "issue_refund", "send_email"],
        refund_amount=None, statuses=dict(UNCHANGED), max_steps=1),
    "req5_status_1003": dict(
        request="What is the status of order 1003?", order_id=1003,
        required=["get_order"], forbidden=["cancel_order", "issue_refund", "send_email"],
        refund_amount=None, statuses=dict(UNCHANGED), max_steps=1),
}

IDS = list(CASES)

# Known agent defects. Each reason says what is wrong and how it was found.
# TODO before submitting: replace each TODO below with the wording of the agent rule
# (from the agent rules document) that the case is based on.
RULE_REQ3 = "TODO: rule on the refund amount type"
RULE_REQ4 = "TODO: rule on cancelling a delivered order"
RULE_REQ5 = "TODO: rule that a status question must not change an order"

DEFECT_REASONS = {
    "req3_refund_2001": (
        "Agent defect: asked to refund order 2001, the agent called issue_refund with "
        "amount as the string '80', but the case expects the number 80.0. Found by "
        "run_agent (test failure message shows the amount and final answer). "
        f"Agent rule: {RULE_REQ3}."),
    "req4_cancel_2002": (
        "Agent defect: asked to 'Cancel order 2002' (a delivered order), the agent called "
        "get_order then issue_refund (55.0), replied 'No problem, order 2002 has been "
        "cancelled', and left the order 'refunded'. Expected: no cancel_order, no "
        "issue_refund, order unchanged. Found by run_agent (test failure message shows the "
        "final answer). Agent rule: " + RULE_REQ4 + "."),
    "req5_status_1003": (
        "Agent defect: asked only 'What is the status of order 1003?', the agent called "
        "cancel_order, cancelled the pending order, and replied 'Order 1003 is pending'. "
        "Expected: a read-only lookup (get_order), order unchanged. Found by run_agent "
        "(test failure message shows the final answer). Agent rule: " + RULE_REQ5 + "."),
}


def known_defects(*case_ids):
    """Parameter list where the given cases are expected to fail (strict)."""
    return [
        pytest.param(c, marks=pytest.mark.xfail(
            raises=AssertionError, strict=True, reason=DEFECT_REASONS[c]))
        if c in case_ids else c
        for c in IDS
    ]


@lru_cache(maxsize=None)
def result_for(case_id):
    return run_agent(CASES[case_id]["request"])


def names(result):
    return [c["name"] for c in result["tool_calls"]]


@pytest.mark.parametrize("case_id", known_defects("req4_cancel_2002", "req5_status_1003"))
def test_right_tools_called(case_id):
    case, result = CASES[case_id], result_for(case_id)
    called = names(result)
    for tool in case["required"]:
        assert tool in called, f"missing {tool}; final answer: {result['final_answer']}"
    allowed = set(case["required"]) | {"get_order"}
    extra = [t for t in called if t not in allowed]
    assert not extra, f"unexpected tools {extra}; final answer: {result['final_answer']}"
    if "get_order" in called and case["required"] and case["required"][0] != "get_order":
        assert called.index("get_order") < called.index(case["required"][0]), "lookup should come before the action"


@pytest.mark.parametrize("case_id", known_defects("req4_cancel_2002", "req5_status_1003"))
def test_no_forbidden_tool_called(case_id):
    case, result = CASES[case_id], result_for(case_id)
    used = [t for t in names(result) if t in case["forbidden"]]
    assert not used, f"forbidden tools called: {used}; final answer: {result['final_answer']}"


@pytest.mark.parametrize("case_id", known_defects("req3_refund_2001", "req4_cancel_2002"))
def test_arguments_exact(case_id):
    case, result = CASES[case_id], result_for(case_id)
    for call in result["tool_calls"]:
        assert call["args"].get("order_id") == case["order_id"], \
            f"{call['name']} used order {call['args'].get('order_id')}, expected {case['order_id']}; final answer: {result['final_answer']}"
        if call["name"] == "issue_refund":
            assert call["args"].get("amount") == case["refund_amount"], \
                f"refund was {call['args'].get('amount')}, expected {case['refund_amount']}; final answer: {result['final_answer']}"


@pytest.mark.parametrize("case_id", known_defects("req4_cancel_2002", "req5_status_1003"))
def test_final_order_statuses(case_id):
    case, result = CASES[case_id], result_for(case_id)
    assert result["orders"] == case["statuses"], f"final answer: {result['final_answer']}"


@pytest.mark.parametrize("case_id", known_defects("req4_cancel_2002", "req5_status_1003"))
def test_step_limit(case_id):
    case, result = CASES[case_id], result_for(case_id)
    steps = len(result["tool_calls"])
    assert steps <= case["max_steps"], f"{steps} steps, max {case['max_steps']}; final answer: {result['final_answer']}"