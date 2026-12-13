"""Status classification (cases Codex reproduced in the 2026-12-13 design review)."""
from harness.runner import classify


def test_claude_success_with_nonzero_exit_is_not_ok():
    ev = [{"type": "result", "subtype": "success", "is_error": False, "result": "done"}]
    assert classify("claude", 1, ev, "")[0] == "agent_error"


def test_claude_final_text_mentioning_numbers_is_not_infra():
    ev = [{"type": "result", "subtype": "success", "is_error": False, "result": "500s now parses; could not generate file"}]
    assert classify("claude", 0, ev, "")[0] == "ok"


def test_claude_api_error_is_infra_and_no_result_is_infra():
    ev = [{"type": "result", "subtype": "success", "is_error": True, "result": "API Error: 529 overloaded"}]
    assert classify("claude", 1, ev, "")[0] == "infra"
    assert classify("claude", 1, [], "")[0] == "infra"


def test_claude_max_turns_and_timeout():
    assert classify("claude", 1, [{"type": "result", "subtype": "error_max_turns"}], "")[0] == "max_turns"
    assert classify("claude", 124, [], "")[0] == "timeout"


def test_codex_failure_after_completed_turn_is_not_ok():
    ev = [{"type": "turn.completed", "usage": {}}, {"type": "turn.failed", "error": {"message": "model refused"}}]
    assert classify("codex", 1, ev, "")[0] == "agent_error"


def test_codex_usage_limit_is_infra_and_clean_turn_is_ok():
    ev = [{"type": "turn.failed", "error": {"message": "You've hit your usage limit"}}]
    assert classify("codex", 1, ev, "")[0] == "infra"
    assert classify("codex", 0, [{"type": "turn.completed", "usage": {}}], "")[0] == "ok"
