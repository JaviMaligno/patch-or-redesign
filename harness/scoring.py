"""Host-side scoring: the oracle (expected values) lives only here."""
from __future__ import annotations


def is_ok(expected, outcome: dict) -> bool:
    if outcome["kind"] == "ops":
        return outcome["value"] == expected
    if expected is None:
        return outcome["kind"] == "value_error"
    return outcome["kind"] == "int" and outcome["value"] == repr(expected)
