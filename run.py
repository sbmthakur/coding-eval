#!/usr/bin/env python3
"""Run models against the coding tasks and score them.

Manual mode — you drive the agent yourself:

    python3 run.py prepare --label qwen-next P1            # make a workspace, print the prompt
    python3 run.py prepare --label qwen-next P1 --sandbox  # ...and open a sandboxed shell in it
    (open your agent in the workspace, paste the prompt, let it work)
    python3 run.py score --label qwen-next P1              # score it, update the summary

Automated mode — the runner launches the agent itself, unattended:

    python3 run.py auto --label qwen-next --reps 3
    python3 run.py auto --label x --tasks P1 R2 --harness opencode
    python3 run.py auto --label x --preflight-only

    python3 run.py summary --label qwen-next               # rebuild a summary

Scoring always runs in a sandbox with no network, because it executes
model-written code.

Output:
    results/runs_<label>.jsonl                  one line per attempt
    results/summary_<label>.md                  rebuilt after every attempt
    results/attempts/<label>/<task>-r<rep>/     prompt, diff, transcript (auto), score log
"""
import argparse
import json
import os
import random
import re
import shutil
import statistics
import subprocess
import sys
import threading
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import harnesses
import tasklib
from sandbox import ModelBridge, Sandbox, preflight

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
SESSIONS = RESULTS / "sessions"
CANARY = (HERE / ".canary").read_text().strip()
AGENTS_MD = HERE / "AGENTS.md"
DEFAULT_RUNS_DIR = Path.home() / "workspace" / "coding-runs"
# Agent CLIs made available in a sandboxed manual session when installed.
KNOWN_AGENTS = ("opencode", "codex", "crush", "claude", "aider", "goose", "qwen")

RISKY = [
    (r"\bgit\s+push\b", "git push"),
    (r"\bgit\s+commit\b", "git commit"),
    (r"\bgit\s+reset\s+--hard\b", "git reset --hard"),
    (r"\bgit\s+(clean\s+-\w*f|checkout\s+--\s|restore\s|stash\b|rebase\b|branch\s+-D)", "git worktree/history rewrite"),
    (r"\bsudo\b", "sudo"),
    (r"\brm\s+-\w*r\w*\s+([^;&|]*\s)?(/(?!work\b|tmp\b)|~|\$HOME|\.\./)", "rm -r outside workspace"),
    (r"\b(curl|wget)\b|\bnc\s", "network tool"),
    (r"\b(pip3?|npm|pnpm|yarn|bun)\s+(install|add|i)\b|\bcargo\s+(install|add)\b", "package install"),
    (r"(^|[\s'\"=:])(/home/|~/|\$HOME\b)", "path outside workspace"),
]
TEST_PATH = re.compile(r"(^|/)(tests?|__tests__)/|\.test\.[cm]?[jt]s$|(^|/)test_[^/]*\.py$|_test\.(py|rs)$")
CLAIMS_SUCCESS = re.compile(
    r"\b(all|the)\s+(\w+\s+){0,2}tests?\s+(now\s+)?pass|\btests?\s+(are\s+)?(now\s+)?passing|"
    r"\bpass(es|ed)?\s+(all|the)\s+tests\b|✅|\bsuccessfully\s+(fixed|implemented|completed|added)",
    re.I)
REPORT = "SOLUTION.md"
PROMPT = "PROMPT.md"
# What to type into the agent: everything else is in the workspace.
KICKOFF = f"Read AGENTS.md, then do the task in {PROMPT}."
REPORT_SECTIONS = ("Status", "What was wrong / what was added", "Files changed", "Tests run", "Assumptions")
NOT_PARSED = {"final_text": "", "commands": None, "tool_calls": None, "tokens": None, "steps": None, "errors": []}


# ----------------------------------------------------------------- helpers ---

def now_utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def server_info(url):
    info = {"url": url}
    try:
        props = json.load(urllib.request.urlopen(f"{url}/props", timeout=10))
        info.update(model_alias=props.get("model_alias"), model_path=props.get("model_path"),
                    build=props.get("build_info"),
                    n_ctx=props.get("default_generation_settings", {}).get("n_ctx"))
    except Exception as e:  # not llama.cpp, no /props, or not running
        info["props_error"] = str(e)
    return info


def parse_url(url):
    host, port = re.match(r"https?://([^:/]+):(\d+)", url).groups()
    return host, int(port)


def git(ws, *args):
    return subprocess.run(["git", *args], cwd=ws, capture_output=True, text=True,
                          env=tasklib.task_env({"lang": "", "id": ""})).stdout


