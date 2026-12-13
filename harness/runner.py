"""Run the arms.

Layout: RUNS/<agent>/<arm>/r<rep>/s<k>/
  ws_start/   workspace before the agent (parent's ws + canonical tests); every attempt starts from it
  ws/         workspace after the agent
  prompt.txt
  attempts/a<n>/{transcript.jsonl, stderr.log, exit_code, attempt.json}
  agent.json  final agent record (copied from the last attempt)
  eval.json, metrics.json
  done.json   written last, atomically: fingerprints of prompt and ws_start

Resume: a step is reused only if done.json matches the current prompt and parent workspace.
If the agent finished (agent.json, terminal) but evaluation did not, only evaluation re-runs.
A step whose final status is `infra` stops its chain; main exits non-zero listing the stops.

Usage: python3 -m harness.runner [--agents claude,codex] [--reps 0,1,2] [--arms ...] [--workers 4]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

from . import config, prompts, taskgen
from .taskgen import Task
from .metrics import measure
from .scoring import is_ok

ROOT = Path(__file__).resolve().parent.parent
EVAL_SCRIPT = ROOT / "harness" / "evaluate_ws.py"
TERMINAL = ("ok", "timeout", "max_turns", "agent_error")
_print_lock = threading.Lock()

CLAUDE_NO_WEB = "--disallowedTools WebSearch,WebFetch --strict-mcp-config"
CODEX_NO_WEB = ("--strict-config -c web_search=disabled --disable apps --disable browser_use "
                "--disable browser_use_external --disable computer_use --disable in_app_browser "
                "--disable image_generation")
# Provider-side transient failures (retryable). Anything else that fails is the agent's.
INFRA_RE = re.compile(r"api error|overloaded|rate.?limit|\b(429|500|502|503|504|529)\b|internal server error|"
                      r"usage limit|quota|authenticat|unauthori[sz]ed|connection (reset|refused|error)|"
                      r"stream disconnected|network error|timed out waiting", re.I)


class ChainStopped(RuntimeError):
    pass


def log(msg: str) -> None:
    with _print_lock:
        print(f"{datetime.now():%H:%M:%S} {msg}", flush=True)


def _ignore(_d, names):
    return [n for n in names if n in ("__pycache__", ".pytest_cache")]


def _copy_ws(src: Path, dst: Path) -> None:
    shutil.copytree(src, dst, ignore=_ignore, symlinks=True)


def fingerprint(path: Path) -> str:
    h = hashlib.sha256()
    for p in sorted(path.rglob("*")):
        if any(part in ("__pycache__", ".pytest_cache") for part in p.parts):
            continue
        rel = p.relative_to(path).as_posix()
        if p.is_symlink():
            h.update(f"L {rel} {os.readlink(p)}\n".encode())
        elif p.is_file():
            h.update(f"F {rel}\n".encode() + p.read_bytes() + b"\n")
    return h.hexdigest()


def _sha(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


def oracle_fp(task: Task) -> str:
    """Everything that decides a score: cases, test rendering, evaluator, scoring."""
    parts = [(task.dir / "cases.json").read_text()] + [
        (ROOT / "harness" / f).read_text() for f in ("taskgen.py", "evaluate_ws.py", "scoring.py", "metrics.py")]
    return _sha("\0".join(parts))


def _atomic_write(path: Path, data: dict) -> None:
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=1))
    tmp.replace(path)


def agent_command(agent: str) -> str:
    model = config.MODELS[agent]
    if agent == "claude":
        return (f'claude -p "$(cat /task/prompt.txt)" --model {model} --output-format stream-json '
                f"--verbose --permission-mode bypassPermissions --effort {config.EFFORT} "
                f"{CLAUDE_NO_WEB} --max-turns {config.TURN_LIMIT} < /dev/null "
                f"> /out/transcript.jsonl 2> /out/stderr.log")
    return (f"codex exec --model {model} --json --dangerously-bypass-approvals-and-sandbox "
            f"-c model_reasoning_effort={config.EFFORT} {CODEX_NO_WEB} --skip-git-repo-check "
            f'"$(cat /task/prompt.txt)" < /dev/null > /out/transcript.jsonl 2> /out/stderr.log')


def _events(transcript: Path) -> list[dict]:
    out = []
    if transcript.exists():
        for ln in transcript.read_text(errors="replace").splitlines():
            try:
                out.append(json.loads(ln))
            except json.JSONDecodeError:
                pass
    return out


def classify(agent: str, exit_code: int | None, events: list[dict], stderr: str) -> tuple[str, dict]:
    """Status from the inner CLI exit code and the last terminal event, in order."""
    if exit_code == 124:
        return "timeout", {}
    if agent == "claude":
        res = next((e for e in reversed(events) if e.get("type") == "result"), None)
        if res is None:
            return "infra", {"reason": "no result event", "stderr": stderr[-300:]}
        info = {"num_turns": res.get("num_turns"), "usage": res.get("usage"),
                "duration_ms": res.get("duration_ms"), "subtype": res.get("subtype")}
        if res.get("subtype") == "error_max_turns":
            return "max_turns", info
        if res.get("is_error"):
            txt = f"{res.get('result', '')} {res.get('api_error_status', '')} {stderr[-500:]}"
            return ("infra" if INFRA_RE.search(txt) else "agent_error"), info | {"reason": txt[:300]}
        if res.get("subtype") != "success" or exit_code != 0:
            return "agent_error", info | {"reason": f"subtype {res.get('subtype')}, exit {exit_code}"}
        return "ok", info
    terminal = [e for e in events if e.get("type") in ("turn.completed", "turn.failed", "error")]
    info = {"n_commands": sum(1 for e in events if e.get("type") == "item.completed"
                              and (e.get("item") or {}).get("type") == "command_execution")}
    done = [e for e in events if e.get("type") == "turn.completed"]
    if done:
        info["usage"] = done[-1].get("usage")
    if not terminal:
        return "infra", info | {"reason": "no terminal event", "stderr": stderr[-300:]}
    last = terminal[-1]
    if last.get("type") == "turn.completed":
        if exit_code == 0:
            return "ok", info
        return "agent_error", info | {"reason": f"turn completed but exit {exit_code}"}
    txt = json.dumps(last)[:500] + " " + stderr[-500:]
    return ("infra" if INFRA_RE.search(txt) else "agent_error"), info | {"reason": txt[:300]}


def _docker_rm(name: str) -> None:
    subprocess.run(["docker", "rm", "-f", name], capture_output=True)


def run_agent(agent: str, step_dir: Path, label: str) -> dict:
    """Run one agent session. Each attempt restarts from ws_start; attempt logs are kept."""
    rec: dict = {}
    for attempt in range(1, config.MAX_INFRA_ATTEMPTS + 1):
        ws = step_dir / "ws"
        if ws.exists():
            shutil.rmtree(ws)
        _copy_ws(step_dir / "ws_start", ws)
        adir = step_dir / "attempts" / f"a{attempt}"
        if adir.exists():
            shutil.rmtree(adir)
        adir.mkdir(parents=True)
        name = f"por-{label}-a{attempt}"
        env = os.environ.copy()
        with tempfile.TemporaryDirectory(prefix="por-") as tmp:
            argv = ["docker", "run", "--rm", "--name", name,
                    "-v", f"{ws}:/work/ws", "-v", f"{step_dir / 'prompt.txt'}:/task/prompt.txt:ro",
                    "-v", f"{adir}:/out"]
            if agent == "claude":
                env["CLAUDE_CODE_OAUTH_TOKEN"] = config.CLAUDE_TOKEN_FILE.read_text().strip()
                argv += ["-e", "CLAUDE_CONFIG_DIR=/tmp/cc", "-e", "CLAUDE_CODE_OAUTH_TOKEN"]
                setup = "mkdir -p /tmp/cc"
            else:
                auth = Path(tmp) / "codex-auth"
                auth.mkdir()
                shutil.copy(config.CODEX_AUTH, auth / "auth.json")
                argv += ["-v", f"{auth}:/codex-auth:ro", "-e", "CODEX_HOME=/tmp/codexhome"]
                setup = "mkdir -p /tmp/codexhome && cp /codex-auth/auth.json /tmp/codexhome/auth.json"
            quoted = agent_command(agent).replace("'", "'\\''")
            script = (f"{setup}\ncd /work/ws\ntimeout {config.WALL_LIMIT_S} bash -c '{quoted}'"
                      f"\necho $? > /out/exit_code")
            argv += [config.IMAGE, "bash", "-c", script]
            t0 = time.monotonic()
            started = datetime.now(timezone.utc).isoformat()
            docker_rc: int | None = None
            try:
                proc = subprocess.run(argv, env=env, capture_output=True, stdin=subprocess.DEVNULL,
                                      timeout=config.WALL_LIMIT_S + 120)
                docker_rc = proc.returncode
                docker_err = proc.stderr.decode(errors="replace")[-1500:]
            except subprocess.TimeoutExpired:
                _docker_rm(name)
                docker_err = "host timeout"
            wall = time.monotonic() - t0
        ec_file = adir / "exit_code"
        exit_code = int(ec_file.read_text().strip()) if ec_file.exists() else None
        stderr = (adir / "stderr.log").read_text(errors="replace") if (adir / "stderr.log").exists() else ""
        if exit_code is None:
            status, info = "infra", {"reason": f"no inner exit code (docker rc {docker_rc}): {docker_err[-300:]}"}
        else:
            status, info = classify(agent, exit_code, _events(adir / "transcript.jsonl"), stderr)
        rec = {"agent": agent, "model": config.MODELS[agent], "attempt": attempt, "status": status,
               "exit_code": exit_code, "docker_rc": docker_rc, "wall_s": round(wall, 1),
               "edited": fingerprint(ws) != fingerprint(step_dir / "ws_start"), "started": started, **info}
        _atomic_write(adir / "attempt.json", rec)
        if status != "infra":
            break
        log(f"INFRA {label} attempt {attempt}: {str(info.get('reason', ''))[:200]!r}")
        if attempt < config.MAX_INFRA_ATTEMPTS:
            time.sleep(90 * attempt)
    _atomic_write(step_dir / "agent.json", rec)
    return rec


def _run_eval_container(ws: Path, argv_tail: list[str], stdin: str, timeout: int) -> subprocess.CompletedProcess:
    name = f"por-eval-{os.urandom(4).hex()}"
    argv = ["docker", "run", "--rm", "-i", "--name", name, "--network", "none",
            "-v", f"{ws}:/ws:ro", "-v", f"{EVAL_SCRIPT}:/harness/evaluate_ws.py:ro", config.IMAGE, *argv_tail]
    try:
        return subprocess.run(argv, input=stdin, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        _docker_rm(name)
        return subprocess.CompletedProcess(argv, -9, "", "host timeout")


def evaluate(task: Task, step_dir: Path, batch: int) -> dict:
    """Canonical tests restored on a copy; pytest gate and per-case outcomes, both network-less."""
    with tempfile.TemporaryDirectory(prefix="por-eval-") as tmp:
        ws = Path(tmp) / "ws"
        _copy_ws(step_dir / "ws", ws)
        task.write_tests(ws, batch)
        pt = _run_eval_container(ws, ["bash", "-c",
                                      "cp -r /ws /tmp/w && cd /tmp/w && PYTHONDONTWRITEBYTECODE=1 timeout 300 "
                                      "python3 -m pytest -q -p no:cacheprovider 2>&1 | tail -5; "
                                      "echo PYTEST_RC=${PIPESTATUS[0]}"], "", 420)
        m = re.search(r"PYTEST_RC=(\d+)", pt.stdout)
        pytest_rc = int(m.group(1)) if m else None
        cases = ([dict(c, set="initial") for c in task.cases["initial"]]
                 + [dict(c, set="visible") for c in task.visible_upto(batch)]
                 + [dict(c, set="heldout") for c in task.cases["heldout"]])
        for i, c in enumerate(cases):
            c["id"] = f"{c['set']}-{i}"
        ev = _run_eval_container(ws, ["python3", "-I", "-B", "/harness/evaluate_ws.py", "/ws"],
                                 json.dumps([{"id": c["id"], **task.payload(c)} for c in cases]), 900)
    try:
        results = json.loads(ev.stdout.strip().splitlines()[-1])["results"]
        assert set(results) == {c["id"] for c in cases}
        # Worker-side harness failure is not a candidate failure.
        boot = [i for i, r in results.items() if r["kind"] == "bootstrap_error"]
        assert not boot, f"evaluator bootstrap failed on {len(boot)} case(s): {results[boot[0]]['value']}"
        assert pytest_rc is not None, f"no pytest status: {pt.stdout[-300:]} {pt.stderr[-300:]}"
    except Exception as e:  # noqa: BLE001 - an evaluator failure is not a candidate failure
        raise RuntimeError(f"evaluator failed for {step_dir} (rc {ev.returncode}): {e}; {ev.stderr[-300:]}")
    elig = {json.dumps(h["input"]) for h in task.eligible_heldout(batch)}
    out = {"task": task.name, "batch": batch, "pytest_rc": pytest_rc, "pytest_tail": pt.stdout[-600:], "cases": []}
    for c in cases:
        o = results[c["id"]]
        out["cases"].append({**c, "ok": is_ok(c["expected"], o), "got": o,
                             "eligible": c["set"] != "heldout" or json.dumps(c["input"]) in elig})

    def rate(sel):
        sel = list(sel)
        return {"n": len(sel), "pass": sum(x["ok"] for x in sel)}
    cs = out["cases"]
    ho = [x for x in cs if x["set"] == "heldout"]
    out["summary"] = {
        "pytest_pass": pytest_rc == 0,
        "initial": rate(x for x in cs if x["set"] == "initial"),
        "visible": rate(x for x in cs if x["set"] == "visible"),
        "heldout_all": rate(ho),
        "heldout_valid": rate(x for x in ho if x["kind"] != "invalid"),
        "heldout_eligible": rate(x for x in ho if x["eligible"]),
        **{f"heldout_{k}": rate(x for x in ho if x["kind"] == k) for k in ("inclass", "combo", "invalid")},
        # README-only positives (promised before any report) vs positives that need a new feature.
        "heldout_readme": rate(x for x in ho if x["kind"] == "combo" and x.get("from_batch") == 0),
        "heldout_extension": rate(x for x in ho if x["kind"] == "combo" and x.get("from_batch", 0) > 0),
    }
    _atomic_write(step_dir / "eval.json", out)
    _atomic_write(step_dir / "metrics.json", measure(step_dir / "ws", task))
    return out


def _step(task: Task, agent: str, arm: str, rep: int, k: int, src_ws: Path, batch: int, prompt: str) -> Path:
    step_dir = config.RUNS / task.name / agent / arm / f"r{rep}" / f"s{k}"
    label = f"{task.name}-{agent}-{arm}-r{rep}-s{k}"
    parent_fp, prompt_fp = fingerprint(src_ws), _sha(prompt)
    done = step_dir / "done.json"
    ofp = oracle_fp(task)
    if done.exists():
        d = json.loads(done.read_text())
        if d.get("parent_fp") == parent_fp and d.get("prompt_fp") == prompt_fp and d.get("batch") == batch:
            if d.get("oracle_fp") == ofp:
                return step_dir
            log(f"oracle changed for {label}: re-evaluating")
            done.unlink()
        else:
            log(f"stale {label}: inputs changed, re-running")
    agent_rec = step_dir / "agent.json"
    reuse_agent = False
    if agent_rec.exists() and (step_dir / "fp.json").exists():
        fp = json.loads((step_dir / "fp.json").read_text())
        reuse_agent = (fp == {"parent_fp": parent_fp, "prompt_fp": prompt_fp, "batch": batch}
                       and json.loads(agent_rec.read_text())["status"] in TERMINAL)
    if not reuse_agent:
        if step_dir.exists():
            shutil.rmtree(step_dir)
        step_dir.mkdir(parents=True)
        _copy_ws(src_ws, step_dir / "ws_start")
        task.write_tests(step_dir / "ws_start", batch)
        (step_dir / "prompt.txt").write_text(prompt)
        _atomic_write(step_dir / "fp.json", {"parent_fp": parent_fp, "prompt_fp": prompt_fp, "batch": batch})
        log(f"start {label}")
        rec = run_agent(agent, step_dir, label)
    else:
        rec = json.loads(agent_rec.read_text())
        log(f"re-evaluating {label} (agent output kept)")
    if rec["status"] == "infra":
        raise ChainStopped(f"{label}: infra failure after {rec['attempt']} attempts: {str(rec.get('reason'))[:200]}")
    ev = evaluate(task, step_dir, batch)
    _atomic_write(done, {"parent_fp": parent_fp, "prompt_fp": prompt_fp, "batch": batch,
                         "oracle_fp": ofp, "status": rec["status"], "model": config.MODELS[agent],
                         "effort": config.EFFORT})
    s = ev["summary"]
    log(f"done  {label} {rec['status']} {rec['wall_s']}s pytest={'ok' if s['pytest_pass'] else 'FAIL'} "
        f"visible {s['visible']['pass']}/{s['visible']['n']} heldout {s['heldout_all']['pass']}/{s['heldout_all']['n']} "
        f"(combo {s['heldout_combo']['pass']}/{s['heldout_combo']['n']})")
    return step_dir


def chain(task_name: str, agent: str, arm: str, rep: int, forks: bool = True) -> None:
    task = taskgen.get(task_name)
    n = task.n_batches
    everything = task.visible_upto(n)
    if arm in ("patch", "stepback"):
        ws = task.start
        make = prompts.patch if arm == "patch" else prompts.stepback
        for k in range(1, n + 1):
            ws = _step(task, agent, arm, rep, k, ws, k, make(task, task.visible_in(k))) / "ws"
        if arm == "patch" and forks:
            # Two forks of the same final A snapshot: redesign request vs a neutral extra session.
            _step(task, agent, "fresh", rep, 1, ws, n, prompts.fresh(task))
            _step(task, agent, "continue", rep, 1, ws, n, prompts.neutral(task))
    elif arm == "clean":
        _step(task, agent, arm, rep, 1, task.stub, n, prompts.oneshot(task, everything))
    elif arm == "allatonce":
        _step(task, agent, arm, rep, 1, task.start, n, prompts.oneshot(task, everything))
    else:
        raise ValueError(arm)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", required=True, help="comma-separated task names under task/")
    ap.add_argument("--agents", default="claude,codex")
    ap.add_argument("--reps", default="0,1,2")
    ap.add_argument("--arms", default="patch,stepback,clean,allatonce",
                    help="'fresh' and 'continue' run at the end of each patch chain")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--seed", type=int, default=None, help="shuffle the job queue with this seed")
    ap.add_argument("--no-forks", action="store_true", help="patch chains without the fresh/continue forks")
    a = ap.parse_args()
    jobs = [(t, ag, arm, int(r)) for r in a.reps.split(",") for t in a.tasks.split(",")
            for arm in a.arms.split(",") for ag in a.agents.split(",")]
    if a.seed is not None:
        random.Random(a.seed).shuffle(jobs)  # balance cell order across the queue
    jobs.sort(key=lambda j: j[2] not in ("patch", "stepback"))  # long chains first (stable)
    log(f"{len(jobs)} jobs, {a.workers} workers, runs in {config.RUNS}")
    failures = []
    with ThreadPoolExecutor(a.workers) as ex:
        futs = {ex.submit(chain, *j, forks=not a.no_forks): j for j in jobs}
        for f in as_completed(futs):
            try:
                f.result()
            except Exception as e:  # noqa: BLE001
                failures.append((futs[f], f"{type(e).__name__}: {e}"))
                log(f"CHAIN STOPPED {futs[f]}: {type(e).__name__}: {e}")
    log(f"all jobs finished; {len(failures)} chain(s) stopped")
    for j, err in failures:
        log(f"  stopped {j}: {err[:300]}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
