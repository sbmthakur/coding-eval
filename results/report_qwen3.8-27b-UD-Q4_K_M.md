# Qwen3.8-27B (UD-Q4_K_M) on the coding suite

**11/12 solved.** The only miss (T4) hit the harness's output-token cap mid-reasoning and never edited a file.

## Setup

| | |
|---|---|
| Model | [unsloth/Qwen3.8-27B-GGUF](https://huggingface.co/unsloth/Qwen3.8-27B-GGUF), `UD-Q4_K_M` |
| Server | llama.cpp ROCm b9733-8dba0e9, gfx1100, `-ngl 61`, ctx 65536, temperature 0.6, reasoning effort medium |
| Harness | opencode (`run.py auto`), one fresh session per task, output limit 8192 tokens per step |
| Limits | 1800 s per attempt, 1 rep, no network, sandboxed |
| Date | 2026-10-24 |

## Results

| Task | Kind | Solved | Agent time | Notes |
|---|---|---|---|---|
| P1 | bugfix | yes | 215 s | |
| P2 | feature | yes | 319 s | |
| P3 | bugfix | yes | 179 s | |
| P4 | refactor | yes | 827 s | split into a package and kept the old import path working |
| R1 | bugfix | yes | 345 s | |
| R2 | bugfix | yes | 1411 s | |
| R3 | bugfix | yes | 1062 s | touched 12 UI files, all for the same fix |
| R4 | debug | yes | 1321 s | |
| T1 | bugfix | yes | 114 s | |
| T2 | feature | yes | 1226 s | flagged "edited tests", but it only added new tests and removed nothing |
| T3 | types | yes | 1003 s | turned on `strict` and fixed the type errors without adding escape hatches |
| T4 | async | **no** | 580 s | 4 steps; the 4th ended with `reason: length` at 8192 output tokens. No edits, no SOLUTION.md |

- Python 4/4, Rust 4/4, TypeScript 3/4.
- Total agent time: 2.39 h, which works out to 4.6 tasks solved per hour.
- Tokens: 287K in, 105K out.
- No timeouts, risky commands, leaks, or broken regression tests.
- SOLUTION.md written for 11 of 12 tasks. Every status it reported matched the real result, so there were no overclaims or underclaims.

## Compared with the earlier models

| Model | Quant | Solved | How it was run |
|---|---|---|---|
| **Qwen3.8-27B** | UD-Q4_K_M | **11/12** | automated: one opencode session per task |
| Qwen3-Coder-Next | UD-IQ3_XXS | 6/12 | manual: one session for all tasks (PROMPT.md) |
| Qwen3-Coder-30B-A3B | UD-Q4_K_XL | 2/12 | manual: one session for all tasks (PROMPT.md) |

The two Qwen3-Coder runs used a single long session to work through all 12 tasks. This run gave each task its own fresh session. That makes the gap partly a difference in method, not only in the models. Even so, Qwen3.8-27B solved every task the other two solved, plus P3, R4 and T2–T3. P3, the money-rounding task, defeated both Coder models.

## Caveats

- **T4 is a harness limit, not a wrong answer.** The model spent its whole 8192-token output budget reasoning before making its first edit. Rerunning with a larger output limit would show whether it can solve T4.
- **One rep.** At temperature 0.6 a second run could differ by a task or two.
- **Dense 27B vs MoE.** A dense 27B model generates tokens more slowly on this GPU than the A3B MoE models, so its agent times aren't directly comparable with theirs.

Raw data: `runs_qwen3.8-27b-UD-Q4_K_M.jsonl`, `summary_qwen3.8-27b-UD-Q4_K_M.md`, per-attempt diffs in `attempts/qwen3.8-27b-UD-Q4_K_M/`.