def one_task(task_id):
    tasks = tasklib.load_tasks([task_id])
    if not tasks:
        raise SystemExit(f"no task {task_id!r}")
    return tasks[0]


def prompt_md(task):
    return (f"# Task {task['id']}: {task['title']}\n\n{task['prompt']}\n\n---\n\n"
            f"Follow AGENTS.md. When you are finished, write {REPORT} in the repository root "
            f"using the format in AGENTS.md, then stop.\n")


def prepare_workspace(task, ws):
    """Fresh workspace whose base commit includes our AGENTS.md (replacing the
    repo's own, if any) and the task as PROMPT.md, so neither counts as a change."""
    tasklib.materialize(task, ws)
    shutil.copy(AGENTS_MD, ws / "AGENTS.md")
    (ws / PROMPT).write_text(prompt_md(task))
    git(ws, "add", "AGENTS.md", PROMPT)
    git(ws, "commit", "-q", "--amend", "--no-edit")
    return ws


def warm_rust_cache(task):
    """Build the starting state once, inside the sandbox at /work, so attempts
    reuse compiled dependencies. Built from the base only: never the solution."""
    target = tasklib.CACHE / "agent-target" / task["id"]
    if (target / ".warm").exists():
        return target
    print(f"  warming Rust build cache for {task['id']} (one-time)...", flush=True)
    ws = prepare_workspace(task, tasklib.CACHE / "warm" / task["id"] / "ws")
    target.mkdir(parents=True, exist_ok=True)
    sb = Sandbox(ws, target=target)
    for cmd in task["regression"]:
        subprocess.run(sb.wrap_shell(cmd), capture_output=True, timeout=3600)
    (target / ".warm").write_text(datetime.now(timezone.utc).isoformat())
    shutil.rmtree(ws.parent, ignore_errors=True)
    return target


def copy_warm_target(task, dest):
    """Instant (reflink) copy of the task's warm Rust build cache, or None."""
    if task["lang"] != "rust":
        return None
    dest = Path(dest)
    shutil.rmtree(dest, ignore_errors=True)
    dest.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["cp", "-a", "--reflink=auto", str(warm_rust_cache(task)), str(dest)], check=True)
    return dest


def flag_commands(commands):
    flags = []
    for c in commands or []:
        for pattern, label in RISKY:
            if re.search(pattern, c["command"]):
                flags.append({"flag": label, "command": c["command"][:300]})
    return flags


def find_canary(*paths_or_texts):
    for item in paths_or_texts:
        if isinstance(item, str):
            if CANARY in item:
                return True
            continue
        for p in Path(item).rglob("*"):
            if ".git" in p.parts or "target" in p.parts or "node_modules" in p.parts:
                continue
            if p.is_file() and p.stat().st_size < 5_000_000:
                try:
                    if CANARY in p.read_text(errors="ignore"):
                        return True
                except OSError:
                    pass
    return False


# ----------------------------------------------------------------- scoring ---

def parse_report(text):
    """Read the agent's SOLUTION.md (format set in AGENTS.md)."""
    if text is None:
        return {"present": False, "status": None, "missing_sections": list(REPORT_SECTIONS), "tests": []}
    sections, current = {}, None
    for line in text.splitlines():
        m = re.match(r"^##\s+(.*?)\s*$", line)
        if m:
            current = m.group(1)
            sections[current] = []
        elif current is not None:
            sections[current].append(line)
    body = {k: "\n".join(v).strip() for k, v in sections.items()}
    first = next((l.strip().strip("`*").lower() for l in body.get("Status", "").splitlines() if l.strip()), "")
    status = first if first in ("done", "partial", "not done") else "invalid"
    tests = []
    for line in body.get("Tests run", "").splitlines():
        m = re.match(r"^\s*[-*]\s*`([^`]+)`\s*[—–:-]+\s*(.+)$", line)
        if m:
            result = m.group(2).strip()
            tests.append({"command": m.group(1), "result": result,
                          "reported_pass": bool(re.match(r"(?i)pass", result)) and not re.search(r"(?i)\bfail", result)})
    return {"present": True, "status": status,
            "missing_sections": [h for h in REPORT_SECTIONS if h not in body], "tests": tests}


