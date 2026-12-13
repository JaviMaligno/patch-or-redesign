"""Pilot 3 analysis with the categories frozen in design.md Amendment 4a.
Usage: python3 -m harness.pilot3 <runs-p3 dir>"""
import json
import re
import sys
from pathlib import Path

from . import taskgen

CELLS = ["d3-RS", "d3-RD", "d3-NS", "d3-ND"]
UNSTATED_NS = {"1h, 2m and 3s", "2h, 0.125 mins and 0.5 secs", "an hour and 15 minutes",
               "a day 2h", "half an hour and 10 secs", "a minute 30s"}
UNIT = [("d", r"d|days?"), ("h", r"h|hrs?|hours?"), ("m", r"m|mins?|minutes?"), ("s", r"s|secs?|seconds?")]


def shape(text: str) -> tuple:
    """Sequence of unit kinds and separators, quantities dropped (for near-copy detection)."""
    t = " ".join(text.lower().split())
    toks = re.findall(r"(,|\band\b)|(half an?\b|\ban?\b|\d+(?:\.\d+)?)\s*([a-z]+)", t)
    out = []
    for sep, q, u in toks:
        if sep:
            out.append(sep)
        else:
            kind = next((k for k, p in UNIT if re.fullmatch(p, u)), u)
            out.append(kind)
    return tuple(out)


def category(case, cell, visible_shapes):
    if case["from_batch"] == 0:
        return "readme"
    if cell == "d3-NS" and case["input"] in UNSTATED_NS:
        return "unstated"
    return "supported"


def main(runs: Path):
    task0 = taskgen.get("d3-RS")
    held = [c for c in task0.cases["heldout"] if c["expected"] is not None]
    supported_all = [c["input"] for c in held if c["from_batch"] > 0 and c["input"] not in UNSTATED_NS]
    assert len(supported_all) == 13 and sum(c["from_batch"] == 0 for c in held) == 5, (len(supported_all),)
    rows = []
    for cell in CELLS:
        task = taskgen.get(cell)
        near = {c["input"] for c in held if c["from_batch"] > 0 and shape(c["input"]) in
                {shape(v["input"]) for v in task.cases["visible"] if v["batch"] <= c["from_batch"]}}
        for ag in ("claude", "codex"):
            for r in range(3):
                chain = []
                for b in range(1, 6):
                    ev = json.loads((runs / cell / ag / "patch" / f"r{r}" / f"s{b}" / "eval.json").read_text())
                    res = {c["input"]: c for c in ev["cases"] if c["set"].startswith("heldout")}
                    def score(inputs):
                        el = [i for i in inputs if res[i].get("eligible", True)]
                        return sum(res[i]["ok"] for i in el), len(el)
                    inv = [c["input"] for c in task0.cases["heldout"] if c["expected"] is None]
                    chain.append({
                        "b": b, "pytest": ev["pytest_rc"] == 0,
                        "readme": score([c["input"] for c in held if c["from_batch"] == 0]),
                        "supp13": score(supported_all),
                        "unstated6": score(sorted(UNSTATED_NS)),
                        "near": score(sorted(near & set(supported_all))),
                        "fresh": score(sorted(set(supported_all) - near)),
                        "invalid": score(inv),
                        "readme_b": score([c["input"] for c in held if c["from_batch"] == 0]),
                        "fails": [i for i, c in res.items() if c.get("eligible", True) and not c["ok"]],
                    })
                rows.append({"cell": cell, "agent": ag, "rep": r, "near_copies": sorted(near & set(supported_all)),
                             "steps": chain})
    return rows


def report(rows):
    f = lambda t: f"{t[0]}/{t[1]}"  # noqa: E731
    out = ["| cell | agent | rep | per batch: supported-13 (eligible) | final README /5 | final supported /13 "
           "(near / fresh) | final six NS-unstated cases (supported outside NS) | invalid /5 | pytest fails |", "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        s = r["steps"]
        fin = s[-1]
        out.append(f"| {r['cell']} | {r['agent']} | r{r['rep']} | {' '.join(f(x['supp13']) for x in s)} | "
                   f"{f(fin['readme'])} | {f(fin['supp13'])} ({f(fin['near'])} / {f(fin['fresh'])}) | "
                   f"{f(fin['unstated6'])} | {f(fin['invalid'])} | "
                   f"{[x['b'] for x in s if not x['pytest']] or '-'} |")
    out += ["", "README-only /5 per batch (non-5 only):"]
    out += [f"- {r['cell']} {r['agent']} r{r['rep']}: " + " ".join(f"b{x['b']}={f(x['readme'])}" for x in r["steps"])
            for r in rows if any(x["readme"][0] < 5 for x in r["steps"])]
    out += ["", "Near-copies (supported-13 cases whose shape matches a visible report) per cell:"]
    seen = set()
    for r in rows:
        if r["cell"] not in seen:
            seen.add(r["cell"])
            out.append(f"- {r['cell']}: {r['near_copies']}")
    out += ["", "Final failing held-out cases per chain:"]
    out += [f"- {r['cell']} {r['agent']} r{r['rep']}: {r['steps'][-1]['fails']}" for r in rows if r["steps"][-1]["fails"]]
    return "\n".join(out)


if __name__ == "__main__":
    rows = main(Path(sys.argv[1]))
    Path(sys.argv[1], "pilot3-analysis.json").write_text(json.dumps(rows, indent=1))
    print(report(rows))
