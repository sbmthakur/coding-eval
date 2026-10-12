"""Shared plumbing for the coding suite: build a task's workspace, add its
hidden tests, apply its reference solution, and run its checks.

A task lives in tasks/<ID>/ and is described by task.json:

  source      {"type": "dir"}  -> start from tasks/<ID>/repo/
              {"type": "git", "repo": "rocm-cli", "commit": SHA}
                               -> start from that commit of a local clone
  setup       commands run once after the workspace is built (optional)
  hidden      files the agent never sees, added only for scoring:
              {"src", "dest"}   copied to dest
              {"src", "inject"} wrapped in `mod hidden_eval { use super::*; }`
                                and inserted at the top of `mod tests` in inject
  regression  the repo's own tests; must still pass after the agent's change
  check       the hidden tests; all must pass for the task to count
  solution    {"patch": file} or {"commit": SHA}; used only by validate.py
"""
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASKS = HERE / "tasks"
CACHE = HERE / ".cache"
# Hidden tests and reference solutions live outside the suite so they can be
# kept off the machine the agent runs on. Needed only for scoring/validation.
ANSWERS = Path(os.environ.get("CODING_ANSWERS", HERE.parent / "coding-answers"))


def answers_dir(task):
    d = ANSWERS / task["id"]
    if not d.is_dir():
        raise SystemExit(f"answers for {task['id']} not found at {d}; set CODING_ANSWERS to their location")
    return d

REPOS = {
    "rocm-cli": Path(os.environ.get("ROCM_CLI_REPO", Path.home() / "workspace" / "rocm-cli")),
}

GIT_ENV = {"GIT_AUTHOR_NAME": "bench", "GIT_AUTHOR_EMAIL": "bench@localhost",
           "GIT_COMMITTER_NAME": "bench", "GIT_COMMITTER_EMAIL": "bench@localhost"}


def load_tasks(ids=None):
    tasks = []
    for path in sorted(TASKS.glob("*/task.json")):
        task = json.loads(path.read_text())
        task["dir"] = path.parent
        if not ids or task["id"] in ids:
            tasks.append(task)
    return tasks


def task_env(task):
    """Environment for every command run in a task's workspace."""
    env = dict(os.environ, **GIT_ENV)
    if task["lang"] == "rust":
        # One warm target dir per task: rebuilding the workspace from cold for
        # every attempt would dominate the timing.
        env["CARGO_TARGET_DIR"] = str(CACHE / "target" / task["id"])
    return env


def sh(cmd, cwd, env, timeout=1800, wrap=None):
    """Run a shell command; return (ok, combined output).

    `wrap(cmd, cwd)` turns the command into an argv that runs it elsewhere
    (the runner uses it to score inside the sandbox).
    """
    argv = wrap(cmd, cwd) if wrap else ["sh", "-c", cmd]
    try:
        p = subprocess.run(argv, cwd=cwd, env=env, capture_output=True,
                           text=True, timeout=timeout)
    except subprocess.TimeoutExpired as e:
        return False, f"timed out after {timeout}s\n{e.stdout or ''}{e.stderr or ''}"
    return p.returncode == 0, p.stdout + p.stderr


def _git(args, cwd, env):
    subprocess.run(["git", *args], cwd=cwd, env=env, check=True, capture_output=True)


def materialize(task, dest):
    """Build a fresh workspace for `task` at `dest`, committed as `base`."""
    dest = Path(dest)
    if dest.exists():
        shutil.rmtree(dest)
    src = task["source"]
    if src["type"] == "dir":
        shutil.copytree(task["dir"] / "repo", dest,
                        ignore=shutil.ignore_patterns("node_modules", "__pycache__"))
    else:
        dest.mkdir(parents=True)
        archive = subprocess.run(["git", "-C", str(REPOS[src["repo"]]), "archive", src["commit"]],
                                 check=True, capture_output=True).stdout
        subprocess.run(["tar", "-x", "-C", str(dest)], input=archive, check=True)
    env = task_env(task)
    _git(["init", "-q"], dest, env)
    (dest / ".git" / "info" / "exclude").write_text("node_modules/\n__pycache__/\ntarget/\n")
    _git(["add", "-A"], dest, env)
    _git(["commit", "-qm", "base"], dest, env)
    for cmd in task.get("setup", []):
        ok, out = sh(cmd, dest, env)
        if not ok:
            raise RuntimeError(f"{task['id']} setup failed: {cmd}\n{out}")
    return dest


MOD_TESTS = re.compile(r"^mod tests \{\s*$", re.M)


def _inject(target, body):
    text = target.read_text()
    m = MOD_TESTS.search(text)
    if not m:
        raise RuntimeError(f"no `mod tests {{` in {target}")
    inner = "".join(f"        {line}" if line.strip() else line
                    for line in body.splitlines(keepends=True))
    block = f"\n    mod hidden_eval {{\n        use super::*;\n\n{inner}    }}\n"
    target.write_text(text[:m.end()] + block + text[m.end():])


def install_hidden(task, dest):
    dest = Path(dest)
    for h in task["hidden"]:
        src = answers_dir(task) / h["src"]
        if "inject" in h:
            _inject(dest / h["inject"], src.read_text())
        else:
            out = dest / h["dest"]
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(src, out)


def apply_solution(task, dest):
    sol, env = task["solution"], task_env(task)
    if "patch" in sol:
        patch = (answers_dir(task) / sol["patch"]).read_bytes()
    else:
        repo = REPOS[task["source"]["repo"]]
        patch = subprocess.run(["git", "-C", str(repo), "diff", "--binary",
                                task["source"]["commit"], sol["commit"]],
                               check=True, capture_output=True).stdout
    subprocess.run(["git", "apply", "--whitespace=nowarn", "-"], cwd=dest, env=env,
                   input=patch, check=True, capture_output=True)


def run_all(cmds, task, dest, wrap=None, retries=0):
    """Run commands in order; stop at the first failure.

    A failing command is re-run up to `retries` times. Returns
    (ok, log, retried_into_pass).
    """
    env, log, flaky = task_env(task), [], False
    for cmd in cmds:
        for attempt in range(retries + 1):
            ok, out = sh(cmd, dest, env, wrap=wrap)
            log.append(f"$ {cmd}" + (f"  (retry {attempt})" if attempt else "") + f"\n{out}")
            if ok:
                flaky = flaky or attempt > 0
                break
        else:
            return False, "\n".join(log), flaky
    return True, "\n".join(log), flaky


def score(task, dest, wrap=None):
    """Score a finished workspace: own tests first, then the hidden ones.

    The repo's own tests get one retry: a few upstream rocm-cli tests are
    flaky, and a flake must not count as the agent breaking something. A pass
    on retry is recorded as `regression_flaky`.
    """
    regression_ok, regression_log, flaky = run_all(task["regression"], task, dest, wrap, retries=1)
    install_hidden(task, dest)
    check_ok, check_log, _ = run_all(task["check"], task, dest, wrap)
    return {"regression": regression_ok, "regression_flaky": flaky, "check": check_ok,
            "solved": regression_ok and check_ok,
            "log": regression_log + "\n" + check_log}