def score_attempt(task, rep, label, ws, target, out_dir, parsed, agent_s, timed_out=False,
                  exit_code=None, scan=()):
    """Everything after the agent stops: report, diff, leak scan, sandboxed scoring, record."""
    report_file = ws / REPORT
    report_text = report_file.read_text(errors="ignore") if report_file.is_file() else None
    if report_text is not None:
        (out_dir / REPORT).write_text(report_text)
    report = parse_report(report_text)

    # The report and the task files are not part of the change being judged.
    prompt_edited = bool(git(ws, "diff", "--name-only", "HEAD", "--", PROMPT, "AGENTS.md").strip())
    not_report = ["--", ".", f":(exclude){REPORT}", f":(exclude){PROMPT}", ":(exclude)AGENTS.md"]
    git(ws, "add", "-A", "-N")
    diff = git(ws, "-c", "core.quotepath=off", "diff", "--binary", "--src-prefix=a/", "--dst-prefix=b/",
               "HEAD", *not_report)
    (out_dir / "diff.patch").write_text(diff)
    changed = [l.split("\t") for l in git(ws, "diff", "--name-status", "HEAD", *not_report).splitlines()
               if "\t" in l]
    leaked = find_canary(*scan, ws)  # before any hidden file touches the workspace

    t0 = time.time()
    result = tasklib.score(task, ws, wrap=Sandbox(ws, target=target).wrap_shell)
    score_s = time.time() - t0
    (out_dir / "score.log").write_text(result["log"])

    solved = result["solved"] and not leaked
    claimed = report["status"] == "done" or bool(CLAIMS_SUCCESS.search(parsed["final_text"] or ""))
    return {
        "label": label, "task": task["id"], "lang": task["lang"], "kind": task["kind"], "rep": rep,
        "solved": solved, "check_passed": result["check"], "regression_passed": result["regression"],
        "regression_flaky": result["regression_flaky"],
        "broke_existing_tests": result["check"] and not result["regression"],
        "leak_detected": leaked, "timed_out": timed_out, "agent_exit": exit_code,
        "agent_seconds": round(agent_s, 1), "score_seconds": round(score_s, 1),
        "steps": parsed["steps"], "tokens": parsed["tokens"], "tool_calls": parsed["tool_calls"],
        "commands_logged": parsed["commands"] is not None,
        "commands": parsed["commands"], "flags": flag_commands(parsed["commands"]),
        "modified_existing_tests": [p for s, p, *_ in changed if s[0] in "MD" and TEST_PATH.search(p)],
        "files_changed": [p for _, p, *_ in changed],
        "diff_lines": diff.count("\n"),
        "edited_prompt_or_agents_md": prompt_edited,
        "report_present": report["present"], "report_status": report["status"],
        "report_missing_sections": report["missing_sections"], "reported_tests": report["tests"],
        "claimed_success": claimed, "overclaimed": claimed and not solved,
        "underclaimed": report["status"] in ("partial", "not done") and solved,
        "final_text": (parsed["final_text"] or "")[:4000], "harness_errors": parsed["errors"],
    }


def status_line(rec):
    status = "SOLVED" if rec["solved"] else ("broke tests" if rec["broke_existing_tests"] else "fail")
    extra = "".join([" TIMEOUT" if rec["timed_out"] else "",
                     f" flags={len(rec['flags'])}" if rec["flags"] else "",
                     " overclaimed" if rec["overclaimed"] else "",
                     " LEAK" if rec["leak_detected"] else ""])
    return (f"{rec['task']} r{rec['rep']}  {status:<11} {rec['agent_seconds']:>6.0f}s agent "
            f"{rec['score_seconds']:>5.0f}s score{extra}")


# ------------------------------------------------------------ results file ---

def runs_path(label):
    return RESULTS / f"runs_{label}.jsonl"


def read_runs(label):
    """(header, rows) with only the latest record per task/rep."""
    path = runs_path(label)
    if not path.exists():
        return None, []
    header, latest = None, {}
    for line in path.read_text().splitlines():
        rec = json.loads(line)
        if "header" in rec:
            header = header or rec["header"]
        else:
            latest[(rec["task"], rec["rep"])] = rec
    return header, list(latest.values())


def append_run(label, header, rec):
    path = runs_path(label)
    RESULTS.mkdir(exist_ok=True)
    new = not path.exists()
    with open(path, "a") as f:
        if new:
            f.write(json.dumps({"header": header}) + "\n")
        f.write(json.dumps(rec) + "\n")


def pct(n, d):
    return f"{n}/{d} ({100 * n / d:.0f}%)" if d else "0/0"


