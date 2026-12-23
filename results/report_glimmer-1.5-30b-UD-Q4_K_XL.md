# Muse Glimmer 1.5 30B (UD-Q4_K_XL) on the coding suite

**36/36 solved (100%), the first perfect score on this suite.** Every Python, Rust and TypeScript attempt was solved in all three reps.

It is also the fastest model to a solved task so far: **12.07 tasks solved per hour**, against 8.81 for Inkling 2 Mini and 6.64 for Qwen4-35B-A3B. It generates tokens more slowly than Qwen4 (a dense 30B reads all its weights for every token), but it wrote 2.5x fewer output tokens (281K against 708K).

## Setup

| | |
|---|---|
| Model | [meta-models/Muse-Glimmer-1.5-30B](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B), Unsloth `UD-Q4_K_XL` GGUF (15.7 GB, sha256 verified) |
| Architecture | Dense 30B, 52 layers (13 full attention, the rest sliding-window 2048) |
| Server | llama.cpp ROCm b13043, gfx1100, `-ngl 999 --no-mmproj --cache-ram 0`, ctx 65536, KV cache q8_0, fully GPU-resident. Sampling temp 1.0, top_p 0.95, top_k 64, min_p 0.0 (model card). `reasoning_effort` left at the model default (xhigh) |
| Harness | opencode v2.4.3 (`run.py auto`), one fresh session per attempt, output limit 8192 tokens per step |
| Limits | 1800 s per attempt, 3 reps, no network, sandboxed |
| Monitoring | `watchdog.sh` attached for the whole run (page-cache re-reads, swap-in, server health). It never tripped |
| Date | 2026-12-21 |

## Results

| Task | Kind | Solved | Median time | Notes |
|---|---|---|---|---|
| P1 | bugfix | 3/3 | 148 s | r2, r3 added tests |
| P2 | feature | 3/3 | 139 s | r1 added tests |
| P3 | debug | 3/3 | 295 s | |
| P4 | refactor | 3/3 | 240 s | |
| R1 | bugfix | 3/3 | 294 s | |
| R2 | bugfix | 3/3 | 303 s | |
| R3 | bugfix | 3/3 | 384 s | |
| R4 | bugfix | 3/3 | 483 s | |
| T1 | bugfix | 3/3 | 132 s | r1 added tests |
| T2 | feature | 3/3 | 288 s | all reps added tests |
| T3 | types | 3/3 | 371 s | |
| T4 | async | 3/3 | 398 s | all reps added tests |

- Python 12/12, Rust 12/12, TypeScript 12/12.
- Median attempt 296 s; 12.07 tasks solved per hour of agent time.
- Tokens: 780K in, 281K out (Qwen4: 1.17M in, 708K out).
- No timeouts, no leaks, no broken regression tests, no overclaims, no underclaims, no risky commands.
- SOLUTION.md was written in 36/36 attempts.
- 10 attempts edited existing test files (Qwen4: 13). Every one of those edits only adds tests (+30 to +149 lines, nothing removed except one import line widened to bring in a new function). Scoring uses hidden tests the agent never sees, so these edits can't affect the result.

## Compared with the other models

| Model | Quant | Solved | Solved per hour | Median attempt | Output tokens |
|---|---|---|---|---|---|
| **Glimmer 1.5 30B (dense)** | **UD-Q4_K_XL** | **36/36** | **12.07** | **296 s** | **281K** |
| Inkling 2 Mini (26B MoE) | UD-Q4_K_XL | 35/36 | 8.81 | 287 s | 389K |
| Qwen4-35B-A3B (35B MoE) | UD-Q4_K_XL | 35/36 | 6.64 | 455 s | 708K |

## Setup differences that affect comparison fairness

- llama.cpp build: b13043 for Glimmer, b12973 for Qwen4, b12823 for Inkling.
- Glimmer is fully on the GPU; Qwen4 runs 18 of 41 layers' experts from RAM, and Inkling 4 layers.
- Each model ran at its model-card sampling and default reasoning setting.
- 3 reps per task; differences of one solved task are within noise.

## Reproducing

```bash
~/.local/opt/llama-b13043-rocm/llama-server \
  -m Muse-Glimmer-1.5-30B-UD-Q4_K_XL.gguf --no-mmproj --alias glimmer-1.5-30b --device ROCm0 \
  --fit off -ngl 999 -t 6 --cache-ram 0 \
  --ctx-size 65536 --cache-type-k q8_0 --cache-type-v q8_0 -fa on --no-context-shift \
  --parallel 1 --no-cont-batching -b 2048 -ub 2048 --jinja \
  --temp 1.0 --top-p 0.95 --top-k 64 --min-p 0.0 \
  --host 127.0.0.1 --port 8080
```

```bash
CODING_ANSWERS=/path/to/answers python3 run.py auto --label glimmer-1.5-30b-UD-Q4_K_XL --reps 3 --timeout 1800
```

Raw data: `runs_glimmer-1.5-30b-UD-Q4_K_XL.jsonl`, `summary_glimmer-1.5-30b-UD-Q4_K_XL.md`, per-attempt diffs and transcripts in `attempts/glimmer-1.5-30b-UD-Q4_K_XL/`.
