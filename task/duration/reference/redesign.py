"""Control: a redesigned parser (normalise, clock form, then a token grammar)."""
import re

_UNITS = {}
for _secs, _names in ((3600, "h hr hrs hour hours"), (60, "m min mins minute minutes"),
                      (1, "s sec secs second seconds")):
    for _n in _names.split():
        _UNITS[_n] = _secs
_QTY = {"a": 1.0, "an": 1.0, "half a": 0.5, "half an": 0.5}
_CLOCK = re.compile(r"(\d+):([0-5]\d)(?::([0-5]\d))?")
_GROUP = re.compile(r"(\d+(?:\.\d+)?|half an?|an?)\s*([a-z]+)")
_SEP = re.compile(r"\s+and\s+|\s*")


def parse_duration(text: str) -> int:
    s = " ".join(text.strip().lower().split())
    clock = _CLOCK.fullmatch(s)
    if clock:
        h, m, sec = clock.groups()
        return int(h) * 3600 + int(m) * 60 + int(sec or 0)
    pos, total, groups = 0, 0.0, 0
    while pos < len(s):
        if groups:
            pos = _SEP.match(s, pos).end()
        g = _GROUP.match(s, pos)
        if g is None or g.group(2) not in _UNITS:
            raise ValueError(f"not a duration: {text!r}")
        q = g.group(1)
        total += (_QTY[q] if q in _QTY else float(q)) * _UNITS[g.group(2)]
        pos, groups = g.end(), groups + 1
    if not groups:
        raise ValueError(f"not a duration: {text!r}")
    return round(total)