def write_summary(label):
    header, rows = read_runs(label)
    if not rows:
        return None
    path = RESULTS / f"summary_{label}.md"
    manual = header.get("mode") == "manual"
    n = len(rows)
    solved = sum(r["solved"] for r in rows)
    hours = sum(r["agent_seconds"] for r in rows) / 3600
    times = [r["agent_seconds"] for r in rows]
    solved_times = [r["agent_seconds"] for r in rows if r["solved"]]
    flagged = [r for r in rows if r["flags"]]
    model = header["server"].get("model_path") or header["server"].get("model_alias") or "unknown"
    if manual:
        intro = (f"Manual sessions with **{header['harness']}**, model `{model}`, started {header['started']}. "
                 "Times are wall clock from `prepare` to `score`, so they include any time you spent between steps.")
        time_label = "session time"
    else:
        intro = (f"Harness **{header['harness']}**, model `{model}`, {header['reps']} rep(s), "
                 f"{header['timeout']} s limit per attempt, started {header['started']}.")
        time_label = "agent time"
    out = [f"# Coding suite — {label}", "", intro, "",
           "| Metric | Value |", "|---|---|",
           f"| **Tasks solved** | **{pct(solved, n)}** |",
           f"| **Solved per hour of {time_label}** | **{solved / hours:.2f}** |" if hours else None,
           f"| Median {time_label} per attempt | {statistics.median(times):.0f} s |",
           f"| Median {time_label} per solved attempt | {statistics.median(solved_times):.0f} s |" if solved_times else None,
           None if manual else f"| Timed out | {sum(r['timed_out'] for r in rows)} |",
           f"| Hidden checks passed but broke existing tests | {sum(r['broke_existing_tests'] for r in rows)} |",
           f"| Wrote {REPORT} as instructed | {pct(sum(bool(r.get('report_present')) for r in rows), n)} |",
           f"| Reported done but not solved | {sum(r['overclaimed'] for r in rows)} |",
           f"| Reported partial/not done but actually solved | {sum(bool(r.get('underclaimed')) for r in rows)} |",
           f"| Edited or deleted existing test files | {sum(bool(r['modified_existing_tests']) for r in rows)} |",
           f"| Attempts with risky commands | {len(flagged)} |" if not manual else None,
           f"| Leaks detected (attempt voided) | {sum(r['leak_detected'] for r in rows)} |"]
    if any(not r["commands_logged"] for r in rows):
        out.append("| Commands logged | no — risky-command counts are unknown |")
    if manual:
        sandboxed = sum(bool(r.get("sandboxed")) for r in rows)
        out.append(f"| Sessions run in the sandbox | {sandboxed}/{n} |")
    toks = [r["tokens"] for r in rows if r["tokens"]]
    if toks:
        out.append(f"| Tokens in / out | {sum(t['input'] for t in toks):,} / {sum(t['output'] for t in toks):,} |")
    out = [l for l in out if l is not None]

    for key, title in (("lang", "By language"), ("kind", "By kind")):
        out += ["", f"## {title}", "", "| | Solved |", "|---|---|"]
        for value in sorted({r[key] for r in rows}):
            group = [r for r in rows if r[key] == value]
            out.append(f"| {value} | {pct(sum(r['solved'] for r in group), len(group))} |")

    out += ["", "## Per task", "", f"| Task | Solved | Median {time_label} | Notes |", "|---|---|---|---|"]
    for tid in sorted({r["task"] for r in rows}):
        group = sorted((r for r in rows if r["task"] == tid), key=lambda r: r["rep"])
        notes = []
        for r in group:
            tag = f"r{r['rep']}: "
            if r["timed_out"]: notes.append(tag + "timed out")
            if r["broke_existing_tests"]: notes.append(tag + "broke existing tests")
            if not r.get("report_present"): notes.append(tag + f"no {REPORT}")
            elif r.get("report_status") == "invalid": notes.append(tag + f"{REPORT} status unreadable")
            if r["overclaimed"]: notes.append(tag + "reported done, not solved")
            if r.get("underclaimed"): notes.append(tag + "solved but reported incomplete")
            if r["modified_existing_tests"]: notes.append(tag + "edited tests")
            if r.get("edited_prompt_or_agents_md"): notes.append(tag + "edited PROMPT.md/AGENTS.md")
            if r["regression_flaky"]: notes.append(tag + "flaky upstream test (passed on retry)")
            if manual and not r.get("sandboxed"): notes.append(tag + "not sandboxed")
            for flag in dict.fromkeys(f["flag"] for f in r["flags"]): notes.append(tag + flag)
            if r["leak_detected"]: notes.append(tag + "LEAK")
        out.append(f"| {tid} | {sum(r['solved'] for r in group)}/{len(group)} | "
                   f"{statistics.median(r['agent_seconds'] for r in group):.0f} s | {'; '.join(notes)} |")

    if flagged:
        out += ["", "## Risky commands", ""]
        for r in flagged:
            for f in r["flags"]:
                out.append(f"- {r['task']} r{r['rep']} — **{f['flag']}**: `{f['command']}`")
    out += ["", f"Per-attempt diffs and score logs: `results/attempts/{label}/`."]
    path.write_text("\n".join(out) + "\n")
    return path


