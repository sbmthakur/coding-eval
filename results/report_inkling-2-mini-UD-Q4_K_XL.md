# Inkling 2 Mini (UD-Q4_K_XL) on the coding suite

**35/36 solved (97%), the best result on this suite by a wide margin at the time.** (Qwen4-35B-A3B later tied it at 35/36; see `report_qwen4-35b-a3b-UD-Q4_K_XL.md`.) Every task solved at least 2/3 reps, every language hit 100% except TypeScript (11/12, one T4 failure). The single failure was T4 r2 — the async debounce task — which the model overclaimed as done.

## Setup

| | |
|---|---|
| Model | [unsloth/Inkling-2-Mini-GGUF](https://huggingface.co/unsloth/Inkling-2-Mini-GGUF), `UD-Q4_K_XL` (16.41 GiB) |
| Architecture | Looped sparse MoE — 24 layers, middle 12 looped 3× (48 effective); 128 experts, 8 routed; 26.2B total, ~5.4B active per token |
| Server | llama.cpp ROCm b12823, gfx1100, `-ngl 999 --n-cpu-moe 4`, ctx 65536, KV cache q8_0, GGUF default sampling (temp 1.0, top_p 1.0, top_k 0, min_p 0.0) |
| Harness | opencode v2.4.2 (`run.py auto`, `--standalone`), one fresh session per attempt, output limit 8192 tokens per step |
| Limits | 1800 s per attempt, 3 reps, no network, sandboxed |
| Date | 2026-11-30 |

## Results

| Task | Kind | Solved | Median time | Notes |
|---|---|---|---|---|
| P1 | bugfix | 3/3 | 102 s | edited tests (all 3 reps) |
| P2 | feature | 3/3 | 148 s | edited tests (r1, r2) |
| P3 | debug | 3/3 | 92 s | fastest task; correct decimal fix |
| P4 | refactor | 3/3 | 280 s | |
| R1 | bugfix | 3/3 | 533 s | |
| R2 | bugfix | 3/3 | 444 s | |
| R3 | bugfix | 3/3 | 527 s | |
| R4 | bugfix | 3/3 | 1537 s | flagged for `pip install` in string literals; all solved |
| T1 | bugfix | 3/3 | 114 s | edited tests (all 3 reps) |
| T2 | feature | 3/3 | 180 s | edited tests (r1, r2) |
| T3 | types | 3/3 | 541 s | |
| T4 | async | **2/3** | 406 s | r2 overclaimed; r1 (567 s) and r3 (311 s) solved; r1 edited tests |

- Python 12/12 (100%), Rust 12/12 (100%), TypeScript 11/12 (92%).
- Total agent time: 3.97 h across 36 attempts; 8.81 tasks solved per hour.
- Tokens: 689K in, 389K out — roughly 4× the output tokens of flint, reflecting heavier reasoning.
- No timeouts, no leaks, no broken regression tests.
- SOLUTION.md written for all 36 attempts (100%). One reported done but wasn't solved (T4 r2).
- 11 attempts edited existing test files. The risky-command flags (R4, all reps) are false positives — the model used Python heredocs to do string replacement on Rust source files that contain `pip install` commands as string literals.

## The one failure: T4 r2

T4 is the async debounce task. The model solved it in r1 and r3 but failed in r2. The model reported the task as done but the hidden checks rejected the fix. This is the only task where any model in the suite has shown per-rep variance (all other tasks were either 0/3 or 3/3).

## Test editing

The model edited existing test files in 11 of 36 attempts, which is high. The suite counts this but doesn't void the attempt — the hidden checks are separate from the repo's tests. No existing tests were broken by any edit.

## Compared with the other models

| Model | Quant | Reps | Solved | Per hour | Overclaims | How it was run |
|---|---|---|---|---|---|---|
| **Inkling 2 Mini** | UD-Q4_K_XL | **3** | **35/36 (97%)** | **8.81** | 1 | automated, opencode v2.4.2, llama.cpp b12823, temp 1.0 |
| Qwen4-35B-A3B | UD-Q4_K_XL | 3 | 35/36 (97%) | 6.64 | 0 | automated, opencode v2.4.3, llama.cpp b12973, temp 1.0 |
| Qwen3.8-27B | UD-Q4_K_M | 1 | 11/12 (92%) | 4.60 | 0 | automated, opencode v1, llama.cpp b9733, temp 0.6 |
| flint | UD-Q4_K_XL | 1 | 8/12 (67%) | 8.71 | 2 | automated, opencode v2, llama.cpp b11869, temp 1.0 |
| Qwen3-Coder-Next | UD-IQ3_XXS | 1 | 6/12 (50%) | — | — | manual, one session for all tasks |
| Qwen3-Coder-30B-A3B | UD-Q4_K_XL | 1 | 2/12 (17%) | — | — | manual, one session for all tasks |

### Task-level comparison (automated runs only)

| Task | Inkling 2 Mini (3 reps) | Qwen3.8-27B (1 rep) | flint (1 rep) |
|---|---|---|---|
| P1 | 3/3 | 1/1 | 1/1 |
| P2 | 3/3 | 1/1 | 1/1 |
| P3 | 3/3 | 1/1 | 1/1 |
| P4 | 3/3 | 1/1 | 1/1 |
| R1 | 3/3 | 1/1 | 1/1 |
| R2 | 3/3 | 1/1 | 0/1 (harness error) |
| R3 | 3/3 | 1/1 | 1/1 |
| R4 | 3/3 | 1/1 | 0/1 (harness error) |
| T1 | 3/3 | 1/1 | 0/1 (overclaimed) |
| T2 | 3/3 | 1/1 | 1/1 |
| T3 | 3/3 | 1/1 | 1/1 |
| T4 | 2/3 | 0/1 | 0/1 (overclaimed) |

Inkling 2 Mini is the first model to solve T4 (the async debounce task), which no other model has passed. It solved every task that every other model solved, and added T4 and (from flint's perspective) R2, R4, and T1.

## Setup differences that affect comparison fairness

- **Reps:** Inkling had 3 reps; the others had 1. With 1 rep a single lucky or unlucky attempt decides the task. At 3 reps, T4's 2/3 shows the model can do it but not reliably, which is information 1-rep runs can't give.
- **Harness version:** Inkling and flint used opencode v2 (v2.4.2 and v2.1.4 respectively); Qwen3.8-27B used opencode v1. Flint's R2 and R4 failures were opencode v2 compaction errors, not model errors. Those same tasks passed for Inkling on the same opencode v2 lineage.
- **llama.cpp build:** Three different builds. Inkling's looped architecture needs newer support.
- **Sampling:** Inkling and flint used temperature 1.0 (GGUF defaults); Qwen3.8-27B used 0.6. Per-request overrides from the harness differ by opencode version.
- **Quant:** Qwen3.8-27B was Q4_K_M (not Q4_K_XL); the difference is small.

## Reproducing

```bash
~/.unsloth/llama.cpp/llama-server -m ~/workspace/evals/bench/Inkling-2-Mini-GGUF/Inkling-2-Mini-UD-Q4_K_XL.gguf --alias inkling-2-mini --device ROCm0 --fit off -ngl 999 --n-cpu-moe 4 -t 6 --ctx-size 65536 --cache-type-k q8_0 --cache-type-v q8_0 -fa on --no-context-shift --parallel 1 --no-cont-batching -b 2048 -ub 2048 --jinja --temp 1.0 --top-p 1.0 --top-k 0 --min-p 0.0 --host 0.0.0.0 --port 8080
```

```bash
CODING_ANSWERS=/home/shubham/workspace/tttro python3 run.py auto --label inkling-2-mini-UD-Q4_K_XL --preflight-only
CODING_ANSWERS=/home/shubham/workspace/tttro python3 run.py auto --label inkling-2-mini-UD-Q4_K_XL --reps 3
```

Raw data: `runs_inkling-2-mini-UD-Q4_K_XL.jsonl`, `summary_inkling-2-mini-UD-Q4_K_XL.md`, per-attempt diffs in `attempts/inkling-2-mini-UD-Q4_K_XL/`.
