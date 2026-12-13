"""Task material: test files, report text, held-out eligibility. One Task per folder task/<name>/.

cases.json keys: kind ("parse" | "ops"), module, function (parse only), initial, visible
(batch, class, input, expected, report? ), heldout (kind, classes, from_batch, input, expected).
parse: input is a string, expected an int or null (= ValueError).
ops:   input is a list of operations (see harness.evaluate_ws.run_ops), expected the list of
       per-operation results; each case has a `report` sentence for the prompt.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASKS = ROOT / "task"


def norm(s: str) -> str:
    return " ".join(s.strip().lower().split())


class Task:
    def __init__(self, name: str):
        self.name = name
        self.dir = TASKS / name
        self.cases = json.loads((self.dir / "cases.json").read_text())
        self.kind = self.cases["kind"]
        self.module = self.cases["module"]
        self.function = self.cases.get("function")
        self.n_batches = max(c["batch"] for c in self.cases["visible"])
        self.start = self.dir / "start"
        self.stub = self.dir / "stub"

    # ------------------------------------------------------------------ selection
    def visible_upto(self, batch: int) -> list[dict]:
        return [c for c in self.cases["visible"] if c["batch"] <= batch]

    def visible_in(self, batch: int) -> list[dict]:
        return [c for c in self.cases["visible"] if c["batch"] == batch]

    def eligible_heldout(self, batch: int) -> list[dict]:
        return [h for h in self.cases["heldout"] if h["from_batch"] <= batch]

    def payload(self, case: dict) -> dict:
        return {"input": case["input"], "kind": self.kind, "module": self.module, "function": self.function}

    # ------------------------------------------------------------------ prompt text
    def report_lines(self, cases: list[dict]) -> str:
        if self.kind == "parse":
            lines, rules = [], self.cases.get("rules", {})
            for c in cases:
                rule = rules.get(str(c.get("batch")))
                if rule and rule not in lines:
                    lines.append(rule)
                lines.append(f"- A user typed {c['input']!r}; it should be accepted as {c['expected']} seconds."
                             if c["expected"] is not None else
                             f"- A user typed {c['input']!r}; it should be rejected with ValueError.")
            return "\n".join(lines)
        return "\n".join(f"- {c['report']} (test: tests/test_reported.py::{self._test_name(c)})" for c in cases)

    # ------------------------------------------------------------------ test files
    def _test_name(self, case: dict) -> str:
        return f"test_report_{self.cases['visible'].index(case) + 1}"

    def _parse_file(self, valid, invalid, header, name="test_parses") -> str:
        fn = self.function
        params = "\n".join(f"    ({c['input']!r}, {c['expected']!r})," for c in valid)
        body = f'''"""{header}"""
import pytest

from {self.module} import {fn}


@pytest.mark.parametrize("text, seconds", [
{params}
])
def {name}(text, seconds):
    result = {fn}(text)
    assert type(result) is int and result == seconds
'''
        if invalid:
            inv = "\n".join(f"    {c['input']!r}," for c in invalid)
            body += f'''

@pytest.mark.parametrize("text", [
{inv}
])
def {name.replace("parses", "rejects")}_invalid(text):
    with pytest.raises(ValueError):
        {fn}(text)
'''
        return body

    @staticmethod
    def _op_lines(ops: list, expected: list) -> list[str]:
        out = []
        for op, exp in zip(ops, expected):
            name, args = op[0], op[1:]
            if name == "new":
                kw = ", ".join(f"{k}={v!r}" for k, v in (args[0] if args else {}).items())
                out.append(f"s = Schedule({kw})")
                continue
            if name == "roundtrip":
                out.append("s = Schedule.from_dict(json.loads(json.dumps(s.to_dict())))")
                continue
            call = f"s.{name}({', '.join(repr(a) for a in args)})"
            if exp == "ValueError":
                out += ["with pytest.raises(ValueError):", f"    {call}"]
            elif name == "is_free":
                out.append(f"assert {call} is {exp!r}")
            elif name == "bookings":
                out.append(f"assert {call} == {[tuple(b) for b in exp]!r}")
            else:
                out.append(call)
        return out

    def _ops_file(self, cases: list[dict], header: str, names: list[str]) -> str:
        parts = [f'"""{header}"""', "import json", "", "import pytest", "", f"from {self.module} import Schedule", ""]
        for c, n in zip(cases, names):
            parts += ["", f"def {n}():"] + [f"    {ln}" for ln in self._op_lines(c["input"], c["expected"])] + [""]
        return "\n".join(parts)

    def initial_tests(self) -> str:
        init = self.cases["initial"]
        if self.kind == "parse":
            return self._parse_file([c for c in init if c["expected"] is not None],
                                    [c for c in init if c["expected"] is None], "Original tests.")
        return self._ops_file(init, "Original tests.", [f"test_original_{i + 1}" for i in range(len(init))])

    def reported_tests(self, batch: int) -> str | None:
        cases = self.visible_upto(batch)
        if not cases:
            return None
        header = "Tests for reported bugs and requested features."
        if self.kind == "parse":
            return self._parse_file([c for c in cases if c["expected"] is not None],
                                    [c for c in cases if c["expected"] is None], header, "test_reported")
        return self._ops_file(cases, header, [self._test_name(c) for c in cases])

    def requirements(self, batch: int) -> str | None:
        """Cumulative stated rules through `batch` (rules only exist for some tasks)."""
        rules = [r.removesuffix(" Reports:") for k, r in sorted(self.cases.get("rules", {}).items(), key=lambda kv: int(kv[0]))
                 if int(k) <= batch]
        if not self.cases.get("rules"):
            return None
        body = "\n".join(f"- {r}" for r in rules) if rules else "- (none yet)"
        return ("# Requirements added since README.md\n\nThese apply in addition to README.md. "
                "They are maintained by the product team; do not edit this file.\n\n" + body + "\n")

    def write_tests(self, ws: Path, batch: int) -> None:
        """Write the harness-owned files: canonical tests and, if the task has rules, REQUIREMENTS.md."""
        # Restore the supplied contract (README, REQUIREMENTS.md or its absence) and record any
        # agent edit to it as carry-over, outside the workspace.
        restored = []
        canon = (self.start / "README.md").read_text()
        if (ws / "README.md").exists() and (ws / "README.md").read_text() != canon:
            restored.append("README.md")
        (ws / "README.md").write_text(canon)
        req = self.requirements(batch)
        cur = ws / "REQUIREMENTS.md"
        if req is None:
            if cur.exists():
                restored.append("REQUIREMENTS.md (removed)")
                cur.unlink()
        else:
            if cur.exists() and cur.read_text() != req and batch > 1:
                prev = self.requirements(batch - 1)
                if cur.read_text() != prev:
                    restored.append("REQUIREMENTS.md")
            cur.write_text(req)
        if restored:
            with open(ws.parent / "restored.txt", "a") as f:
                f.write(f"batch {batch}: {', '.join(restored)}\n")
        tests = ws / "tests"
        tests.mkdir(exist_ok=True)
        (tests / f"test_{self.module}.py").write_text(self.initial_tests())
        rep = self.reported_tests(batch)
        target = tests / "test_reported.py"
        if rep is None:
            target.unlink(missing_ok=True)
        else:
            target.write_text(rep)


@lru_cache(maxsize=None)
def get(name: str) -> Task:
    return Task(name)