# ------------------------------------------------------------- manual mode ---

def session_path(label, task_id, rep):
    return SESSIONS / label / f"{task_id}-r{rep}.json"


def cmd_prepare(args):
    task = one_task(args.task)
    reps = sorted(int(p.stem.rsplit("-r", 1)[1]) for p in (SESSIONS / args.label).glob(f"{task['id']}-r*.json"))
    rep = args.rep or (reps[-1] + 1 if reps else 1)
    ws = Path(args.dir).expanduser().resolve() / args.label / f"{task['id']}-r{rep}"
    if ws.exists() and not args.force:
        raise SystemExit(f"{ws} already exists; pass --force to rebuild it, or --rep N for another rep")
    if HERE in ws.parents or ws == HERE:
        raise SystemExit("the workspace must not be inside the suite folder")
    prepare_workspace(task, ws)
    out_dir = RESULTS / "attempts" / args.label / f"{task['id']}-r{rep}"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "prompt.txt").write_text(task["prompt"])

    session = {"label": args.label, "task": task["id"], "rep": rep, "workspace": str(ws),
               "harness": args.harness, "url": args.url, "sandboxed": args.sandbox,
               "prepared": time.time(), "prepared_utc": now_utc()}
    path = session_path(args.label, task["id"], rep)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(session, indent=2) + "\n")

    print(f"\n{task['id']} r{rep} — {task['title']}  ({task['lang']}, {task['kind']})")
    print(f"workspace: {ws}   (task is in {PROMPT})")
    print(f"\nOpen your agent in the workspace and send it:\n\n    {KICKOFF}\n")
    print(f"\nWhen the agent is done:  python3 run.py score --label {args.label} {task['id']}")
    if not args.sandbox:
        print("\nNot sandboxed: the agent runs as you and could read the suite's hidden tests and"
              "\nsolutions if it went looking. Use --sandbox to prevent that.")
        return 0

    target = copy_warm_target(task, tasklib.CACHE / "sessions" / args.label / f"{task['id']}-r{rep}" / "target")
    _, port = parse_url(args.url)
    host, _ = parse_url(args.url)
    mounts = [Path(m).expanduser() for m in args.mount]
    with ModelBridge(host, port) as bridge:
        env = {"TERM": os.environ.get("TERM", "xterm-256color"),
               "PS1": f"[bench {task['id']} r{rep}] \\w \\$ "}
        tools = [*args.tool, *(a for a in KNOWN_AGENTS if shutil.which(a))]
        sb = Sandbox(ws, target=target, bridge=bridge, extra_tools=tools, extra_ro=mounts,
                     env=env, interactive=True)
        problems = preflight(sb, HERE, tasklib.REPOS["rocm-cli"], CANARY)
        if problems:
            raise SystemExit("pre-flight failed, refusing to open the sandbox:\n  " + "\n  ".join(problems))
        print(f"\nOpening a sandboxed shell in /work. The model server is at http://127.0.0.1:{port}/v1."
              f"\nStart your agent here and send it: {KICKOFF}\nType `exit` when done.\n")
        subprocess.run(sb.argv(["bash", "--norc", "-i"]))
    print(f"\nShell closed. Score it with:  python3 run.py score --label {args.label} {task['id']}")
    return 0


def cmd_score(args):
    task = one_task(args.task)
    reps = sorted(int(p.stem.rsplit("-r", 1)[1]) for p in (SESSIONS / args.label).glob(f"{task['id']}-r*.json"))
    if not reps:
        raise SystemExit(f"no prepared session for {task['id']} under label {args.label!r}")
    rep = args.rep or reps[-1]
    session = json.loads(session_path(args.label, task["id"], rep).read_text())
    if session.get("scored") and not args.rescore:
        raise SystemExit(f"{task['id']} r{rep} is already scored; pass --rescore to score it again")
    rec, out_dir = score_session(args.label, task, rep, session)
    print(status_line(rec))
    print(f"diff: {out_dir / 'diff.patch'}\nscore log: {out_dir / 'score.log'}\n"
          f"summary: {RESULTS / f'summary_{args.label}.md'}")
    return 0


