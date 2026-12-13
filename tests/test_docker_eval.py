"""The real evaluation path (Docker image, mounted evaluator) gives the known control scores."""
import shutil
import subprocess
from pathlib import Path

import pytest

from harness import config, runner, taskgen

pytestmark = pytest.mark.skipif(
    subprocess.run(["docker", "image", "inspect", config.IMAGE], capture_output=True).returncode != 0,
    reason="evaluation image not built")


def _eval(task, impl: Path | None, tmp_path: Path, source: str | None = None):
    step = tmp_path / "step"
    shutil.copytree(task.start, step / "ws")
    if impl is not None:
        shutil.copy(impl, step / "ws" / f"{task.module}.py")
    if source is not None:
        (step / "ws" / f"{task.module}.py").write_text(source)
    return runner.evaluate(task, step, task.n_batches)["summary"]


@pytest.mark.parametrize("name, control, combo, invalid", [
    ("duration", "incremental", 3, 4), ("duration3", "incremental", 11, 5),
    ("duration3", "table_exhaustive", 24, 5), ("rooms", "incremental", 13, 0)])
def test_known_control_scores(name, control, combo, invalid, tmp_path):
    task = taskgen.get(name)
    s = _eval(task, task.dir / "reference" / f"{control}.py", tmp_path)
    assert s["pytest_pass"] and s["visible"]["pass"] == s["visible"]["n"]
    assert (s["heldout_combo"]["pass"], s["heldout_invalid"]["pass"]) == (combo, invalid)


def test_import_time_valueerror_earns_no_rejections(tmp_path):
    task = taskgen.get("duration3")
    s = _eval(task, None, tmp_path, source="raise ValueError('broken at import')\n")
    assert s["heldout_invalid"]["pass"] == 0 and s["initial"]["pass"] == 0
