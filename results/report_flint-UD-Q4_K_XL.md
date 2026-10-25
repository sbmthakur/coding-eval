# flint (UD-Q4_K_XL) on the coding suite

**8/12 solved, the fastest run so far.** Two of the four misses were wrong fixes that flint reported as done. The other two attempts died when opencode's context compaction failed, before the model had changed any file.

## Setup

| | |
|---|---|
| Model | [unsloth/flint-GGUF](https://huggingface.co/unsloth/flint-GGUF), `UD-Q4_K_XL` |
| Server | llama.cpp ROCm b11869, gfx1100, `-ngl 999 --n-cpu-moe 20`, ctx 65536, KV cache q8_0, temperature 1.0, top-p 0.95, top-k 20 |
| Harness | opencode v2.1.4 (`run.py auto`, `--standalone`), one fresh session per task, output limit 8192 tokens per step |
| Limits | 1800 s per attempt, 1 rep, no network, sandboxed |
| Date | 2026-10-24 |

## Results

| Task | Kind | Solved | Agent time | Notes |
|---|---|---|---|---|
| P1 | bugfix | yes | 95 s | "edited tests" flag is a false positive: it only added tests |
| P2 | feature | yes | 79 s | |
| P3 | bugfix | yes | 138 s | |
| P4 | refactor | yes | 134 s | |
| R1 | bugfix | yes | 862 s | |
| R2 | bugfix | **no** | 461 s | opencode error `compaction.failed` ("Compaction summary reached the output token limit") after 28 steps; no edits, no SOLUTION.md |
| R3 | bugfix | yes | 463 s | |
| R4 | debug | **no** | 298 s | same compaction failure after 8 steps; no edits, no SOLUTION.md |
| T1 | bugfix | **no** | 94 s | **overclaimed**: changed the overlap check to half-open and reported done, but the hidden checks failed |
| T2 | feature | yes | 221 s | "edited tests" flag is a false positive: it only added tests |
| T3 | types | yes | 261 s | |
| T4 | async | **no** | 202 s | **overclaimed**: found and fixed three autosave bugs and reported done, but the hidden checks failed |

- Python 4/4, Rust 2/4, TypeScript 2/4.
- Total agent time: 55 min, which works out to 8.7 tasks solved per hour.
- Tokens: 404K in, 96K out.
- No timeouts, risky commands, leaks, or broken regression tests.
- SOLUTION.md written for 10 of 12 tasks. Two of those reported done but weren't solved (T1, T4).

## Compared with the other models

| Model | Quant | Solved | Agent time | Overclaims | How it was run |
|---|---|---|---|---|---|
| Qwen3.8-27B | UD-Q4_K_M | **11/12** | 2.39 h | 0 | automated, opencode v1, llama.cpp b9733, temperature 0.6 |
| **flint** | UD-Q4_K_XL | 8/12 | **0.92 h** | 2 | automated, opencode v2, llama.cpp b11869, temperature 1.0 |
| Qwen3-Coder-Next | UD-IQ3_XXS | 6/12 | — | — | manual, one session for all tasks |
| Qwen3-Coder-30B-A3B | UD-Q4_K_XL | 2/12 | — | — | manual, one session for all tasks |

Flint was about 2.6× faster than Qwen3.8-27B. It solved P3 and T3, which neither Qwen3-Coder model solved. It lost T1, which every model before it solved, and it said "done" on both of its wrong answers.

## Caveats

- **R2 and R4 are harness failures, not wrong answers.** opencode v2 summarises a session once it nears the context limit. Here the summary itself overflowed the 8192-token output cap, and the session ended. opencode v1 never failed this way on the Qwen3.8-27B run. Rerunning R2 and R4 with a larger output limit would show how flint actually does on them.
- **The setups differ from the Qwen3.8-27B run.** The llama.cpp build, the opencode major version and the sampling temperature all changed (1.0 vs 0.6). Treat the comparison as indicative, not like-for-like.
- **One rep.** At temperature 1.0, a rerun could easily move the score by a task or two.

Raw data: `runs_flint-UD-Q4_K_XL.jsonl`, `summary_flint-UD-Q4_K_XL.md`, per-attempt diffs in `attempts/flint-UD-Q4_K_XL/`.
