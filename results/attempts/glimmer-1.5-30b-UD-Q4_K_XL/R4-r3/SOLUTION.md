# Solution

## Status
done

## What was wrong / what was added
`fix-8-wheel-rocm` and `fix-1-arch` advised reinstalling PyTorch from ROCm 6 indexes (`rocm6.4`, `rocm6.3`, `nightly/rocm6.4`), which on a ROCm 7 system installs a HIP 6 torch and re-triggers the mismatch. Both remedies, in both the fix catalog and diagnose's copies, now offer `https://download.pytorch.org/whl/rocm7.14` (release, no `--pre`) and `https://download.pytorch.org/whl/nightly/rocm10.0` (with `--pre`, since ROCm 10 only has nightlies); `fix-1-arch` now points at the `nightly/rocm10.0` index, keeping its existing `--pre`.

## Files changed
- `crates/rocm-core/src/fix.rs` — updated `fix-1-arch` and `fix-8-wheel-rocm` catalog commands from ROCm 6 indexes to `rocm7.14` / `nightly/rocm10.0` (with `--pre` on the nightly).
- `crates/rocm-core/src/diagnose.rs` — updated the `check_1_arch_not_in_wheel` and `check_8_wheel_rocm_mismatch` copies identically, keeping them in sync with the catalog.

## Tests run
- `cargo test -p rocm-core --lib` — passed (448 passed, 0 failed).

## Assumptions
- `fix-1-arch` should move to `nightly/rocm10.0` (preserving its nightly + `--pre` shape) rather than the `rocm7.14` release index, since it is specifically a nightly remedy for missing gfx kernels.
