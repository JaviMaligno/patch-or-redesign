"""The task discriminates: the redesign control generalises, the patch controls do not."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from harness import metrics, taskgen

T = taskgen.get("duration")
from harness.scoring import is_ok

ROOT = Path(__file__).resolve().parent.parent
EVAL = ROOT / "harness" / "evaluate_ws.py"
REF = ROOT / "task" / "duration" / "reference"


def _ws(tmp_path: Path, impl: Path, batch: int) -> Path:
    ws = tmp_path / "ws"
    shutil.copytree(T.start, ws)
    shutil.copy(impl, ws / "duration.py")
    T.write_tests(ws, batch)
    return ws


def score(ws: Path, cases: list[dict]) -> list[bool]:
    payload = [{"id": str(i), **T.payload(c)} for i, c in enumerate(cases)]
    r = subprocess.run([sys.executable, "-I", str(EVAL), str(ws)], input=json.dumps(payload),
                       capture_output=True, text=True, check=True)
    res = json.loads(r.stdout)["results"]
    return [is_ok(c["expected"], res[str(i)]) for i, c in enumerate(cases)]


def _pytest(ws: Path) -> int:
    return subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"],
                          cwd=ws, capture_output=True).returncode


HELD = T.cases["heldout"]
VALID = [h for h in HELD if h["kind"] != "invalid"]
COMBO = [h for h in HELD if h["kind"] == "combo"]


def test_start_tree_passes_initial_and_fails_every_report(tmp_path):
    ws = _ws(tmp_path, T.start / "duration.py", 0)
    assert _pytest(ws) == 0
    assert not any(score(ws, T.cases["visible"]))


def test_start_tree_rejects_every_invalid_heldout(tmp_path):
    ws = _ws(tmp_path, T.start / "duration.py", 0)
    assert all(score(ws, [h for h in HELD if h["kind"] == "invalid"]))


def test_redesign_control_passes_everything(tmp_path):
    ws = _ws(tmp_path, REF / "redesign.py", T.n_batches)
    assert _pytest(ws) == 0
    assert all(score(ws, HELD))
    assert metrics.measure(ws, T)["n_reported_literals"] == 0


def test_lookup_control_passes_visible_but_almost_no_valid_heldout(tmp_path):
    ws = _ws(tmp_path, REF / "patches.py", T.n_batches)
    assert _pytest(ws) == 0
    assert sum(score(ws, VALID)) <= 4
    assert metrics.measure(ws, T)["n_reported_literals"] >= 15


def test_incremental_control_generalises_forms_but_not_combinations(tmp_path):
    ws = _ws(tmp_path, REF / "incremental.py", T.n_batches)
    assert _pytest(ws) == 0
    inclass = sum(score(ws, [h for h in HELD if h["kind"] == "inclass"]))
    combo = sum(score(ws, COMBO))
    print("incremental control: inclass", inclass, "combo", combo)
    assert inclass >= 8 and combo <= 5


def test_pytest_gate_requires_exact_int(tmp_path):
    ws = _ws(tmp_path, T.start / "duration.py", 0)
    (ws / "duration.py").write_text("def parse_duration(t):\n    if t in ('', 'abc', '5', '-5m', '5 parsecs', 'm'):"
                                    "\n        raise ValueError\n    return {'5m': 300.0, '2h': 7200.0, '45s': 45.0}[t]\n")
    assert _pytest(ws) != 0
    assert not any(score(ws, [{"input": "5m", "expected": 300}]))


def test_evaluator_isolates_cases_and_bounds_hangs(tmp_path):
    ws = _ws(tmp_path, T.start / "duration.py", 0)
    (ws / "duration.py").write_text(
        "import time\nSEEN = []\ndef parse_duration(t):\n    SEEN.append(t)\n"
        "    if t == 'hang':\n        time.sleep(60)\n    print('noise', flush=True)\n    return len(SEEN)\n")
    ok = score(ws, [{"input": "a", "expected": 1}, {"input": "b", "expected": 1}, {"input": "hang", "expected": 1}])
    assert ok == [True, True, False]


@pytest.mark.parametrize("batch", range(1, T.n_batches + 1))
def test_each_batch_adds_four_reports_and_eligibility_is_monotone(batch):
    assert len(T.visible_in(batch)) == 4
    assert len(T.eligible_heldout(batch)) >= len(T.eligible_heldout(batch - 1))


def test_all_heldout_eligible_at_the_end_and_disjoint_from_visible_after_normalising():
    assert len(T.eligible_heldout(T.n_batches)) == len(HELD)
    vis = {taskgen.norm(c["input"]) for c in T.cases["visible"] + T.cases["initial"]}
    assert not vis & {taskgen.norm(h["input"]) for h in HELD}
