"""Static structure of a workspace's non-test Python code (AST only, nothing executed)."""
from __future__ import annotations

import ast
from pathlib import Path

from .taskgen import Task, norm as _norm

_REGEX_FUNCS = {"compile", "match", "fullmatch", "search", "findall", "finditer", "sub", "split"}






def source_files(ws: Path) -> list[Path]:
    return sorted(p for p in ws.rglob("*.py")
                  if "tests" not in p.relative_to(ws).parts and not p.name.startswith("test_")
                  and "__pycache__" not in p.parts and ".pytest_cache" not in p.parts)


def measure(ws: Path, task: Task) -> dict:
    # Parse tasks: a literal equal to a whole reported input (normalised) is input-level special-casing.
    reported = {_norm(c["input"]) for c in task.cases["visible"]} if task.kind == "parse" else set()
    loc = n_if = n_regex = n_funcs = 0
    literal_hits: set[str] = set()
    parse_errors = []
    for f in source_files(ws):
        text = f.read_text(errors="replace")
        loc += sum(1 for ln in text.splitlines() if ln.strip() and not ln.strip().startswith("#"))
        try:
            tree = ast.parse(text)
        except SyntaxError as e:
            parse_errors.append(f"{f.name}: {e}")
            continue
        for node in ast.walk(tree):
            if isinstance(node, (ast.If, ast.IfExp)):
                n_if += 1
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                n_funcs += 1
            elif isinstance(node, ast.Call):
                fn = node.func
                if (isinstance(fn, ast.Attribute) and fn.attr in _REGEX_FUNCS
                        and isinstance(fn.value, ast.Name) and fn.value.id == "re"):
                    n_regex += 1
            elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                if _norm(node.value) in reported:
                    literal_hits.add(_norm(node.value))
    return {"files": [str(p.relative_to(ws)) for p in source_files(ws)], "loc": loc, "n_if": n_if,
            "n_regex_calls": n_regex, "n_funcs": n_funcs, "reported_literals": sorted(literal_hits),
            "n_reported_literals": len(literal_hits) if task.kind == "parse" else None, "parse_errors": parse_errors}
