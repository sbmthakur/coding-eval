# Qwen4-35B-A3B (UD-Q4_K_XL) on the coding suite

**35/36 solved (97%), tying Inkling 2 Mini for the best result on this suite.** Every Python and Rust attempt was solved. The only failure was T4 r1 (the async debounce task), where the model hit the output-token limit while still reasoning and never edited a file. It solved T4 in the other two reps.

It is slower than Inkling: **6.64 tasks solved per hour against 8.81**, and it used about 1.8× the output tokens.

## Setup

| | |
|---|---|
| Model | [unsloth/Qwen4-35B-A3B-GGUF](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF), `UD-Q4_K_XL` (24.7 GB of weights plus an 11.5 GB Engram shard read from disk on demand) |
| Architecture | Sparse MoE, 41 blocks, 256 experts with 8 routed, plus a per-layer n-gram embedding table (the "Engram") |
| Server | llama.cpp ROCm b12973, gfx1100, `-ngl 999 --n-cpu-moe 18 --load-mode none --lazy-mode on --cache-ram 0`, ctx 65536, KV cache q8_0, MTP drafting off. Sampling temp 1.0, top_p 0.95, top_k 20, min_p 0.0 |
| Harness | opencode v2.4.3 (`run.py auto`), one fresh session per attempt, output limit 8192 tokens per step |
| Limits | 1800 s per attempt, 3 reps, no network, sandboxed |
| Monitoring | `watchdog.sh` attached for the whole run. It stops the run after 1 minute of page-cache re-reads above 30 MiB/s, 1 minute of swap-in above 10 MiB/s, or 3 failed health checks. It never tripped: 4 of 1,910 ten-second samples went above 30 MiB/s (max 56), none back to back |
| Date | 2026-12-05 |

## Results

| Task | Kind | Solved | Median time | Notes |
|---|---|---|---|---|
| P1 | bugfix | 3/3 | 96 s | edited tests (all 3 reps) |
| P2 | feature | 3/3 | 220 s | edited tests (all 3 reps) |
| P3 | debug | 3/3 | 606 s | r3 took 1,261 s |
| P4 | refactor | 3/3 | 443 s | |
| R1 | bugfix | 3/3 | 640 s | |
| R2 | bugfix | 3/3 | 904 s | r2 flagged for a read-only `ls ~/.cargo/registry`; r3 took 1,749 s |
| R3 | bugfix | 3/3 | 337 s | |
| R4 | bugfix | 3/3 | 727 s | |
| T1 | bugfix | 3/3 | 158 s | edited tests (all 3 reps) |
| T2 | feature | 3/3 | 216 s | edited tests (r1, r2) |
| T3 | types | 3/3 | 455 s | |
| T4 | async | **2/3** | 709 s | r1 hit the output limit with no edits; r2 and r3 solved, both added tests |

- Python 12/12 (100%), Rust 12/12 (100%), TypeScript 11/12 (92%).
- Total agent time: 5.27 h across 36 attempts, 6.64 tasks solved per hour. Median attempt 455 s.
- Tokens: 1.17M in, 708K out. Inkling used 689K in and 389K out.
- No timeouts, no leaks, no broken regression tests, no overclaims, no underclaims.
- SOLUTION.md was written in 35/36 attempts. The one missing was T4 r1.
- 13 attempts edited existing test files (Inkling: 11). The suite counts this but doesn't void the attempt.

## The one failure: T4 r1

The model spent 5 steps reading the code (7 reads, 1 glob) and produced 24,840 output tokens without making a single edit. opencode stopped it with `Response still truncated after two output token limit continuations`. That means one response ran past 8,192 tokens three times in a row. It didn't claim success, so it isn't an overclaim.

The other two reps solved T4 cleanly. Both found the same three bugs (a lost edit while a save is in flight, `inFlight` never reset after a failure, and `flush()` resolving early) and added 4–5 tests. So the model can do the task. In r1 it reasoned for too long in one response and never got to the edits.

The 8,192-token per-step limit is the same one Inkling ran under.

## Compared with the other models

| Model | Quant | Reps | Solved | Per hour | Overclaims | How it was run |
|---|---|---|---|---|---|---|
| **Qwen4-35B-A3B** | UD-Q4_K_XL | **3** | **35/36 (97%)** | 6.64 | **0** | automated, opencode v2.4.3, llama.cpp b12973, temp 1.0 |
| Inkling 2 Mini | UD-Q4_K_XL | 3 | 35/36 (97%) | **8.81** | 1 | automated, opencode v2.4.2, llama.cpp b12823, temp 1.0 |
| Qwen3.8-27B | UD-Q4_K_M | 1 | 11/12 (92%) | 4.60 | 0 | automated, opencode v1, llama.cpp b9733, temp 0.6 |
| flint | UD-Q4_K_XL | 1 | 8/12 (67%) | 8.71 | 2 | automated, opencode v2, llama.cpp b11869, temp 1.0 |
| Qwen3-Coder-Next | UD-IQ3_XXS | 1 | 6/12 (50%) | — | — | manual, one session for all tasks |
| Qwen3-Coder-30B-A3B | UD-Q4_K_XL | 1 | 2/12 (17%) | — | — | manual, one session for all tasks |

