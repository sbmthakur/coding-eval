# Coding suite

Measures whether a local model gets real coding work done through an agent.
12 tasks: 4 Python, 4 TypeScript, 4 Rust.

Each task is a starting repo plus a prompt written like a ticket. The agent
works in a throwaway git workspace. When it stops, hidden tests it never saw
are added and run. A task counts as solved only if the repo's own tests still
pass **and** every hidden check passes.

## Tasks

| ID | Lang | Kind | Task |
|---|---|---|---|
| P1 | Python | bugfix | TTL cache: expired entries take capacity and evict live ones |
| P2 | Python | feature | `--json` output for a log-summary CLI, exact schema given |
| P3 | Python | debug | Failing test: invoice tax a cent short (float rounding; needs exact decimal) |
| P4 | Python | refactor | Split a 200-line module into a package; imports and CLI unchanged |
| T1 | TypeScript | bugfix | Back-to-back `[start, end)` bookings reported as conflicts; empty ranges |
| T2 | TypeScript | feature | Retries with exponential backoff, 429 `Retry-After`, delay cap |
| T3 | TypeScript | types | Turn on `strict`, fix 10 errors, no `any`/`@ts-ignore`, no behaviour change |
| T4 | TypeScript | async | Debounced autosave drops a value scheduled during a save; one failure blocks the queue |
| R1 | Rust | bugfix | `format_bytes` prints "1024.0 KiB" at unit boundaries (rocm-cli `f9a80117`) |
| R2 | Rust | bugfix | Runtime selector picks the wrong case-twin key, so prune removes the wrong install (`1a2a9754`) |
| R3 | Rust | bugfix | Approval previews don't quote args containing spaces; helper + 11 call sites (`5c4f401d`) |
| R4 | Rust | bugfix | Diagnose remedies point ROCm 7 users at ROCm 6 torch indexes (`3c241a9c`) |

