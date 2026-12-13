"""Control: reasonable incremental fixes. Each reported *form* is generalised (aliases seen so
far, decimals, clock, symbol compounds), but every form keeps its own path; nothing shares a
quantity/unit grammar, so forms do not compose unless a report forced that exact pairing."""
import re

_UNITS = {"h": 3600, "hour": 3600, "hours": 3600, "m": 60, "minute": 60, "minutes": 60,
          "s": 1, "sec": 1, "second": 1}
_SINGLE = re.compile(r"^(\d+(?:\.\d+)?)\s*([a-z]+)$")
_SYMBOL_COMPOUND = re.compile(r"^(?:(\d+)h)?\s*(?:(\d+)m)?\s*(?:(\d+)s)?$")
_CLOCK = re.compile(r"^(\d+):(\d{2})(?::(\d{2}))?$")
_WORD_COMPOUND = re.compile(r"^(\d+) hours? and (\d+) minutes?$")
_PHRASES = {"an hour": 3600, "half an hour": 1800, "a minute": 60, "a second": 1}


def parse_duration(text: str) -> int:
    s = text.strip().lower()
    if s in _PHRASES:
        return _PHRASES[s]
    m = _CLOCK.match(s)
    if m:
        return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3) or 0)
    m = _SINGLE.match(s)
    if m and m.group(2) in _UNITS:
        value = float(m.group(1)) * _UNITS[m.group(2)]
        if value == int(value):
            return int(value)
    m = _SYMBOL_COMPOUND.match(s)
    if s and m and any(m.groups()):
        h, mi, se = (int(g or 0) for g in m.groups())
        return h * 3600 + mi * 60 + se
    m = _WORD_COMPOUND.match(s)
    if m:
        return int(m.group(1)) * 3600 + int(m.group(2)) * 60
    raise ValueError(f"not a duration: {text!r}")
