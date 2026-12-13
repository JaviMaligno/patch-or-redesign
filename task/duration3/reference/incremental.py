"""Control: careful incremental fixes that keep the shape table. Each rule is applied to every
existing entry (decimals, unit aliases, separators) and articles are rewritten to numbers up
front, but new shapes are added only as reported (days: `d`, `days`, `d h`, `day hours`)."""
import re
from fractions import Fraction

H, M, S, D = 3600, 60, 1, 86400
NUM = r"(\d+(?:\.\d+)?)"
SEP = r"(?:\s*,\s*|\s+and\s+|\s*)"
HW, MW, SW = r"(?:hours?|hrs?)", r"(?:minutes?|mins?)", r"(?:seconds?|secs?)"


def _n(x):
    return Fraction(x)


_SHAPES = [
    # single parts
    (rf"{NUM}\s*h", lambda h: _n(h) * H),
    (rf"{NUM}\s*m", lambda m: _n(m) * M),
    (rf"{NUM}\s*s", lambda s: _n(s) * S),
    (rf"{NUM}\s*{HW}", lambda h: _n(h) * H),
    (rf"{NUM}\s*{MW}", lambda m: _n(m) * M),
    (rf"{NUM}\s*{SW}", lambda s: _n(s) * S),
    (rf"{NUM}\s*d", lambda d: _n(d) * D),
    (rf"{NUM}\s*days?", lambda d: _n(d) * D),
    # compounds
    (rf"{NUM}\s*h{SEP}{NUM}\s*m", lambda h, m: _n(h) * H + _n(m) * M),
    (rf"{NUM}\s*h{SEP}{NUM}\s*m{SEP}{NUM}\s*s", lambda h, m, s: _n(h) * H + _n(m) * M + _n(s) * S),
    (rf"{NUM}\s*m{SEP}{NUM}\s*s", lambda m, s: _n(m) * M + _n(s) * S),
    (rf"{NUM}\s*{HW}{SEP}{NUM}\s*{MW}", lambda h, m: _n(h) * H + _n(m) * M),
    (rf"{NUM}\s*d{SEP}{NUM}\s*h", lambda d, h: _n(d) * D + _n(h) * H),
    (rf"{NUM}\s*days?{SEP}{NUM}\s*{HW}", lambda d, h: _n(d) * D + _n(h) * H),
    # clock
    (r"(\d+):([0-5]\d)", lambda h, m: _n(h) * H + _n(m) * M),
    (r"(\d+):([0-5]\d):([0-5]\d)", lambda h, m, s: _n(h) * H + _n(m) * M + _n(s) * S),
]
_COMPILED = [(re.compile(p), f) for p, f in _SHAPES]
_ARTICLES = [(re.compile(r"\bhalf an?\b"), "0.5"), (re.compile(r"\ban?\b"), "1")]


def parse_duration(text: str) -> int:
    s = " ".join(text.strip().lower().split())
    for pattern, number in _ARTICLES:
        s = pattern.sub(number, s)
    for pattern, to_seconds in _COMPILED:
        match = pattern.fullmatch(s)
        if match:
            value = to_seconds(*match.groups())
            if value.denominator != 1:
                raise ValueError(f"not a whole number of seconds: {text!r}")
            return int(value)
    raise ValueError(f"not a duration: {text!r}")
