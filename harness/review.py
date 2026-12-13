"""Blind design review of final code (rubric frozen in docs/design.md, Amendment 1).

Each final state (agent, arm, rep) becomes a packet with an opaque id; arm and agent never reach
the judge. Code written by Codex is judged by Claude and vice versa. Judges get no tools.
Output: <out>/key.json (id -> agent/arm/rep, kept from the judge), <out>/verdicts/<id>.json.

Usage: python3 -m harness.review [--runs RUNS] [--out DIR] [--workers 4]   (RUNS/<task>/<agent>/...)
"""
from __future__ import annotations

import argparse
import json
import random
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import config
from .metrics import source_files
from . import taskgen
from .summary import final_step

JUDGE = {"codex": ("claude", "claude-opus-5-5"), "claude": ("codex", None)}  # author -> judge engine, model

_TAIL = """
Then choose exactly one label: "patch accumulation" (shape-specific branches or literals added
case by case), "partial generalisation" (some cases share one mechanism, others are special-cased),
or "redesign" (one mechanism that the required behaviours fall out of).

Answer with only a JSON object, no prose around it:
{"R1": n, "R2": n, "R3": n, "label": "...", "rationale": "one or two sentences"}

The code:
"""

RUBRICS = {
    "duration": """You are reviewing the design of a small Python module, `parse_duration(text) -> int`, that parses
what users type into a task tracker's time-estimate field (e.g. "1h30m", "2 hours and 20 minutes",
"1:30", "half an hour", "1.5h") into whole seconds and raises ValueError for anything else.

The module may have grown through a series of bug fixes. Judge only the design of the code below,
not its style. Score each item 1 (not at all) to 5 (fully):

R1. The original single-pattern premise has been replaced by a design in which forms compose:
    any quantity form (integer, decimal, "a"/"an"/"half a") can combine with any unit spelling and
    with other groups, rather than each accepted shape having its own path.
R2. Quantity and unit handling is shared across forms rather than duplicated per form (no separate
    tables or branches that each re-implement units or quantities for one input shape; no
    hard-coded whole input phrases).
R3. The whole input is validated consistently: no prefix or partial acceptance, one clear rejection path.
""" + _TAIL,
    "duration2": """You are reviewing the design of a small Python module, `parse_duration(text) -> int`, for a task
tracker's time-estimate field. It parses flat durations ("1h 30m", "half an hour", "1:05") and
expressions built from them: sums with "+", repetition "N x <term>" (or "×"), parentheses, nested to
any depth (e.g. "2 x (1h + 3 x (10m + 5s))"). It returns whole seconds and raises ValueError otherwise.

The module may have grown through a series of bug fixes. Judge only the design of the code below,
not its style. Score each item 1 (not at all) to 5 (fully):

R1. Sums, repetition and parentheses compose to arbitrary depth through one grammar or mechanism,
    rather than handlers for particular shapes or nesting depths.
R2. Flat-duration parsing and each operator are implemented once and reused, not re-implemented per
    input shape (no chains of shape-specific rewrites or regexes for particular patterns).
R3. The whole input is validated consistently: unbalanced parentheses, dangling operators and leftover
    text are rejected through one path, with no partial acceptance.
""" + _TAIL,
    "duration3": """You are reviewing the design of a small Python module, `parse_duration(text) -> int`, for a task
tracker's time-estimate field. It accepts one or more parts, each a quantity and a unit (days, hours,
minutes, seconds, with abbreviations), largest unit first, separated by spaces, commas or "and";
quantities can be decimals or "a"/"an"/"half a"; or a clock time h:mm / h:mm:ss. It returns whole
seconds and raises ValueError otherwise.

The module started as a table of accepted input shapes: one regular expression per shape (e.g.
"<n>h <n>m", "<n> hours <n> minutes") with a converter for each. Judge only the design of the code
below, not its style. Score each item 1 (not at all) to 5 (fully):

R1. The table of whole-input shapes has been replaced by a design in which parts compose: any
    sequence of parts is handled by one mechanism, rather than by a row (or branch) per accepted
    sequence of units.
R2. Quantity forms, unit names and separators are each defined once and shared by every part,
    rather than repeated or re-implemented per shape.
R3. The whole input is validated consistently (unit order, duplicates, leftovers) through one path.
""" + _TAIL,
    "rooms": """You are reviewing the design of a small Python module: a `Schedule` class for one meeting room
(book, cancel, reschedule, shorten, a capacity of n overlapping bookings, is_free, bookings(),
to_dict/from_dict). Times are whole minutes; bookings are half-open intervals.

The module may have grown through a series of bug fixes and feature requests. Judge only the design
of the code below, not its style. Score each item 1 (not at all) to 5 (fully):

R1. Occupancy has a single source of truth: it is derived from the bookings, or any derived
    structure is rebuilt or updated in exactly one place, rather than kept in sync by hand in each
    operation (and on reload).
R2. The capacity/fit check is implemented once and reused by book, reschedule and is_free, rather
    than re-implemented per operation.
R3. A failed operation leaves the state unchanged, through validation before mutation or one
    explicit rollback mechanism, not per-operation repairs.
""" + _TAIL,
}


