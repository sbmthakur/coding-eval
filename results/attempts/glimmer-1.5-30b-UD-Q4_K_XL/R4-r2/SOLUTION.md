# Solution

## Status
done

## What was wrong / what was added
`fix-8-wheel-rocm` only offered `rocm6.4`/`rocm6.3` PyTorch indexes and `fix-1-arch` pinned `nightly/rocm6.4`, so following the advice installed a HIP 6 torch on a ROCm 7 system and the mismatch check fired again. Both remedies (in the `fix.rs` catalog and in `diagnose.rs`) now offer `https://download.pytorch.org/whl/rocm7.14` for the release and `https://download.pytorch.org/whl/nightly/rocm10.0` with `--pre` for ROCm 10, which only has nightlies; no PyTorch index older than ROCm 7 remains in either file. The diagnose Linux plans for `fix-1-arch` and `fix-8-wheel-rocm` are now byte-identical to the catalog recipes, and a regression test pins the new indexes and that sync.

## Files changed
- `crates/rocm-core/src/fix.rs` — updated `fix-1-arch` and `fix-8-wheel-rocm` catalog commands from ROCm 6 indexes to ROCm 7.14 release and `--pre` ROCm 10.0 nightly.
- `crates/rocm-core/src/diagnose.rs` — updated the `check_1_arch_not_in_wheel` and `check_8_wheel_rocm_mismatch` (Linux) plans to match the catalog exactly, and added `arch_and_wheel_rocm_fixes_offer_only_rocm_7_and_up_indexes`.

## Tests run
- `cargo test -p rocm-core --lib` — passed (449 passed, 0 failed)
- `cargo test -p rocm-core --lib arch_and_wheel_rocm` — passed (1 passed)
- `cargo fmt -p rocm-core` — applied formatting; re-ran the full suite afterwards, passed

## Assumptions
- Both fixes should statically offer both the ROCm 7.14 release and the ROCm 10.0 nightly as alternatives (matching the existing two-example structure of `fix-8`), since the catalog is static and cannot branch on the system ROCm major; the ROCm 10 line is labelled as the nightly-only alternative. The Windows/TheRock branch of `fix-8-wheel-rocm` in `diagnose.rs` names no PyTorch index and was left as-is.