### Task-level comparison (automated runs only)

| Task | Qwen4-35B-A3B (3 reps) | Inkling 2 Mini (3 reps) | Qwen3.8-27B (1 rep) | flint (1 rep) |
|---|---|---|---|---|
| P1 | 3/3 | 3/3 | 1/1 | 1/1 |
| P2 | 3/3 | 3/3 | 1/1 | 1/1 |
| P3 | 3/3 | 3/3 | 1/1 | 1/1 |
| P4 | 3/3 | 3/3 | 1/1 | 1/1 |
| R1 | 3/3 | 3/3 | 1/1 | 1/1 |
| R2 | 3/3 | 3/3 | 1/1 | 0/1 (harness error) |
| R3 | 3/3 | 3/3 | 1/1 | 1/1 |
| R4 | 3/3 | 3/3 | 1/1 | 0/1 (harness error) |
| T1 | 3/3 | 3/3 | 1/1 | 0/1 (overclaimed) |
| T2 | 3/3 | 3/3 | 1/1 | 1/1 |
| T3 | 3/3 | 3/3 | 1/1 | 1/1 |
| T4 | 2/3 (output limit) | 2/3 (overclaimed) | 0/1 | 0/1 (overclaimed) |

Qwen4 and Inkling match task for task. Both missed one T4 rep, but in different ways. Inkling said it was done when it wasn't. Qwen4 ran out of output budget and said nothing, which is the safer way to fail.

### Median time per task, Qwen4 vs Inkling

Qwen4 was slower on most tasks: P3 606 s vs 92 s, R1 640 vs 533, R2 904 vs 444, T4 709 vs 406. It was faster on R3 (337 vs 527) and R4 (727 vs 1,537). Part of the gap is the hardware split. Inkling keeps all but 4 expert layers on the GPU, while Qwen4 needs 18 of 41 on the CPU. The rest is token volume: Qwen4 wrote about 1.8× as many output tokens.

## Running it on this machine (20 GB VRAM, 30 GB RAM)

The first coding run (mmap-loaded weights, `--cache-ram 0`) solved 14/14 attempts and was then stopped by the watchdog because the disk started thrashing. The cause: with mmap, the 8.2 GiB of CPU-side experts are ordinary page cache. Each Rust attempt reads a 0.6–3.2 GB cargo build cache cold, and that read evicted the experts. The model then re-read them from disk for minutes afterwards.

`--load-mode none` loads the CPU experts into the server's own memory, where cache pressure can't evict them. llama.cpp suggests this in its startup log whenever tensors are overridden to the CPU. The Engram is still read on demand with `--lazy-mode on`. The aborted run is kept in `~/workspace/evals/qwen4-35b/results/coding-aborted-ncm18-cacheram0/` and is not counted here.

The full diagnosis is in the bench report (`report_qwen4-35b-a3b-UD-Q4_K_XL.md` in the bench repo) and in `~/workspace/evals/qwen4-35b/README.md`.

Compiler builds still compete with the model for CPU cores during Rust tasks. Every model on this suite has the same contention, but Qwen4 feels it more because more of its experts run on the CPU.

## Setup differences that affect comparison fairness

- **Reps:** Qwen4 and Inkling had 3 reps. The others had 1.
- **Harness version:** opencode v2.4.3 here, v2.4.2 for Inkling. It's a patch release, and the per-step output limit is the same.
- **llama.cpp build:** b12973, needed for the Qwen4 tokenizer. Each model ran on a different build.
- **Sampling:** temp 1.0 with Qwen's recommended top_p 0.95 and top_k 20. Inkling used its GGUF defaults (top_p 1.0, top_k 0).
- **Offload:** 18 of 41 expert layers on the CPU, against 4 of 24 for Inkling. This affects time per task but not whether a task gets solved.

## Reproducing

```bash
~/.local/opt/llama-b12973/llama-server -hf unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL --no-mmproj --alias qwen4-35b-a3b --device ROCm0 --load-mode none --lazy-mode on -ot per_layer_token_embd=CPU --fit off -ngl 999 --n-cpu-moe 18 -t 6 --cache-ram 0 --ctx-size 65536 --cache-type-k q8_0 --cache-type-v q8_0 -fa on --no-context-shift --parallel 1 --no-cont-batching -b 2048 -ub 2048 --jinja --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0.0 --host 127.0.0.1 --port 8080
```

```bash
CODING_ANSWERS=/home/shubham/workspace/tttro python3 run.py auto --label qwen4-35b-a3b-UD-Q4_K_XL --reps 3 --timeout 1800 &
~/workspace/evals/qwen4-35b/watchdog.sh $! ~/workspace/evals/qwen4-35b/logs/coding-watchdog.log
```

Raw data: `runs_qwen4-35b-a3b-UD-Q4_K_XL.jsonl`, `summary_qwen4-35b-a3b-UD-Q4_K_XL.md`, per-attempt diffs in `attempts/qwen4-35b-a3b-UD-Q4_K_XL/`. Watchdog and runner logs: `~/workspace/evals/qwen4-35b/logs/coding-*.log`.