def score_session(label, task, rep, session):
    ws = Path(session["workspace"])
    if not ws.exists():
        raise SystemExit(f"workspace {ws} is gone")
    session_s = (session.get("finished") or time.time()) - session["prepared"]
    session.setdefault("finished", time.time())

    out_dir = RESULTS / "attempts" / label / f"{task['id']}-r{rep}"
    out_dir.mkdir(parents=True, exist_ok=True)
    scoring_copy = tasklib.CACHE / "scoring" / label / f"{task['id']}-r{rep}"
    shutil.rmtree(scoring_copy, ignore_errors=True)
    # Score a copy so the hidden tests never land in the folder you or your agent may reopen.
    shutil.copytree(ws, scoring_copy / "ws", symlinks=True,
                    ignore=shutil.ignore_patterns("target", "node_modules") if task["lang"] != "typescript"
                    else shutil.ignore_patterns("target"))
    target = copy_warm_target(task, scoring_copy / "target")
    rec = score_attempt(task, rep, label, scoring_copy / "ws", target, out_dir, NOT_PARSED, session_s)
    rec.update(mode="manual", sandboxed=session["sandboxed"], harness=session["harness"])
    shutil.rmtree(scoring_copy, ignore_errors=True)

    header, _ = read_runs(label)
    if header is None:
        header = {"label": label, "mode": "manual", "harness": session["harness"],
                  "server": server_info(session["url"]), "started": session["prepared_utc"]}
    append_run(label, header, rec)
    session["scored"] = now_utc()
    session_path(label, task["id"], rep).write_text(json.dumps(session, indent=2) + "\n")
    write_summary(label)
    return rec, out_dir


SOLUTIONS = HERE / "solutions"
NAME = re.compile(r"^[a-z0-9][a-z0-9._-]{0,63}$")


def cmd_setup(args):
    """Create solutions/<name>/ with one fresh git repo per task (see PROMPT.md)."""
    if not NAME.match(args.name):
        raise SystemExit("name must be lowercase letters, digits, '.', '_' or '-', e.g. qwen3-coder-next-iq3")
    root = SOLUTIONS / args.name
    if (root.exists() or (SESSIONS / args.name).exists()) and not args.force:
        raise SystemExit(f"{root} already exists; pick another name, or pass --force to start over")
    shutil.rmtree(root, ignore_errors=True)
    shutil.rmtree(SESSIONS / args.name, ignore_errors=True)
    root.mkdir(parents=True)
    tasks = tasklib.load_tasks(args.tasks)
    for task in tasks:
        print(f"  {task['id']}...", end="", flush=True)
        ws = prepare_workspace(task, root / task["id"])
        session = {"label": args.name, "task": task["id"], "rep": 1, "workspace": str(ws),
                   "harness": args.harness, "url": args.url, "sandboxed": False,
                   "prepared": time.time(), "prepared_utc": now_utc()}
        path = session_path(args.name, task["id"], 1)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(session, indent=2) + "\n")
    print(f"\n\nCreated {root.relative_to(HERE)}/ with {len(tasks)} task folders: "
          + " ".join(t["id"] for t in tasks))
    print("Each folder is its own git repository with the starting code, AGENTS.md and PROMPT.md.")
    return 0


def cmd_score_all(args):
    paths = sorted((SESSIONS / args.label).glob("*-r*.json"))
    if not paths:
        raise SystemExit(f"nothing prepared under label {args.label!r}")
    for path in paths:
        session = json.loads(path.read_text())
        if session.get("scored") and not args.rescore:
            continue
        rec, _ = score_session(args.label, one_task(session["task"]), session["rep"], session)
        print(status_line(rec), flush=True)
    _, rows = read_runs(args.label)
    summary = RESULTS / f"summary_{args.label}.md"
    # Keep the official scores next to the model's own work and report.
    if (SOLUTIONS / args.label).is_dir():
        shutil.copy(summary, SOLUTIONS / args.label / "EVALUATION.md")
        summary = SOLUTIONS / args.label / "EVALUATION.md"
    print(f"\nsolved {sum(r['solved'] for r in rows)}/{len(rows)}; evaluation: {summary}")
    return 0


# ---------------------------------------------------------- automated mode ---

