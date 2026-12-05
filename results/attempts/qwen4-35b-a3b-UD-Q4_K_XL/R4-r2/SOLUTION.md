# Solution

## Status
done

## What was wrong / what was added
The wheel-mismatch remedy (`fix-8-wheel-rocm`) and the gfx-arch remedy (`fix-1-arch`) pointed users at PyTorch wheel indexes older than ROCm 7 (`whl/rocm6.4`, `whl/rocm6.3`, and `whl/nightly/rocm6.4`), so a ROCm 7 system following the advice installed a HIP 6 torch and re-triggered the same check. Both the fix catalog (`fix.rs`) and diagnose's hand-maintained copies (`diagnose.rs`) now offer `https://download.pytorch.org/whl/rocm7.14` for the release and `https://download.pytorch.org/whl/nightly/rocm10.0` (with `--pre`) for ROCm 10, which only has nightlies. No step in either file names a PyTorch index older than ROCm 7 anymore, and the catalog and diagnose copies were updated consistently so they stay in sync.

## Files changed
- `crates/rocm-core/src/fix.rs` — `fix-1-arch` nightly index changed from `nightly/rocm6.4` to `nightly/rocm10.0` (the `--pre` flag was already there); `fix-8-wheel-rocm` release indexes `rocm6.4`/`rocm6.3` replaced with `rocm7.14` plus a `--pre` `nightly/rocm10.0` line for ROCm 10, with a comment noting ROCm 10 only has nightlies.
- `crates/rocm-core/src/diagnose.rs` — same URL updates in diagnose's copies of the `fix-1-arch` and `fix-8-wheel-rocm` fix plans (Linux branch of `check_8_wheel_rocm_mismatch`), keeping them in sync with the catalog.

## Tests run
- `cargo test -p rocm-core --lib` — passed (448 passed; 0 failed)

## Assumptions
- For `fix-1-arch`, whose remedy was already a nightly install with `--pre`, the ROCm 10 nightly index `nightly/rocm10.0` is the correct replacement (keeping the existing `--pre`); the release index `rocm7.14` replaces the two stale release indexes in `fix-8-wheel-rocm`, with the ROCm 10 nightly added alongside it since ROCm 10 only has nightlies.
- The test fixtures in `apps/rocm/src/remote/doctor.rs` use the synthetic URL `https://example.invalid/rocm6.4`; that is not a real PyTorch index, is outside the task's stated scope (fix catalog and diagnose copies), and exists only to test SSH command rewriting, so it was left unchanged.
- Existing sync-test infrastructure (`assert_plan_matches_the_catalog_copy`) is unchanged; the catalog and diagnose copies of both fixes were updated in the same edit so neither names a pre-ROCm-7 index.
