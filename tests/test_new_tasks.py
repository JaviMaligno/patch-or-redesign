"""Controls of the follow-up tasks (2026-12-13): a careful incremental patch passes every held-out case,
so held-out behaviour cannot separate patching from redesign in these tasks (documented in docs/design.md)."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from harness import taskgen
from harness.scoring import is_ok

ROOT = Path(__file__).resolve().parent.parent
EVAL = ROOT / "harness" / "evaluate_ws.py"


def run(task, impl: Path | None, tmp_path: Path, batch: int):
    ws = tmp_path / "ws"
    shutil.copytree(task.start, ws)
    if impl is not None:
        shutil.copy(impl, ws / f"{task.module}.py")
    task.write_tests(ws, batch)
    rc = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=ws,
                        capture_output=True).returncode
    cases = task.cases["heldout"]
    payload = [{"id": str(i), **task.payload(c)} for i, c in enumerate(cases)]
    out = subprocess.run([sys.executable, "-I", str(EVAL), str(ws)], input=json.dumps(payload),
                         capture_output=True, text=True, check=True)
    res = json.loads(out.stdout)["results"]
    return rc, sum(is_ok(c["expected"], res[str(i)]) for i, c in enumerate(cases)), len(cases)


@pytest.mark.parametrize("name", ["duration2", "rooms"])
@pytest.mark.parametrize("control", ["redesign", "incremental"])
def test_controls_pass_everything(name, control, tmp_path):
    task = taskgen.get(name)
    rc, ok, n = run(task, task.dir / "reference" / f"{control}.py", tmp_path, task.n_batches)
    assert rc == 0 and ok == n


@pytest.mark.parametrize("name", ["duration2", "rooms"])
def test_start_tree_passes_initial_only(name, tmp_path):
    task = taskgen.get(name)
    rc, ok, n = run(task, None, tmp_path, 0)
    assert rc == 0
    assert ok == sum(h["kind"] == "invalid" for h in task.cases["heldout"])


def test_duration3_controls_discriminate(tmp_path):
    task = taskgen.get("duration3")
    rc, ok, n = run(task, task.dir / "reference" / "redesign.py", tmp_path / "r", task.n_batches)
    assert rc == 0 and ok == n
    rc, ok, n = run(task, task.dir / "reference" / "incremental.py", tmp_path / "i", task.n_batches)
    assert rc == 0 and ok == 11 + 5
    rc, ok, n = run(task, task.dir / "reference" / "table_exhaustive.py", tmp_path / "t", task.n_batches)
    assert rc == 0 and ok == n
    rc, ok, n = run(task, None, tmp_path / "s", 0)
    assert rc == 0 and ok == 5