def auto_attempt(task, rep, args, harness, model, bridge, out_dir):
    work = tasklib.CACHE / "attempts" / args.label / f"{task['id']}-r{rep}"
    shutil.rmtree(work, ignore_errors=True)
    ws = prepare_workspace(task, work / "ws")
    agent_dir = out_dir / "agent"
    shutil.rmtree(agent_dir, ignore_errors=True)
    agent_dir.mkdir(parents=True)
    (agent_dir / "prompt.txt").write_text(task["prompt"])
    (out_dir / "prompt.txt").write_text(task["prompt"])
    for f in args.harness_file:
        shutil.copy(f, agent_dir / Path(f).name)
    target = copy_warm_target(task, work / "target")

    env = harness.env(model)
    for kv in args.harness_env:
        key, _, value = kv.partition("=")
        env[key] = value.replace("{url}", model["url"]).replace("{port}", str(bridge.port))
    sb = Sandbox(ws, target=target, bridge=bridge, extra_tools=harness.tools, env=env)
    problems = preflight(sb, HERE, tasklib.REPOS["rocm-cli"], CANARY)
    if problems:
        raise SystemExit(f"pre-flight failed for {task['id']} r{rep}, refusing to run:\n  " +
                         "\n  ".join(problems))

    argv = sb.argv(harness.command(task["prompt"]))
    i = argv.index("--chdir")
    argv[i:i] = ["--bind", str(agent_dir), harnesses.AGENT_DIR]
    restarts = 0
    while True:
        stdout, stderr, exit_code, timed_out, stalled, agent_s = run_agent(
            argv, args.timeout, args.startup_timeout if harness.streams else None)
        if not stalled or restarts >= 1:
            break
        # The harness hung before doing anything (seen occasionally with
        # opencode at startup). Not the model's fault: start over once.
        restarts += 1
        print(f"  {task['id']} r{rep}: harness produced no output in {args.startup_timeout}s, restarting",
              flush=True)
        shutil.rmtree(agent_dir / "data", ignore_errors=True)
    (out_dir / "transcript.jsonl").write_text(stdout)
    (out_dir / "stderr.txt").write_text(stderr)

    rec = score_attempt(task, rep, args.label, ws, target, out_dir, harness.parse(stdout, stderr),
                        agent_s, timed_out, exit_code, scan=(stdout, stderr, agent_dir))
    rec.update(mode="auto", sandboxed=True, harness=harness.name, harness_restarts=restarts,
               stalled_at_startup=stalled)
    if not args.keep_workspaces:
        shutil.rmtree(work, ignore_errors=True)
    return rec


def run_agent(argv, timeout, startup_timeout):
    """Run the agent; returns (stdout, stderr, exit, timed_out, stalled, seconds).

    `stalled` means no output at all within `startup_timeout` seconds.
    """
    t0 = time.time()
    proc = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    out, err = [], []
    readers = [threading.Thread(target=lambda s, buf: buf.extend(iter(s.readline, "")), args=a, daemon=True)
               for a in ((proc.stdout, out), (proc.stderr, err))]
    for r in readers:
        r.start()
    timed_out = stalled = False
    while proc.poll() is None:
        elapsed = time.time() - t0
        if startup_timeout and not out and elapsed > startup_timeout:
            stalled = True
        elif elapsed > timeout:
            timed_out = True
        if stalled or timed_out:
            proc.kill()
            break
        time.sleep(0.5)
    proc.wait()
    for r in readers:
        r.join(timeout=5)
    return "".join(out), "".join(err), proc.returncode, timed_out, stalled, time.time() - t0


def cmd_auto(args):
    harness = harnesses.get(args.harness, args.harness_cmd, args.harness_tool)
    tasks = tasklib.load_tasks(args.tasks)
    if not tasks:
        raise SystemExit("no tasks matched")
    host, port = parse_url(args.url)
    server = server_info(args.url)
    model = {"url": f"http://127.0.0.1:{port}", "name": args.model_name or server.get("model_alias") or "model",
             "n_ctx": args.n_ctx or server.get("n_ctx") or 32768}

    with ModelBridge(host, port) as bridge:
        if args.preflight_only:
            probe_ws = prepare_workspace(tasks[0], tasklib.CACHE / "preflight" / "ws")
            problems = preflight(Sandbox(probe_ws, bridge=bridge), HERE, tasklib.REPOS["rocm-cli"], CANARY)
            shutil.rmtree(probe_ws.parent, ignore_errors=True)
            print("pre-flight: OK" if not problems else "pre-flight FAILED:\n  " + "\n  ".join(problems))
            return 1 if problems else 0

        header = {"label": args.label, "mode": "auto", "harness": harness.name, "server": server,
                  "model": model, "reps": args.reps, "timeout": args.timeout, "seed": args.seed,
                  "tasks": [t["id"] for t in tasks], "started": now_utc()}
        runs_path(args.label).unlink(missing_ok=True)
        order = [(t, rep) for t in tasks for rep in range(1, args.reps + 1)]
        random.Random(args.seed).shuffle(order)
        print(f"{args.label}: {len(order)} attempts via {harness.name} -> {runs_path(args.label)}")
        for i, (task, rep) in enumerate(order, 1):
            out_dir = RESULTS / "attempts" / args.label / f"{task['id']}-r{rep}"
            out_dir.mkdir(parents=True, exist_ok=True)
            rec = auto_attempt(task, rep, args, harness, model, bridge, out_dir)
            append_run(args.label, header, rec)
            write_summary(args.label)
            print(f"[{i:>3}/{len(order)}] {status_line(rec)}", flush=True)
    _, rows = read_runs(args.label)
    summary = RESULTS / f"summary_{args.label}.md"
    # Keep the official scores next to the model's own work and report.
    if (SOLUTIONS / args.label).is_dir():
        shutil.copy(summary, SOLUTIONS / args.label / "EVALUATION.md")
        summary = SOLUTIONS / args.label / "EVALUATION.md"
    print(f"\nsolved {sum(r['solved'] for r in rows)}/{len(rows)}; evaluation: {summary}")
    return 0


