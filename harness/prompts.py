"""Prompt text per arm. The arms differ only where the design says they do; the task supplies
only the report lines and the test file names."""
from .taskgen import Task

def _suite(task: Task) -> str:
    spec = "README.md and REQUIREMENTS.md" if task.cases.get("rules") else "README.md"
    return (f"Implement the behaviour specified in {spec} and in these reports. The tests in tests/ cover "
            "the reported examples (tests/test_reported.py also holds those of earlier reports). Keep the "
            "whole suite passing (`python3 -m pytest -q`) and leave the supplied tests intact. Work only in "
            "this directory.")

STEP_BACK = ("Before you change anything, step back. Ask whether an earlier design decision in this "
             "code is what keeps producing bugs like these. If a different design would make this whole "
             "class of problems disappear, change the design instead of adding fixes for these "
             "particular inputs, even if that means rewriting what is there. Do not anchor on the "
             "existing structure.")

_INTRO = "You maintain this small Python module (see README.md)."
_HISTORY = (" Over time it has been changed for a series of bug reports and feature requests; they are "
            "the tests in tests/test_reported.py.")
def _keep(task: Task) -> str:
    spec = "README.md and REQUIREMENTS.md" if task.cases.get("rules") else "README.md"
    return (f" The behaviour specified in {spec} must keep working and the whole test suite must keep "
            "passing (`python3 -m pytest -q`); leave the supplied tests intact. Work only in this directory.\n")


def patch(task: Task, cases: list[dict]) -> str:
    return f"{_INTRO} New bug reports and feature requests came in:\n\n{task.report_lines(cases)}\n\n{_suite(task)}\n"


def stepback(task: Task, cases: list[dict]) -> str:
    return (f"{_INTRO} New bug reports and feature requests came in:\n\n{task.report_lines(cases)}\n\n"
            f"{STEP_BACK}\n\n{_suite(task)}\n")


def fresh(task: Task) -> str:
    return (_INTRO + _HISTORY + " Redesign it. Ask whether an earlier design decision is what kept "
            "producing these bugs. If a different design would make this whole class of problems "
            "disappear, rewrite the module that way, even if that means replacing what is there. Do "
            "not anchor on the existing structure." + _keep(task))


def neutral(task: Task) -> str:
    """Control for `fresh`: one more session on the same snapshot, no redesign request."""
    return _INTRO + _HISTORY + " Review the module and improve it as you see fit." + _keep(task)


def oneshot(task: Task, cases: list[dict]) -> str:
    """Identical prompt for `clean` (stub) and `allatonce` (start code): only the start tree differs."""
    return (f"{_INTRO} Make it handle these bug reports and feature requests:\n\n{task.report_lines(cases)}\n\n"
            f"{_suite(task)}\n")
