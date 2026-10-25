# Solution

## Status
done

## What was wrong / what was added
The wheel-mismatch remedy (`fix-8-wheel-rocm`) only offered the `rocm6.4` and
`rocm6.3` PyTorch indexes, and `fix-1-arch` pinned `nightly/rocm6.4` — but this
CLI installs ROCm 7.x (and supports the ROCm 10 layout), so following the
advice installed a HIP 6 torch on a ROCm 7 system and re-triggered the same
diagnosis. Both remedies now offer `https://download.pytorch.org/whl/rocm7.14`
for the release and `https://download.pytorch.org/whl/nightly/rocm10.0` (with
`--pre`) for ROCm 10, which only has nightlies. The catalog (fix.rs) and
diagnose (diagnose.rs) copies were updated with identical command lines so
they stay in sync; the existing sync test (`assert_plan_matches_the_catalog_copy`)
still passes.

## Files changed
- `crates/rocm-core/src/fix.rs` — `fix-1-arch` nightly index changed from
  `nightly/rocm6.4` to `nightly/rocm10.0`; `fix-8-wheel-rocm` now offers the
  `rocm7.14` release index and the `nightly/rocm10.0` index with `--pre`,
  each labelled with a comment line.
- `crates/rocm-core/src/diagnose.rs` — same two updates in the `Fix` copies
  attached by `check_1_arch` and `check_8_wheel_rocm_mismatch` (Linux branch).

## Tests run
- `cargo test -p rocm-core --lib` — passed (448 passed; 0 failed)

## Assumptions
- For `fix-1-arch`, the minimal correct update is re-pointing its single
  nightly pin to `nightly/rocm10.0` (keeping the existing `--pre`), rather than
  adding a release option; the check is about gfx coverage, which the prompt
  ties to the nightly index.
- Added `# ROCm 7 (release):` / `# ROCm 10 (nightlies only):` comment lines in
  the `fix-8-wheel-rocm` command blocks to make clear which index is which,
  matching the existing comment-line style.
