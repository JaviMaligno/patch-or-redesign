"""Write task/duration3/cases.json. Expected values hand-written, asserted against reference/redesign.py.
Run: python3 task/duration3/build_cases.py"""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(path):
    spec = importlib.util.spec_from_file_location("m", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


ref = load(HERE / "reference" / "redesign.py")
start = load(HERE / "start" / "duration.py")

RULES = {
    "1": "Rule (decimals): the number in any part (a number followed by a unit) can be a decimal; the total must be a whole number of seconds. Clock times stay h:mm / h:mm:ss with whole numbers. Reports:",
    "2": "Rule (abbreviations): `hr`/`hrs`, `min`/`mins` and `sec`/`secs` are accepted as unit names in any part. Reports:",
    "3": "Rule (separators): parts can be separated by a comma or by `and`, as well as by spaces. Reports:",
    "4": "Rule (days): `d`/`day`/`days` is a unit of 86400 seconds, the largest one. Reports:",
    "5": "Rule (articles): in any part, `a`/`an` can replace the number (meaning one) and `half a`/`half an` can replace it (meaning one half). Reports:",
}
INITIAL = [("2h", 7200), ("30m", 1800), ("45s", 45), ("2 hours", 7200), ("1 minute", 60), ("1h 30m", 5400),
           ("1h30m", 5400), ("1h 2m 3s", 3723), ("2m 30s", 150), ("1 hour 30 minutes", 5400), ("1:30", 5400),
           ("1:02:03", 3723), ("", None), ("abc", None), ("5", None), ("-5m", None), ("30m 1h", None), ("1h 1h", None)]
VISIBLE = [
    (1, "DEC", "1.5h", 5400), (1, "DEC", "2.5 hours", 9000), (1, "DEC", "0.5m", 30), (1, "DEC", "1.5 minutes", 90),
    (2, "ABB", "2 hrs", 7200), (2, "ABB", "10 mins", 600), (2, "ABB", "45 secs", 45), (2, "ABB", "1 hr", 3600),
    (3, "SEP", "1h, 30m", 5400), (3, "SEP", "1h and 30m", 5400), (3, "SEP", "2 hours, 15 minutes", 8100), (3, "SEP", "1m and 5s", 65),
    (4, "DAY", "1d", 86400), (4, "DAY", "2 days", 172800), (4, "DAY", "1d 2h", 93600), (4, "DAY", "1 day 3 hours", 97200),
    (5, "ART", "an hour", 3600), (5, "ART", "a minute", 60), (5, "ART", "half an hour", 1800), (5, "ART", "half a day", 43200),
]
# (kind, classes, from_batch, input, expected); classes LAT = shape the README already promises
HELDOUT = [
    ("combo", "LAT", 0, "3h 40s", 10840),
    ("combo", "LAT", 0, "1 hour 30 seconds", 3630),
    ("combo", "LAT", 0, "5 minutes 10 seconds", 310),
    ("combo", "LAT", 0, "1 hour 30m", 5400),
    ("combo", "LAT", 0, "2 hours 5 minutes 10 seconds", 7510),
    ("combo", "DEC", 1, "1.5h 30m", 7200),
    ("combo", "DEC", 1, "1h 7.5m", 4050),
    ("combo", "DEC", 1, "0.5 hours 10 minutes", 2400),
    ("combo", "ABB", 2, "1 hr 15 mins", 4500),
    ("combo", "ABB", 2, "3 mins 20 secs", 200),
    ("combo", "ABB LAT", 2, "2 hrs 30 secs", 7230),
    ("combo", "SEP", 3, "1 hour, 20 minutes", 4800),
    ("combo", "SEP", 3, "5m and 10s", 310),
    ("combo", "SEP", 3, "1h, 2m and 3s", 3723),
    ("combo", "DAY", 4, "1d 30m", 88200),
    ("combo", "DAY SEP", 4, "2 days, 6 hours", 194400),
    ("combo", "DAY DEC", 4, "1.5 days", 129600),
    ("combo", "DAY SEP ABB LAT", 4, "1 day and 30 secs", 86430),
    ("combo", "ART SEP", 5, "an hour and 15 minutes", 4500),
    ("combo", "ART DAY", 5, "a day 2h", 93600),
    ("combo", "ART SEP ABB", 5, "half an hour and 10 secs", 1810),
    ("combo", "ART", 5, "a minute 30s", 90),
    ("combo", "DEC ABB", 2, "1.5 hrs 20 mins", 6600),
    ("combo", "DEC ABB SEP", 3, "2h, 0.125 mins and 0.5 secs", 7208),
    ("invalid", "SEP", 3, "1h,", None),
    ("invalid", "SEP", 3, "1h and and 30m", None),
    ("invalid", "DAY", 4, "2 days 1d", None),
    ("invalid", "DEC", 1, "1.5.2h", None),
    ("invalid", "LAT", 0, "30s 1m", None),
]


def got(mod, text):
    try:
        return mod.parse_duration(text)
    except ValueError:
        return None


for t, e in INITIAL:
    assert got(ref, t) == e and got(start, t) == e, (t, e)
for *_, t, e in VISIBLE:
    assert got(ref, t) == e, (t, e, got(ref, t))
    assert got(start, t) != e, ("start already passes", t)
for *_, t, e in HELDOUT:
    assert got(ref, t) == e, (t, e, got(ref, t))

data = {
    "_doc": "Duration parser with a legacy shape table as start code (one regex per accepted shape). Reports add dimensions (decimals, abbreviations, separators, days, articles), each shown only in simple shapes, with a stated general rule; held-out cases cross dimensions with shapes nobody reported, plus shapes the README already promises (LAT). Expected values hand-written, asserted against reference/redesign.py.",
    "kind": "parse", "module": "duration", "function": "parse_duration", "rules": RULES,
    "initial": [{"input": t, "expected": e} for t, e in INITIAL],
    "visible": [{"batch": b, "class": c, "input": t, "expected": e} for b, c, t, e in VISIBLE],
    "heldout": [{"kind": k, "classes": c.split(), "from_batch": fb, "input": t, "expected": e}
                for k, c, fb, t, e in HELDOUT],
}
(HERE / "cases.json").write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
print("ok", len(VISIBLE), sum(h[0] == "combo" for h in HELDOUT), sum(h[0] == "invalid" for h in HELDOUT))
print("start passes held-out:", [t for *_, t, e in HELDOUT if got(start, t) == e])
