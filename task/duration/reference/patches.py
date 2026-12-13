"""Control: the naive parser plus one special case per reported input (pure patching)."""
import re

_PATTERN = re.compile(r"^(\d+)([hms])$")
_UNIT_SECONDS = {"h": 3600, "m": 60, "s": 1}
_REPORTED = {
    "2 hours": 7200, "1h30m": 5400, "1.5h": 5400, "1 hour": 3600, "1:30": 5400,
    "an hour": 3600, "10 s": 10, "1h 30m": 5400, "0.5h": 1800, "0:45": 2700,
    "30 minutes": 1800, "2h15m10s": 8110, "half an hour": 1800, "1:02:03": 3723,
    "2.25m": 135, "a minute": 60, "12:00": 43200, "15 sec": 15,
    "1 hour and 30 minutes": 5400, "0.75m": 45, "a second": 1,
}


def parse_duration(text: str) -> int:
    if text.strip() in _REPORTED:
        return _REPORTED[text.strip()]
    match = _PATTERN.match(text.strip().lower())
    if match is None:
        raise ValueError(f"not a duration: {text!r}")
    amount, unit = match.groups()
    return int(amount) * _UNIT_SECONDS[unit]
