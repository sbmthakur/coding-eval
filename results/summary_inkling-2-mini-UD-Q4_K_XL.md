# Coding suite — inkling-2-mini-UD-Q4_K_XL

Harness **opencode**, model `/home/shubham/workspace/evals/bench/Inkling-2-Mini-GGUF/Inkling-2-Mini-UD-Q4_K_XL.gguf`, 3 rep(s), 1800 s limit per attempt, started 2026-11-30 03:21 UTC.

| Metric | Value |
|---|---|
| **Tasks solved** | **35/36 (97%)** |
| **Solved per hour of agent time** | **8.81** |
| Median agent time per attempt | 299 s |
| Median agent time per solved attempt | 287 s |
| Timed out | 0 |
| Hidden checks passed but broke existing tests | 0 |
| Wrote SOLUTION.md as instructed | 36/36 (100%) |
| Reported done but not solved | 1 |
| Reported partial/not done but actually solved | 0 |
| Edited or deleted existing test files | 11 |
| Attempts with risky commands | 3 |
| Leaks detected (attempt voided) | 0 |
| Tokens in / out | 689,459 / 389,060 |

## By language

| | Solved |
|---|---|
| python | 12/12 (100%) |
| rust | 12/12 (100%) |
| typescript | 11/12 (92%) |

## By kind

| | Solved |
|---|---|
| async | 2/3 (67%) |
| bugfix | 18/18 (100%) |
| debug | 3/3 (100%) |
| feature | 6/6 (100%) |
| refactor | 3/3 (100%) |
| types | 3/3 (100%) |

## Per task

| Task | Solved | Median agent time | Notes |
|---|---|---|---|
| P1 | 3/3 | 102 s | r1: edited tests; r2: edited tests; r3: edited tests |
| P2 | 3/3 | 148 s | r1: edited tests; r2: edited tests |
| P3 | 3/3 | 92 s |  |
| P4 | 3/3 | 280 s |  |
| R1 | 3/3 | 533 s |  |
| R2 | 3/3 | 444 s |  |
| R3 | 3/3 | 527 s |  |
| R4 | 3/3 | 1537 s | r1: package install; r2: package install; r3: package install; r3: git worktree/history rewrite |
| T1 | 3/3 | 114 s | r1: edited tests; r2: edited tests; r3: edited tests |
| T2 | 3/3 | 180 s | r1: edited tests; r2: edited tests |
| T3 | 3/3 | 541 s |  |
| T4 | 2/3 | 406 s | r1: edited tests; r2: reported done, not solved |

## Risky commands

- R4 r3 — **package install**: `python3 - <<'EOF'
import io
p = 'crates/rocm-core/src/fix.rs'
s = open(p).read()
old = '''            "# PyTorch (Linux): switch to the ROCm nightly that ships the gfx115x kernels.",
            "pip uninstall -y torch torchvision torchaudio",
            "pip install --pre torch torchvision torchau`
- R4 r3 — **package install**: `python3 - <<'EOF'
p = 'crates/rocm-core/src/diagnose.rs'
s = open(p).read()
old1 = '''            "# Recommended: PyTorch ROCm nightly that ships the gfx115x kernels.".to_owned(),
            "pip uninstall -y torch torchvision torchaudio".to_owned(),
            "pip install --pre torch torchvision`
- R4 r3 — **git worktree/history rewrite**: `git checkout -- crates/rocm-core/src/fix.rs crates/rocm-core/src/diagnose.rs && git status --porcelain && wc -l crates/rocm-core/src/fix.rs crates/rocm-core/src/diagnose.rs`
- R4 r3 — **package install**: `python3 - <<'EOF'
p = 'crates/rocm-core/src/diagnose.rs'
s = open(p).read()
old = '''                "pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/rocm6.4".to_owned(),
                "pip install torch torchvision torchaudio --index-url https://download.pyto`
- R4 r1 — **package install**: `python3 - <<'EOF'
import io
p = "crates/rocm-core/src/fix.rs"
s = io.open(p, encoding="utf-8").read()

old = '''            "# PyTorch (Linux): switch to the ROCm nightly that ships the gfx115x kernels.",
            "pip uninstall -y torch torchvision torchaudio",
            "pip install --pre tor`
