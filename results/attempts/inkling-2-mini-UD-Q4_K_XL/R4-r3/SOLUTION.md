# Solution

## Status
done

## What was wrong / what was added
The fix catalog and diagnose's copies still pointed ROCm 7 users at ROCm 6
PyTorch indexes: `fix-8-wheel-rocm` offered `whl/rocm6.4` and `whl/rocm6.3`
(a HIP 6 torch on a ROCm 7 system, which re-triggers the same check), and
`fix-1-arch` pinned `nightly/rocm6.4`. Both surfaces now offer
`https://download.pytorch.org/whl/rocm7.14` for the release, and
`https://download.pytorch.org/whl/nightly/rocm10.0` (with `--pre`) for ROCm 10,
which only has nightlies. The catalog copy (`fix.rs`) and the diagnose copy
(`diagnose.rs`) were updated consistently, keeping the existing
release/nightly split and each copy's own style.

## Files changed
- crates/rocm-core/src/fix.rs — fix-1-arch and fix-8-wheel-rocm catalog recipes: dropped rocm6.x indexes; added rocm7.14 release line and rocm10.0 nightly line (with --pre).
- crates/rocm-core/src/diagnose.rs — fix-1-arch fix (Linux pip step) and fix-8-wheel-rocm Linux branch: same index replacement (rocm7.14 release + nightly/rocm10.0 with --pre).

## Tests run
- `cargo test -p rocm-core --lib` — 448 passed, 0 failed

## Assumptions
- The `example.invalid/rocm6.4` URLs in `apps/rocm/src/remote/doctor.rs` are a deliberately fake fixture in a remote-doctor SSH-rendering test, not a real PyTorch index, so they were left untouched.
- No existing sync test pins fix-1-arch / fix-8-wheel-rocm byte-equality (only fix-17-torch-dlpack and fix-5-amdgpu-load are wired up), so the two surfaces were kept consistent manually rather than by adding new sync assertions.
