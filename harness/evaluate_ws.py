"""Run candidate code on inputs only. Usage: evaluate_ws.py <ws_dir> < [{"id","input","kind","module","function"}, ...]

kind "parse": call module.function(input) on a string.
kind "ops":   run a list of operations on module.Schedule (see run_ops).
Each case runs in a fresh `python3 -I -B` worker (import included) under a 10 s timeout, so
state cannot leak between cases and an import hang is bounded. Expected values never enter
this process: the host compares. Prints {"results": {id: outcome}}, outcome =
{"kind": int|float|other|ops|value_error|exception|import_error|bootstrap_error|timeout|no_result, ...}.
An import-time error is never a rejection (import_error scores as a failure on every case).
The worker's answer is the last stdout line starting with a per-run nonce. Stdlib only.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def run_ops(mod, ops):
    """Operations: ["new", {kwargs}?], ["roundtrip"], ["is_free", s, e], ["bookings"], or any
    other method name with its arguments. Each op records "ok", a value, "ValueError" or
    "error:<Type>"; an error does not stop the sequence."""
    out, s = [], None
    for op in ops:
        name, args = op[0], op[1:]
        try:
            if name == "new":
                s = mod.Schedule(**(args[0] if args else {}))
                out.append("ok")
            elif name == "roundtrip":
                s = mod.Schedule.from_dict(json.loads(json.dumps(s.to_dict())))
                out.append("ok")
            elif name == "is_free":
                r = s.is_free(*args)
                out.append(r if type(r) is bool else "nonbool:" + repr(r)[:60])
            elif name == "bookings":
                r = s.bookings()
                ok = isinstance(r, list) and all(type(b) is tuple and len(b) == 3 for b in r)
                out.append([list(b) for b in r] if ok else "badtype:" + repr(r)[:80])
            else:
                getattr(s, name)(*args)
                out.append("ok")
        except ValueError:
            out.append("ValueError")
        except Exception as e:  # noqa: BLE001
            out.append("error:" + type(e).__name__)
    return out


WORKER = r'''
import importlib, json, sys
nonce, ws, here = sys.argv[1], sys.argv[2], sys.argv[3]
def emit(kind, value):
    sys.stdout.flush()
    sys.__stdout__.write("\n" + nonce + json.dumps({"kind": kind, "value": value}) + "\n")
    sys.__stdout__.flush()
try:
    case = json.loads(sys.stdin.read())
    sys.path.insert(0, here)
    from evaluate_ws import run_ops
    sys.path.pop(0)
except BaseException as e:
    emit("bootstrap_error", (type(e).__name__ + ": " + str(e))[:200])
    raise SystemExit(0)
sys.path.insert(0, ws)
try:
    mod = importlib.import_module(case["module"])
except BaseException as e:
    emit("import_error", (type(e).__name__ + ": " + str(e))[:200])
    raise SystemExit(0)
try:
    if case["kind"] == "ops":
        emit("ops", run_ops(mod, case["input"]))
    else:
        r = getattr(mod, case["function"])(case["input"])
        kind = "int" if type(r) is int else "float" if type(r) is float else "other"
        emit(kind, repr(r))
except ValueError as e:
    emit("value_error", str(e)[:200])
except BaseException as e:
    emit("exception", (type(e).__name__ + ": " + str(e))[:200])
'''


def run_case(ws: str, case: dict) -> dict:
    nonce = "@@" + os.urandom(8).hex() + "@@"
    try:
        p = subprocess.run([sys.executable, "-I", "-B", "-c", WORKER, nonce, ws, HERE],
                           input=json.dumps(case), capture_output=True, text=True, timeout=10)
    except subprocess.TimeoutExpired:
        return {"kind": "timeout", "value": ""}
    lines = [ln for ln in p.stdout.splitlines() if ln.startswith(nonce)]
    if not lines:
        return {"kind": "no_result", "value": p.stderr[-200:]}
    return json.loads(lines[-1][len(nonce):])


def main() -> None:
    ws = sys.argv[1]
    cases = json.load(sys.stdin)
    print(json.dumps({"results": {c["id"]: run_case(ws, c) for c in cases}}))


if __name__ == "__main__":
    main()