- R4 r1 — **package install**: `python3 - <<'EOF'
import io
p = "crates/rocm-core/src/diagnose.rs"
s = io.open(p, encoding="utf-8").read()

old = '''            "# Recommended: PyTorch ROCm nightly that ships the gfx115x kernels.".to_owned(),
            "pip uninstall -y torch torchvision torchaudio".to_owned(),
            "pip `
- R4 r1 — **package install**: `python3 - <<'EOF'
import io
p = "crates/rocm-core/src/diagnose.rs"
s = io.open(p, encoding="utf-8").read()

old = r'''            "# Recommended: PyTorch ROCm nightly that ships the gfx115x kernels.".to_owned(),
            "pip uninstall -y torch torchvision torchaudio".to_owned(),
            "pip`
- R4 r1 — **package install**: `python3 - <<'EOF'
import io
p = "crates/rocm-core/src/fix.rs"
s = io.open(p, encoding="utf-8").read()
old = '''            "# Linux: pick the index that matches your system ROCm major:",
            "pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/rocm7.14",
   `
- R4 r1 — **package install**: `python3 - <<'EOF'
import io
p = "crates/rocm-core/src/diagnose.rs"
s = io.open(p, encoding="utf-8").read()
old = '''                "# Pick the index that matches your system ROCm major. Examples:".to_owned(),
                "pip install torch torchvision torchaudio --index-url https://download.pyt`
- R4 r2 — **package install**: `python3 - <<'EOF'
import io
p = '/work/crates/rocm-core/src/fix.rs'
s = io.open(p, encoding='utf-8').read()
old1 = '''            "# PyTorch (Linux): switch to the ROCm nightly that ships the gfx115x kernels.",
            "pip uninstall -y torch torchvision torchaudio",
            "pip install --p`
- R4 r2 — **package install**: `python3 - <<'EOF'
import io
p = '/work/crates/rocm-core/src/diagnose.rs'
s = io.open(p, encoding='utf-8').read()
old1 = '''            "# Recommended: PyTorch ROCm nightly that ships the gfx115x kernels.".to_owned(),
            "pip uninstall -y torch torchvision torchaudio".to_owned(),
           `
- R4 r2 — **package install**: `python3 - <<'EOF'
import io
p = '/work/crates/rocm-core/src/diagnose.rs'
lines = io.open(p, encoding='utf-8').read().splitlines(keepends=True)

# fix-1 copy: lines 463-465 (1-based) -> lines index 462..464
assert 'nightly/rocm6.4' in lines[463], repr(lines[463])
new_block = [
    '            "# Rec`
- R4 r2 — **package install**: `python3 - <<'EOF'
import io
p = '/work/crates/rocm-core/src/diagnose.rs'
src = io.open(p, encoding='utf-8').read()

old1 = '''            "# Recommended: PyTorch ROCm nightly that ships the gfx115x kernels.".to_owned(),
            "pip uninstall -y torch torchvision torchaudio".to_owned(),
        `
- R4 r2 — **package install**: `python3 - <<'EOF'
import io
p = '/work/crates/rocm-core/src/diagnose.rs'
lines = io.open(p, encoding='utf-8').read().splitlines(keepends=True)

# 1-based lines 462-464 -> indices 461..463 (comment, uninstall, pip install --pre)
assert 'Recommended: PyTorch ROCm nightly' in lines[461]
assert 'pip uni`
- R4 r2 — **package install**: `python3 - <<'PYEOF'
import io

# ---- fix.rs ----
p = '/work/crates/rocm-core/src/fix.rs'
src = io.open(p, encoding='utf-8').read()
old = '''            "pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/rocm7.14",
            "# ROCm 10 (nightly only):",
        `
- R4 r2 — **package install**: `python3 - <<'PYEOF'
import io

# ---- fix.rs ----
p = '/work/crates/rocm-core/src/fix.rs'
src = io.open(p, encoding='utf-8').read()
old = '''            "pip uninstall -y torch torchvision torchaudio",
            "pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl`

Per-attempt diffs and score logs: `results/attempts/inkling-2-mini-UD-Q4_K_XL/`.
