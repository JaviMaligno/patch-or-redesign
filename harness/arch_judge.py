"""Blinded per-snapshot architecture judgement for pilot 3 (design.md Amendment 4a).
One question: does parse_duration dispatch on whole-input unit sequences? Cross-family judge.
Usage: python3 -m harness.arch_judge <runs-p3> <out dir> [--workers N]"""
import argparse
import json
import random
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .review import JUDGE

QUESTION = """You are shown a Python module that implements `parse_duration(text) -> int` for a time-estimate
field. Inputs are one or more parts (a quantity and a unit: days, hours, minutes, seconds), largest unit first,
or a clock time h:mm / h:mm:ss.

Question: for the NON-clock inputs, how does the code that actually runs decide what an input means?
- "sequence_table": it tries a list (or chain of if/elif) of patterns or branches, each covering a whole
  accepted sequence of units or a whole accepted input shape (e.g. one row for "<n>h <n>m", another for
  "<n> hours <n> minutes"), and adding a new unit combination needs a new row or branch.
- "compositional": one mechanism reads parts one at a time (a loop, a repeated sub-pattern, a tokenizer)
  so any sequence of parts is handled without a row per sequence.
- "mixed": both are live for non-clock inputs.
Ignore code that is defined but never used, and ignore how clock times are handled.
Answer with only a JSON object: {"dispatch": "sequence_table" | "compositional" | "mixed", "evidence": "<one sentence naming the function or table>"}
"""


def packets(runs: Path):
    out = []
    for f in sorted(runs.glob("d3-*/*/patch/r*/s*/ws/duration.py")):
        step = f.parent.parent
        out.append({"cell": step.parts[-5], "agent": step.parts[-4], "rep": step.parts[-2], "step": step.name,
                    "code": f.read_text()})
    rng = random.Random(4)
    rng.shuffle(out)
    for i, p in enumerate(out):
        p["id"] = f"a{i:03d}"
    return out


def judge(p, out: Path):
    target = out / "verdicts" / f"{p['id']}.json"
    if target.exists():
        return
    engine, model = JUDGE[p["agent"]]
    prompt = QUESTION + "\n```python\n" + p["code"] + "\n```\n"
    with tempfile.TemporaryDirectory(prefix="por-arch-") as tmp:
        if engine == "claude":
            r = subprocess.run(["claude", "-p", prompt, "--model", model, "--tools", "", "--strict-mcp-config",
                                "--output-format", "json"], capture_output=True, text=True,
                               stdin=subprocess.DEVNULL, cwd=tmp, timeout=600)
            text = json.loads(r.stdout)["result"]
        else:
            last = Path(tmp) / "last.txt"
            r = subprocess.run(["codex", "exec", "-s", "read-only", "--skip-git-repo-check", "--json", "-o",
                                str(last), prompt], capture_output=True, text=True, stdin=subprocess.DEVNULL,
                               cwd=tmp, timeout=600)
            text = last.read_text() if last.exists() else r.stdout[-2000:]
    m = re.search(r"\{.*\}", text, re.S)
    v = json.loads(m.group(0))
    assert v["dispatch"] in ("sequence_table", "compositional", "mixed"), v
    target.write_text(json.dumps({"id": p["id"], "judge": engine, "judge_model": model, **v}, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    (a.out / "verdicts").mkdir(parents=True, exist_ok=True)
    ps = packets(a.runs)
    (a.out / "key.json").write_text(json.dumps({p["id"]: {k: p[k] for k in ("cell", "agent", "rep", "step")}
                                                for p in ps}, indent=1))
    errors = []
    with ThreadPoolExecutor(a.workers) as ex:
        for p, fut in [(p, ex.submit(judge, p, a.out)) for p in ps]:
            try:
                fut.result()
            except Exception as e:  # noqa: BLE001
                errors.append((p["id"], repr(e)[:200]))
    print(f"{len(ps)} packets, {len(errors)} errors", errors[:5])


if __name__ == "__main__":
    main()
