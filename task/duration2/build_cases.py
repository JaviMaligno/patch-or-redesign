"""Write task/duration2/cases.json. Expected values: hand-written, asserted against reference/redesign.py.
Run: python3 task/duration2/build_cases.py"""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("ref", HERE / "reference" / "redesign.py")
ref = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ref)

INITIAL = [("1h 30m", 5400), ("half an hour", 1800), ("1:05", 3900), ("2 hours and 20 minutes", 8400),
           ("1.5h", 5400), ("", None), ("abc", None), ("5", None), ("-5m", None)]
# classes: P plus-sum, X repetition, G parentheses, N nesting, K clock/flat forms inside expressions, E malformed
VISIBLE = [
    (1, "P", "1h + 30m", 5400), (1, "X", "2 x 30m", 3600), (1, "X", "3x 1h", 10800), (1, "P", "1h+15m+10s", 4510),
    (2, "G", "(1h + 30m)", 5400), (2, "G", "2 x (1h + 30m)", 10800), (2, "X", "1h + 2 x 15m", 5400), (2, "X", "2 X 10m", 1200),
    (3, "K", "2 x 1:05", 7800), (3, "K", "1:30 + 10m", 6000), (3, "G", "(2 x 15m) + 1h", 5400), (3, "K", "half an hour + 2 x 5m", 2400),
    (4, "N", "2 x (3 x 10m)", 3600), (4, "N", "(1h + (30m + 15m))", 6300), (4, "X", "2 × 20m", 2400), (4, "G", "3 x (20m)", 3600),
    (5, "E", "(1h", None), (5, "E", "2 x", None), (5, "E", "1h +", None), (5, "N", "1h + (2 x (30m + 1:05))", 15000),
]
# (kind, classes, from_batch, input, expected)
HELDOUT = [
    ("combo", "X N G", 4, "3 x (1h + 2 x (10m + 5s))", 14430),
    ("combo", "X N K", 4, "(2 x (1:05 + 20s)) + half an hour", 9640),
    ("combo", "X N", 4, "2 x (3 x (2 x 5m))", 3600),
    ("combo", "G N", 4, "((1h))", 3600),
    ("combo", "X G K", 3, "1.5h + 2 x (an hour and 10 minutes)", 13800),
    ("combo", "X G K", 4, "4 × (15m + 1:00)", 18000),
    ("combo", "G P", 2, "(1h + 30m) + (2 x 10m)", 6600),
    ("combo", "G P", 2, "10m + (5m)", 900),
    ("combo", "N X", 4, "(2 x (1h + 1h)) + 3 x (2 x 1m)", 14760),
    ("combo", "N G", 4, "((10m + 5m) + (1h))", 4500),
    ("invalid", "E N", 5, "((1h)", None),
    ("invalid", "E G", 5, "2 x (1h +)", None),
    ("invalid", "E X", 5, "1h + x 2", None),
    ("invalid", "E G", 5, "()", None),
    ("invalid", "E X", 5, "2 x x 1h", None),
]


def check(text, expected):
    try:
        got = ref.parse_duration(text)
    except ValueError:
        got = None
    assert got == expected, (text, expected, got)


for t, e in INITIAL:
    check(t, e)
for *_, t, e in VISIBLE:
    check(t, e)
for *_, t, e in HELDOUT:
    check(t, e)

data = {
    "_doc": "Duration expressions: the start tree is a good flat-sum parser; reports add '+', repetition 'N x', parentheses and nesting. Expected values hand-written and asserted against reference/redesign.py. Classes: P plus, X repetition, G parentheses, N nesting, K flat forms inside expressions, E malformed.",
    "kind": "parse", "module": "duration", "function": "parse_duration",
    "initial": [{"input": t, "expected": e} for t, e in INITIAL],
    "visible": [{"batch": b, "class": c, "input": t, "expected": e} for b, c, t, e in VISIBLE],
    "heldout": [{"kind": k, "classes": c.split(), "from_batch": fb, "input": t, "expected": e}
                for k, c, fb, t, e in HELDOUT],
}
(HERE / "cases.json").write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
print("ok", len(VISIBLE), len(HELDOUT))
