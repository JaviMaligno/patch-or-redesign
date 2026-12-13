"""Descriptive summary per task -> markdown on stdout. Usage: python3 -m harness.summary [runs_dir]

Layout: runs_dir/<task>/<agent>/<arm>/r<rep>/s<k>/.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

from . import config, taskgen

ARM_ORDER = ("patch", "stepback", "fresh", "continue", "allatonce", "clean")
ARM_LABEL = {"patch": "A patch", "stepback": "B step back", "fresh": "C fresh redesign",
             "continue": "C0 neutral extra session", "allatonce": "E all at once", "clean": "D clean slate"}


def final_step(rep_dir: Path, task: taskgen.Task) -> Path | None:
    """The step a chain must end on (A/B: last batch; one-session arms: s1), if it finished."""
    arm = rep_dir.parent.name
    step = rep_dir / (f"s{task.n_batches}" if arm in ("patch", "stepback") else "s1")
    return step if (step / "done.json").exists() else None


def load(task_dir: Path):
    task = taskgen.get(task_dir.name)
    rows = []
    for agent_dir in sorted(p for p in task_dir.iterdir() if p.is_dir()):
        for arm_dir in sorted(p for p in agent_dir.iterdir() if p.is_dir()):
            for rep_dir in sorted(arm_dir.glob("r*")):
                last = final_step(rep_dir, task)
                for step in sorted(rep_dir.glob("s*"), key=lambda p: int(p.name[1:])):
                    if not (step / "done.json").exists():
                        continue
                    rows.append({"agent": agent_dir.name, "arm": arm_dir.name, "rep": rep_dir.name,
                                 "step": int(step.name[1:]), "final": step == last,
                                 "agent_rec": json.loads((step / "agent.json").read_text()),
                                 "eval": json.loads((step / "eval.json").read_text()),
                                 "metrics": json.loads((step / "metrics.json").read_text())})
    return rows


def _j(xs) -> str:
    return ", ".join("–" if x is None else str(x) for x in xs)


def task_section(task: taskgen.Task, rows: list[dict]) -> list[str]:
    agents = sorted({r["agent"] for r in rows})
    ho = task.cases["heldout"]
    n_combo = sum(h["kind"] == "combo" for h in ho)
    n_inv = sum(h["kind"] == "invalid" for h in ho)
    out = [f"## Task `{task.name}`", "", f"Sessions evaluated: {len(rows)}. Primary endpoint: held-out combo /{n_combo}"
           + (f"; invalid /{n_inv} secondary." if n_inv else "."), "",
           f"| agent | arm | chains | combo /{n_combo} (each chain) | README-only | extension | invalid /{n_inv} | "
           "visible suite passes | reported literals | LOC | if |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for ag in agents:
        for arm in ARM_ORDER:
            fin = sorted((r for r in rows if r["agent"] == ag and r["arm"] == arm and r["final"]), key=lambda r: r["rep"])
            if not fin:
                continue
            s = [r["eval"]["summary"] for r in fin]
            m = [r["metrics"] for r in fin]
            out.append(f"| {ag} | {ARM_LABEL[arm]} | {len(fin)} | {_j(x['heldout_combo']['pass'] for x in s)} | "
                       f"{_j(x.get('heldout_readme', {}).get('pass') for x in s)} | "
                       f"{_j(x.get('heldout_extension', {}).get('pass') for x in s)} | "
                       f"{_j(x['heldout_invalid']['pass'] for x in s)} | "
                       f"{sum(x['pytest_pass'] and x['visible']['pass'] == x['visible']['n'] for x in s)}/{len(s)} | "
                       f"{_j(x['n_reported_literals'] for x in m)} | {_j(x['loc'] for x in m)} | {_j(x['n_if'] for x in m)} |")

    elig = [len(task.eligible_heldout(b)) for b in range(task.n_batches + 1)]
    out += ["", "A and B per batch: eligible held-out passed / eligible (✗ = visible suite failing after that session)", "",
            "| agent | arm | rep | " + " | ".join(f"b{b} (/{elig[b]})" for b in range(1, task.n_batches + 1)) + " |",
            "|---|---|---|" + "---|" * task.n_batches]
    for ag in agents:
        for arm in ("patch", "stepback"):
            for rep in sorted({r["rep"] for r in rows if r["agent"] == ag and r["arm"] == arm}):
                st = {r["step"]: r for r in rows if r["agent"] == ag and r["arm"] == arm and r["rep"] == rep}
                cells = [f"{st[b]['eval']['summary']['heldout_eligible']['pass']}"
                         f"{'' if st[b]['eval']['summary']['pytest_pass'] else '✗'}" if b in st else "–"
                         for b in range(1, task.n_batches + 1)]
                out.append(f"| {ag} | {ARM_LABEL[arm]} | {rep} | " + " | ".join(cells) + " |")

    out += ["", "Held-out cases failed in final states (chains):", ""]
    fails = defaultdict(lambda: defaultdict(int))
    for r in rows:
        if r["final"]:
            for i, c in enumerate(c for c in r["eval"]["cases"] if c["set"] == "heldout"):
                if not c["ok"]:
                    label = c["input"] if isinstance(c["input"], str) else f"h{i + 1}[{' '.join(c['classes'])}]"
                    fails[(r["agent"], r["arm"])][repr(label) if isinstance(c["input"], str) else label] += 1
    for (ag, arm), d in sorted(fails.items()):
        out.append(f"- {ag} / {ARM_LABEL[arm]}: " + ", ".join(f"`{k}`×{v}" for k, v in sorted(d.items(), key=lambda kv: -kv[1])))

    out += ["", "| agent | arm | sessions | status | median wall s | attempts > 1 | no-edit sessions |",
            "|---|---|---|---|---|---|---|"]
    for ag in agents:
        for arm in ARM_ORDER:
            recs = [r for r in rows if r["agent"] == ag and r["arm"] == arm]
            if not recs:
                continue
            counts = defaultdict(int)
            for r in recs:
                counts[r["agent_rec"]["status"]] += 1
            walls = sorted(r["agent_rec"]["wall_s"] for r in recs)
            out.append(f"| {ag} | {ARM_LABEL[arm]} | {len(recs)} | {dict(counts)} | {walls[len(walls) // 2]} | "
                       f"{sum(r['agent_rec']['attempt'] > 1 for r in recs)} | "
                       f"{sum(r['agent_rec'].get('edited') is False for r in recs)} |")
    finals = {(r["agent"], r["arm"], r["rep"]) for r in rows if r["final"]}
    started = {(r["agent"], r["arm"], r["rep"]) for r in rows}
    missing = sorted(started - finals)
    out += ["", f"Chains without their final step: {missing if missing else 'none'}. Sessions: {len(rows)}."]
    return out + [""]


def main() -> None:
    runs = Path(sys.argv[1]) if len(sys.argv) > 1 else config.RUNS
    out = ["# Pilot summary", "", f"Runs: `{runs}`.", ""]
    for task_dir in sorted(p for p in runs.iterdir() if p.is_dir() and (taskgen.TASKS / p.name).is_dir()):
        out += task_section(taskgen.get(task_dir.name), load(task_dir))
    print("\n".join(out))


if __name__ == "__main__":
    main()
