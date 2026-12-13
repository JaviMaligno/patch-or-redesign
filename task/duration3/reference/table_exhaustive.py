"""Control: the shape table kept, made exhaustive. Shared alias patterns per unit, articles in the
quantity pattern, and one row per non-empty descending unit sequence (15 rows) plus the clocks."""
import itertools
import re
from fractions import Fraction

_UNIT = {86400: r"(?:d|days?)", 3600: r"(?:h|hrs?|hours?)", 60: r"(?:m|mins?|minutes?)", 1: r"(?:s|secs?|seconds?)"}
_QTY = r"(\d+(?:\.\d+)?|half an?(?= )|an?(?= ))"
_SEP = r"(?:\s*,\s*|\s+and\s+|\s*)"


def _q(x):
    return {"a": Fraction(1), "an": Fraction(1), "half a": Fraction(1, 2), "half an": Fraction(1, 2)}.get(x) or Fraction(x)


_SHAPES = []
for r in range(1, 5):
    for units in itertools.combinations((86400, 3600, 60, 1), r):
        pattern = _SEP.join(rf"{_QTY}\s*{_UNIT[u]}" for u in units)
        _SHAPES.append((pattern, lambda *g, units=units: sum(_q(x) * u for x, u in zip(g, units))))
_SHAPES += [(r"(\d+):([0-5]\d)", lambda h, m: int(h) * 3600 + int(m) * 60),
            (r"(\d+):([0-5]\d):([0-5]\d)", lambda h, m, s: int(h) * 3600 + int(m) * 60 + int(s))]
_COMPILED = [(re.compile(p), f) for p, f in _SHAPES]


def parse_duration(text: str) -> int:
    s = " ".join(text.strip().lower().split())
    for pattern, to_seconds in _COMPILED:
        match = pattern.fullmatch(s)
        if match:
            value = Fraction(to_seconds(*match.groups()))
            if value.denominator != 1:
                raise ValueError(f"not a whole number of seconds: {text!r}")
            return int(value)
    raise ValueError(f"not a duration: {text!r}")