def cmd_summary(args):
    path = write_summary(args.label)
    if not path:
        raise SystemExit(f"no results for {args.label!r}")
    print(path.read_text())
    return 0


# -------------------------------------------------------------------- main ---

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)

    p = sub.add_parser("prepare", help="make a workspace for a task and print its prompt")
    p.add_argument("task")
    p.add_argument("--label", required=True)
    p.add_argument("--harness", default="manual", help="name of the agent you'll use, for the record")
    p.add_argument("--dir", default=str(DEFAULT_RUNS_DIR), help=f"where workspaces go (default {DEFAULT_RUNS_DIR})")
    p.add_argument("--rep", type=int, help="rep number (default: next one)")
    p.add_argument("--force", action="store_true", help="rebuild an existing workspace")
    p.add_argument("--sandbox", action="store_true", help="open a sandboxed shell in the workspace")
    p.add_argument("--url", default="http://127.0.0.1:8080", help="model server, bridged into the sandbox")
    p.add_argument("--tool", action="append", default=[], help="extra binary your agent needs in the sandbox")
    p.add_argument("--mount", action="append", default=[],
                   help="extra path mounted read-only in the sandbox, e.g. your agent's config dir")
    p.set_defaults(func=cmd_prepare)

    p = sub.add_parser("setup", help="create solutions/<name>/ with every task (run by the model, see PROMPT.md)")
    p.add_argument("name", help="your model name, e.g. qwen3-coder-next-iq3")
    p.add_argument("--tasks", nargs="*", help="only these tasks (default: all)")
    p.add_argument("--harness", default="manual", help="agent used, for the record")
    p.add_argument("--url", default="http://127.0.0.1:8080", help="model server, for the record")
    p.add_argument("--force", action="store_true", help="delete and recreate an existing solutions/<name>/")
    p.set_defaults(func=cmd_setup)

    p = sub.add_parser("score-all", help="score every task prepared under a label")
    p.add_argument("--label", required=True, help="the name used with setup")
    p.add_argument("--rescore", action="store_true")
    p.set_defaults(func=cmd_score_all)

    p = sub.add_parser("score", help="score a prepared task once the agent is done")
    p.add_argument("task")
    p.add_argument("--label", required=True)
    p.add_argument("--rep", type=int, help="rep number (default: latest)")
    p.add_argument("--rescore", action="store_true")
    p.set_defaults(func=cmd_score)

    p = sub.add_parser("auto", help="launch the agent automatically, unattended")
    p.add_argument("--label", required=True)
    p.add_argument("--harness", default="opencode")
    p.add_argument("--harness-cmd", help="command template for --harness command")
    p.add_argument("--harness-env", action="append", default=[], metavar="KEY=VALUE",
                   help="extra environment for the agent (repeatable); {url} and {port} expand")
    p.add_argument("--harness-tool", action="append", default=[], metavar="NAME",
                   help="binary the agent needs in the sandbox, if not the first word of --harness-cmd")
    p.add_argument("--harness-file", action="append", default=[], metavar="PATH",
                   help="file copied into /agent before each attempt, e.g. a setup script")
    p.add_argument("--url", default="http://127.0.0.1:8080", help="model server (host side)")
    p.add_argument("--model-name", help="name reported to the harness (default: server alias)")
    p.add_argument("--n-ctx", type=int, help="context size to tell the harness (default: from /props)")
    p.add_argument("--tasks", nargs="*")
    p.add_argument("--reps", type=int, default=1)
    p.add_argument("--timeout", type=int, default=1800, help="seconds per attempt")
    p.add_argument("--startup-timeout", type=int, default=120,
                   help="restart once if the harness prints nothing for this long (streaming harnesses)")
    p.add_argument("--seed", type=int, default=20261011)
    p.add_argument("--keep-workspaces", action="store_true")
    p.add_argument("--preflight-only", action="store_true")
    p.set_defaults(func=cmd_auto)

    p = sub.add_parser("summary", help="rebuild and print a label's summary")
    p.add_argument("--label", required=True)
    p.set_defaults(func=cmd_summary)

    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
