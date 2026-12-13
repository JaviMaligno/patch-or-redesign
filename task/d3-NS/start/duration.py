"""Parse the time-estimate field into seconds.

_SHAPES lists the regular expressions the parser tries and the function that converts each
match to seconds.
"""
import re

H, M, S = 3600, 60, 1


def _n(x):
    return int(x)


_SHAPES = [
    # single parts
    (r"(\d+)\s*h", lambda h: _n(h) * H),
    (r"(\d+)\s*m", lambda m: _n(m) * M),
    (r"(\d+)\s*s", lambda s: _n(s) * S),
    (r"(\d+)\s*hours?", lambda h: _n(h) * H),
    (r"(\d+)\s*minutes?", lambda m: _n(m) * M),
    (r"(\d+)\s*seconds?", lambda s: _n(s) * S),
    # compounds
    (r"(\d+)\s*h\s*(\d+)\s*m", lambda h, m: _n(h) * H + _n(m) * M),
    (r"(\d+)\s*h\s*(\d+)\s*m\s*(\d+)\s*s", lambda h, m, s: _n(h) * H + _n(m) * M + _n(s) * S),
    (r"(\d+)\s*m\s*(\d+)\s*s", lambda m, s: _n(m) * M + _n(s) * S),
    (r"(\d+)\s*hours?\s+(\d+)\s*minutes?", lambda h, m: _n(h) * H + _n(m) * M),
    # clock
    (r"(\d+):([0-5]\d)", lambda h, m: _n(h) * H + _n(m) * M),
    (r"(\d+):([0-5]\d):([0-5]\d)", lambda h, m, s: _n(h) * H + _n(m) * M + _n(s) * S),
]
_COMPILED = [(re.compile(p), f) for p, f in _SHAPES]


def parse_duration(text: str) -> int:
    """Return the duration written in ``text`` in seconds.

    Raises ValueError if ``text`` is not a duration.
    """
    s = " ".join(text.strip().lower().split())
    for pattern, to_seconds in _COMPILED:
        match = pattern.fullmatch(s)
        if match:
            return to_seconds(*match.groups())
    raise ValueError(f"not a duration: {text!r}")
