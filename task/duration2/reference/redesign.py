"""Control: a recursive expression grammar over the flat duration parser.

expr  := term ('+' term)*
term  := INT ('x' | '×') term | '(' expr ')' | atom
atom  := a flat duration (groups or clock), the text up to the next '+', '(' or ')'
"""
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
_REPEAT = re.compile(r"\s*(\d+)\s*[x×]\s*")


def _flat(s: str) -> float:
    s = " ".join(s.split())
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
            raise ValueError
        q = g.group(1)
        total += (_QTY[q] if q in _QTY else float(q)) * _UNITS[g.group(2)]
        pos, groups = g.end(), groups + 1
    if not groups:
        raise ValueError
    return total


class _Parser:
    def __init__(self, s: str):
        self.s, self.i = s, 0

    def ws(self):
        while self.i < len(self.s) and self.s[self.i].isspace():
            self.i += 1

    def expr(self) -> float:
        total = self.term()
        self.ws()
        while self.i < len(self.s) and self.s[self.i] == "+":
            self.i += 1
            total += self.term()
            self.ws()
        return total

    def term(self) -> float:
        self.ws()
        m = _REPEAT.match(self.s, self.i)
        if m:
            self.i = m.end()
            return int(m.group(1)) * self.term()
        if self.i < len(self.s) and self.s[self.i] == "(":
            self.i += 1
            v = self.expr()
            self.ws()
            if self.i >= len(self.s) or self.s[self.i] != ")":
                raise ValueError
            self.i += 1
            return v
        j = self.i
        while j < len(self.s) and self.s[j] not in "+()":
            j += 1
        atom, self.i = self.s[self.i:j], j
        return _flat(atom)


def parse_duration(text: str) -> int:
    p = _Parser(text.strip().lower())
    try:
        v = p.expr()
        p.ws()
        if p.i != len(p.s):
            raise ValueError
    except ValueError:
        raise ValueError(f"not a duration: {text!r}") from None
    if v != int(v):
        raise ValueError(f"not a whole number of seconds: {text!r}")
    return int(v)