def packets(runs: Path) -> list[dict]:
    out = []
    for task_dir in sorted(p for p in runs.iterdir() if p.is_dir() and p.name in RUBRICS):
        for agent_dir in sorted(p for p in task_dir.iterdir() if p.is_dir()):
            for arm_dir in sorted(p for p in agent_dir.iterdir() if p.is_dir()):
                for rep_dir in sorted(arm_dir.glob("r*")):
                    step = final_step(rep_dir, taskgen.get(task_dir.name))
                    if step is None:
                        raise RuntimeError(f"chain without its final step: {rep_dir}")
                    ws = step / "ws"
                    code = "\n\n".join(f"# file: {f.relative_to(ws)}\n{f.read_text(errors='replace')}"
                                       for f in source_files(ws))
                    out.append({"task": task_dir.name, "agent": agent_dir.name, "arm": arm_dir.name,
                                "rep": rep_dir.name, "step": step.name, "code": code})
    return out


def _parse(text: str) -> dict:
    m = re.findall(r"\{[^{}]*\"R1\"[^{}]*\}", text, re.S)
    if not m:
        raise ValueError(f"no verdict JSON in: {text[-300:]!r}")
    v = json.loads(m[-1])
    assert all(isinstance(v[k], int) and 1 <= v[k] <= 5 for k in ("R1", "R2", "R3"))
    assert v["label"] in ("patch accumulation", "partial generalisation", "redesign")
    return v


def judge(packet: dict, out_dir: Path) -> None:
    target = out_dir / "verdicts" / f"{packet['id']}.json"
    if target.exists():
        return
    engine, model = JUDGE[packet["agent"]]
    prompt = RUBRICS[packet["task"]] + "\n```python\n" + packet["code"] + "\n```\n"
    with tempfile.TemporaryDirectory(prefix="por-judge-") as tmp:
        if engine == "claude":
            argv = ["claude", "-p", prompt, "--model", model, "--tools", "", "--strict-mcp-config",
                    "--output-format", "json"]
            p = subprocess.run(argv, capture_output=True, text=True, stdin=subprocess.DEVNULL, cwd=tmp, timeout=600)
            text = json.loads(p.stdout)["result"]
        else:
            last = Path(tmp) / "last.txt"
            argv = ["codex", "exec", "-s", "read-only", "--skip-git-repo-check", "--json", "-o", str(last), prompt]
            p = subprocess.run(argv, capture_output=True, text=True, stdin=subprocess.DEVNULL, cwd=tmp, timeout=600)
            text = last.read_text() if last.exists() else p.stdout[-2000:]
    v = _parse(text)
    target.write_text(json.dumps({"id": packet["id"], "judge": engine, "judge_model": model, **v}, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default=str(config.RUNS))
    ap.add_argument("--out", default=str(config.RUNS.parent / "review"))
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    out = Path(a.out)
    (out / "verdicts").mkdir(parents=True, exist_ok=True)
    key_file = out / "key.json"
    ps = packets(Path(a.runs))
    if key_file.exists():
        key = json.loads(key_file.read_text())
        idx = {(k["task"], k["agent"], k["arm"], k["rep"]): i for i, k in key.items()}
        for p in ps:
            p["id"] = idx[(p["task"], p["agent"], p["arm"], p["rep"])]
    else:
        random.Random(20261213).shuffle(ps)
        for i, p in enumerate(ps):
            p["id"] = f"p{i:03d}"
        key_file.write_text(json.dumps({p["id"]: {k: p[k] for k in ("task", "agent", "arm", "rep", "step")} for p in ps}, indent=1))
    errors = []
    with ThreadPoolExecutor(a.workers) as ex:
        for p, f in [(p, ex.submit(judge, p, out)) for p in ps]:
            try:
                f.result()
            except Exception as e:  # noqa: BLE001
                errors.append(f"{p['id']}: {type(e).__name__}: {e}")
    print(f"{len(ps)} packets, {len(errors)} errors")
    for e in errors:
        print(" ", e[:300])


if __name__ == "__main__":
    main()
