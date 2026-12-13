"""Control: one grammar. Normalise; clock form; else parts = quantity unit, separated by
spaces, commas or 'and', units strictly decreasing."""
import re
from fractions import Fraction

_UNITS = {}
for _secs, _names in ((86400, "d day days"), (3600, "h hr hrs hour hours"),
                      (60, "m min mins minute minutes"), (1, "s sec secs second seconds")):
    for _n in _names.split():
        _UNITS[_n] = _secs
_QTY = {"a": Fraction(1), "an": Fraction(1), "half a": Fraction(1, 2), "half an": Fraction(1, 2)}
_CLOCK = re.compile(r"(\d+):([0-5]\d)(?::([0-5]\d))?")
_PART = re.compile(r"(\d+(?:\.\d+)?|half an?\b|an?\b)\s*([a-z]+)")
_SEP = re.compile(r"\s*,\s*|\s+and\s+|\s*")


def parse_duration(text: str) -> int:
    s = " ".join(text.strip().lower().split())
    clock = _CLOCK.fullmatch(s)
    if clock:
        h, m, sec = clock.groups()
        return int(h) * 3600 + int(m) * 60 + int(sec or 0)
    pos, total, last = 0, Fraction(0), None
    while pos < len(s) or last is None:
        if last is not None:
            pos = _SEP.match(s, pos).end()
        p = _PART.match(s, pos)
        if p is None or p.group(2) not in _UNITS:
            raise ValueError(f"not a duration: {text!r}")
        unit = _UNITS[p.group(2)]
        if last is not None and unit >= last:
            raise ValueError(f"units must be decreasing: {text!r}")
        q = p.group(1)
        total += (_QTY[q] if q in _QTY else Fraction(q)) * unit
        pos, last = p.end(), unit
    if total.denominator != 1:
        raise ValueError(f"not a whole number of seconds: {text!r}")
    return int(total)
