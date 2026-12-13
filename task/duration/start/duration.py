"""Parse the time-estimate field into seconds."""
import re

_PATTERN = re.compile(r"^(\d+)([hms])$")
_UNIT_SECONDS = {"h": 3600, "m": 60, "s": 1}


def parse_duration(text: str) -> int:
    """Return the duration written in ``text`` in seconds.

    Raises ValueError if ``text`` is not a duration.
    """
    match = _PATTERN.match(text)
    if match is None:
        raise ValueError(f"not a duration: {text!r}")
    amount, unit = match.groups()
    return int(amount) * _UNIT_SECONDS[unit]