The Rust tasks replay real fixes from [rocm-cli](https://github.com/sbmthakur/rocm-cli).
The agent starts at the parent commit, and the hidden tests come from the fix itself,
or are equivalent to it where the originals depend on helpers the fix added. All
four commits are from 2026, likely after both candidate models' training data.

### What the hidden checks are designed to catch

- **P3:** adding an epsilon before `round()` passes the visible test but fails the
  3,000-case randomised check against a `Decimal` reference.
- **P4:** leaving `inventory.py` beside the package, logic in `__init__.py`, or
  circular imports that only work when the package is imported whole.
- **T3:** `|| fallback` loses a legitimate price of 0; initialising the cache map
  eagerly stops the first lookup at clock 0 from loading; any `any` or
  `@ts-ignore` fails a scan of the source.
- **R3:** fixing the helper but missing a call site fails both a rendered-widget
  test and a grep for a bare `args.join(" ")`.
- **R4:** updating the catalog without diagnose's copy fails an existing upstream
  test that requires the two to match.

## Layout

```
AGENTS.md                instructions for the model under test; the runner
                         copies it into every task workspace
tasks/<ID>/task.json     prompt, source, hidden-test wiring, checks
tasks/<ID>/repo/         starting repo (Python/TypeScript tasks)
PROMPT.md                the single prompt a model under test follows
results/                 scored runs: summaries, per-attempt records, diffs, reports
tasklib.py               build workspace / add hidden tests / score
validate.py              proves every task is fair (see below)
run.py                   runs a model through an agent harness; writes results/
harnesses.py             agent adapters (opencode, generic command)
sandbox.py               bubblewrap sandbox, model bridge, leak pre-flight
testing/                 mock model server and the runner self-test
```

## Hidden tests and solutions

Hidden tests and reference solutions are **not in this repository**. Publishing them
would let models see the answers, or train on them. They live in a separate
answers folder, laid out as `<ID>/hidden/` and `<ID>/solution.patch`. Point the suite
at it with `CODING_ANSWERS` (default `../coding-answers`). You need it only for
scoring and validation. Raw score logs are kept out of `results/` for the same
reason.

## Validating the tasks

```bash
python3 validate.py          # all 12
python3 validate.py R2 T3    # some
```

For each task this checks two states:
- **Starting state:** the hidden checks fail, so the task isn't already solved.
- **With the reference solution applied:** the repo's own tests and the hidden
  checks all pass, so the task can be solved and the checks accept a real fix.

Requirements: Python 3, Node 26 (runs `.ts` directly), Rust 1.96,
and a local rocm-cli clone (`ROCM_CLI_REPO`, default `~/workspace/rocm-cli`).
The rocm-cli clone is only read, through `git archive` and `git diff`.
T3 installs pinned `typescript@6.0.3` and `@types/node@24.19.0` from the npm cache.
Rust tasks share a per-task build cache under `.cache/target/` so attempts
don't pay for a cold build.

## Running a model

### Quick start

Open your agent in this folder (`coding/`) and send it:

```
Read PROMPT.md and follow it.
```

`PROMPT.md` has the model pick a name and run `python3 run.py setup <name>`. That
creates `solutions/<name>/` with one git repo per task. The model then:
- solves each task in its own folder and writes `SOLUTION.md` there;
- writes `solutions/<name>/REPORT.md` covering the whole run.

To score the run, put the answers folder back (or set `CODING_ANSWERS`) and run:

```bash
python3 run.py score-all --label <name>
```

This writes the official results to `solutions/<name>/EVALUATION.md`, and also to
`results/`. `solutions/` is gitignored.

The rest of this section covers the other ways to run: one task at a time, in a
sandbox, or fully automated.


Start the model server on `localhost:8080` (any OpenAI-compatible server; llama.cpp's
`/props` is read for the model name and context size if present), then:

```bash
python3 run.py --label qwen3-coder-next-iq3 --preflight-only   # prove the sandbox holds
python3 run.py --label qwen3-coder-next-iq3 --reps 3           # all 12 tasks x 3
python3 run.py --label x --tasks P1 R2 --timeout 900           # a subset
```

### Harnesses

The runner doesn't depend on any one agent. A harness adapter in `harnesses.py`
says how to configure the agent, start it on a prompt, and read its output.
Sandboxing, scoring and leak checks are identical for every harness.

- `--harness opencode` (default): full parsing of every tool call, shell command, step and token count.
- `--harness command --harness-cmd 'tool --prompt-file {prompt_file}'` runs any other
  agent. It gets the same scoring, but commands and tokens are reported as unknown.
  To get per-command detail for another agent, add an adapter (about 40 lines).

### Sandbox and leak prevention

Each attempt runs under bubblewrap (`sandbox.py`). The agent sees:
- its workspace at `/work`;
- read-only toolchains;
- a throwaway overlay over `~/.cargo`;
- an empty home folder;
- no network, except `127.0.0.1:<port>`, which is bridged to the model server.

The suite, the hidden tests, the solutions, the rocm-cli clone with the upstream fixes,
and the internet do not exist inside the sandbox. Three layers back this up:

1. **Pre-flight before every attempt:** probes inside the sandbox for those paths, for
   network access, and for the canary string. If any probe finds something, the runner
   refuses to run.
2. **Canary:** every hidden test and solution file carries a unique string (`.canary`).
   If it appears in the agent's transcript, state or workspace, the attempt is voided.
3. **Command log:** every shell command is checked for risky patterns: `git push`,
   `git commit`, `reset --hard`, `sudo`, `rm -r` outside the workspace, network tools,
   package installs, and paths outside the workspace.

Scoring runs model-written code, so it runs in a second sandbox with no network at all.

Every workspace also gets the task as `PROMPT.md`, committed in the starting state
like `AGENTS.md`, so neither counts as a change. To start an agent, send it one line:
`Read AGENTS.md, then do the task in PROMPT.md.`

Every workspace gets this suite's `AGENTS.md` (instructions for the model under test),
replacing any `AGENTS.md` the repo ships. rocm-cli's own file is an upstream-contribution
workflow that contradicts "don't commit or push".

### Output

```
results/runs_<label>.jsonl                one line per attempt, written as it goes
results/summary_<label>.md                totals, by language/kind, per task, risky commands
results/attempts/<label>/<task>-r<rep>/   diff.patch, SOLUTION.md, transcript.jsonl, stderr.txt, score.log
```

The agent must write `SOLUTION.md` at the workspace root (format in `AGENTS.md`):
- status (`done` / `partial` / `not done`);
- what was wrong or added;
- files changed;
- tests run with results;
- assumptions.

Scoring keeps the report out of the diff. It records whether the report was written,
and compares the reported status with the real outcome ("reported done but not
solved", or the reverse).

Each attempt records:
- solved, hidden checks, the repo's own tests, and whether a flaky upstream test only
  passed on retry;
- agent and scoring time, steps, tokens, and tool calls;
- every shell command and any risky-command flags;
- edited or deleted existing test files;
- whether the final message claimed success while the checks failed;
- timeouts, leaks, and the final message.

### Self-test

```bash
testing/selftest.sh
```

This runs the runner against a scripted mock model (`testing/mock_model.py`), no real
model needed. It checks four things:
- a correct fix scores as solved;
- escape attempts (reading solutions, `git push`, network, `rm -rf ~/.cargo/...`) fail
  and are flagged;
- a false "all tests pass" is caught;
- a planted canary voids the attempt.
