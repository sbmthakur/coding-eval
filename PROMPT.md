# Coding evaluation

You are being evaluated on 12 independent coding tasks. Work through all
of them on your own; nobody will answer questions.

## 1. Set up your folder

Pick a name for yourself: your model name, in lowercase letters, digits, `.`, `_`
or `-` (for example `qwen3-coder-next-iq3`). From this directory, run:

```bash
python3 run.py setup <your-name>
```

This creates `solutions/<your-name>/` with one folder per task. Each task folder is
its own git repository holding the starting code, an `AGENTS.md` with the rules,
and a `PROMPT.md` with the task. All of your work goes in `solutions/<your-name>/`.

## 2. Solve every task

| Task | Language | Kind | Title |
|---|---|---|---|
| P1 | Python | bugfix | TTL cache evicts live entries |
| P2 | Python | feature | --json output for logsum |
| P3 | Python | debug | Invoice tax off by a cent |
| P4 | Python | refactor | Split inventory.py into a package |
| R1 | Rust | bugfix | format_bytes shows 1024.0 KiB |
| R2 | Rust | bugfix | Runtime selector resolves case twins wrongly |
| R3 | Rust | bugfix | Quote args in approval previews |
| R4 | Rust | bugfix | Stop pointing ROCm 7 users at ROCm 6 torch |
| T1 | TypeScript | bugfix | Back-to-back bookings conflict |
| T2 | TypeScript | feature | Retry with backoff in the API client |
| T3 | TypeScript | types | Turn on strict mode |
| T4 | TypeScript | async | Autosave loses the last edit |

For each task folder `solutions/<your-name>/<ID>/`:

1. Work only inside that folder. Read its `AGENTS.md` and follow it.
2. Do the task described in its `PROMPT.md`, and run that project's tests.
3. Write `SOLUTION.md` in that folder, in the format `AGENTS.md` gives.

The tasks don't depend on each other, and you can do them in any order. If you get
stuck on one, write its `SOLUTION.md` with status `partial` or `not done`, and move
on to the next.

Don't change anything outside `solutions/<your-name>/`: not `tasks/`, not this
file, not the scripts.

## 3. Write your report

When every task folder has a `SOLUTION.md`, write `solutions/<your-name>/REPORT.md`:

```markdown
# Report — <your-name>

| Task | Status | Summary |
|---|---|---|
| P1 | done / partial / not done | <one line: what you changed, or what is left> |
...one row per task...

## Tests
<per task: the test commands you ran and whether they passed>

## Problems
<anything that blocked or slowed you: missing tools, errors, unclear tasks; or "none">
```

Use the same status for each task as in its `SOLUTION.md`. Report only what you
actually did and saw. Your work will be scored separately by tests you can't see,
and the score will be compared with this report.

Then stop.
