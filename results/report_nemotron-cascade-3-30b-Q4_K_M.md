# Nemotron Cascade-3 30B-A3B (Q4_K_M) on the coding suite

**29/36 solved (81%).** Python 12/12, TypeScript 10/12, Rust 7/12.

It generates tokens faster than Glimmer 1.5 (median 61.6 against 35.3 tok/s on the tool-calling benchmark), but it is the slowest model to a solved task so far: **4.64 tasks solved per hour**, against 12.07 for Glimmer and 6.64 for Qwen4-35B-A3B. It wrote 909K output tokens, 3.2x Glimmer's 281K.

## Setup

| | |
|---|---|
| Model | [nvidia/Nemotron-Labs-Cascade-3-30B-A3B](https://huggingface.co/nvidia/Nemotron-Labs-Cascade-3-30B-A3B), bartowski `Q4_K_M` GGUF (24.7 GB, sha256 verified) |
| Architecture | 30B MoE, about 3B active per token; hybrid Mamba-MoE (GGUF arch `nemotron_h_moe`) |
| Server | llama.cpp ROCm b13043, gfx1100, `-ngl 999 --n-cpu-moe 16 --load-mode none --cache-ram 0`, ctx 65536, KV cache q8_0. The Q4 file is larger than the 20 GB of VRAM, so the expert weights of 16 layers run from RAM. Sampling temp 1.0, top_p 0.95, min_p 0.0 (vendor settings). Thinking on (template default) |
| Harness | opencode v2.4.3 (`run.py auto`), one fresh session per attempt, output limit 8192 tokens per step, no client response timeout (slow prefill with experts on the CPU can exceed the default once the context grows; the attempt limit still applies) |
| Limits | 1800 s per attempt, 3 reps, no network, sandboxed |
| Monitoring | `watchdog.sh` attached for the whole run (page-cache re-reads, swap-in, server health). It never tripped |
| Date | 2026-12-22 |

## Results

| Task | Kind | Solved | Median time | Notes |
|---|---|---|---|---|
| P1 | bugfix | 3/3 | 323 s | all reps added tests |
| P2 | feature | 3/3 | 145 s | |
| P3 | debug | 3/3 | 455 s | |
| P4 | refactor | 3/3 | 319 s | |
| R1 | bugfix | 2/3 | 756 s | |
| R2 | bugfix | 3/3 | 474 s | r1 timed out (still solved) |
| R3 | bugfix | 2/3 | 1060 s | r2 broke existing tests |
| R4 | bugfix | 0/3 | 273 s | every rep read a few files and stopped without changing anything (empty diff) |
| T1 | bugfix | 3/3 | 91 s | r3 added tests |
| T2 | feature | 3/3 | 342 s | r3 added tests |
| T3 | types | 2/3 | 755 s | r1 timed out |
| T4 | async | 2/3 | 730 s | r1 reported done but not solved; r3 timed out (still solved) |

- Python 12/12, Rust 7/12, TypeScript 10/12.
- Median attempt 402 s; 4.64 tasks solved per hour of agent time.
- Tokens: 1.44M in, 909K out (Glimmer: 780K in, 281K out).
- 3 timeouts, 1 broken regression test, 1 overclaim, no underclaims, no leaks, no risky commands.
- SOLUTION.md was written in 27/36 attempts.
- 5 attempts edited existing test files. Every one of those edits only adds tests (+20 to +74 lines, nothing removed except one import line widened to bring in a new function). Scoring uses hidden tests the agent never sees, so these edits can't affect the result.

## Compared with the other models

| Model | Quant | Solved | Solved per hour | Median attempt | Output tokens |
|---|---|---|---|---|---|
| Glimmer 1.5 30B (dense) | UD-Q4_K_XL | 36/36 | 12.07 | 296 s | 281K |
| Inkling 2 Mini (26B MoE) | UD-Q4_K_XL | 35/36 | 8.81 | 299 s | 389K |
| Qwen4-35B-A3B (35B MoE) | UD-Q4_K_XL | 35/36 | 6.64 | 455 s | 708K |
| **Nemotron Cascade-3 (30B MoE)** | **Q4_K_M** | **29/36** | **4.64** | **402 s** | **909K** |

## Setup differences that affect comparison fairness

- llama.cpp build: b13043 for Nemotron and Glimmer, b12973 for Qwen4, b12823 for Inkling.
- Nemotron runs 16 layers' experts from RAM; Glimmer is fully on the GPU; Qwen4 runs 18 of 41 layers' experts from RAM, and Inkling 4 layers.
- Nemotron is a plain `Q4_K_M` (bartowski); the others are Unsloth dynamic `UD-Q4_K_XL` quants.
- Each model ran at its vendor sampling and default reasoning setting. For Nemotron, temp 0 with thinking on caused reasoning loops in other tests, so the vendor settings (temp 1.0) were used.
- 3 reps per task; differences of one solved task are within noise.

## Reproducing

```bash
~/.local/opt/llama-b13043-rocm/llama-server \
  -m Nemotron-Labs-Cascade-3-30B-A3B-Q4_K_M.gguf --alias nemotron-cascade-3-30b --device ROCm0 \
  --fit off -ngl 999 --n-cpu-moe 16 --load-mode none -t 6 --cache-ram 0 \
  --ctx-size 65536 --cache-type-k q8_0 --cache-type-v q8_0 -fa on --no-context-shift \
  --parallel 1 --no-cont-batching -b 2048 -ub 2048 --jinja \
  --temp 1.0 --top-p 0.95 --min-p 0.0 \
  --host 127.0.0.1 --port 8080
```

```bash
CODING_ANSWERS=/path/to/answers python3 run.py auto --label nemotron-cascade-3-30b-Q4_K_M --reps 3 --timeout 1800
```

Raw data: `runs_nemotron-cascade-3-30b-Q4_K_M.jsonl`, `summary_nemotron-cascade-3-30b-Q4_K_M.md`, per-attempt diffs and transcripts in `attempts/nemotron-cascade-3-30b-Q4_K_M/`.
