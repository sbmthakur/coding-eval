# Solution

## Status
done

## What was wrong / what was added
`fix-1-arch` pinned `nightly/rocm6.4` and `fix-8-wheel-rocm` only offered
`rocm6.4`/`rocm6.3`, so following the advice installed a HIP 6 torch on a
ROCm 7 system and the mismatch check fired again. Both remedies now offer
`https://download.pytorch.org/whl/rocm7.14` (release) and
`https://download.pytorch.org/whl/nightly/rocm10.0` with `--pre` (ROCm 10
nightlies only), with no pre-ROCm-7 index named anywhere in the fix catalog
or diagnose's copies. The diagnose copies of `fix-1-arch` and the Linux
`fix-8-wheel-rocm` were also unified line-for-line with their catalog
recipes, and a regression test pins that sync plus the required indexes.

## Files changed
- `crates/rocm-core/src/fix.rs` — `fix-1-arch` and `fix-8-wheel-rocm` catalog recipes now offer `rocm7.14` and `--pre nightly/rocm10.0` instead of `rocm6.x` indexes.
- `crates/rocm-core/src/diagnose.rs` — matching updates to the diagnose copies of `fix-1-arch` and `fix-8-wheel-rocm` (kept identical to the catalog), plus a new test asserting the plans match the catalog and name no pre-ROCm-7 index.

## Tests run
- `cargo test -p rocm-core --lib` — passed (449 passed, 0 failed)
- `cargo test -p rocm-core --lib arch_and_wheel_mismatch` — passed (1 passed)

## Assumptions
- Both remedies should offer both the ROCm 7.14 release and the ROCm 10 nightly, since each fix can occur on either ROCm major; the nightly install always carries `--pre`.
- The Windows `fix-8-wheel-rocm` branch (TheRock wheels, no PyTorch index) is unchanged; only the Linux branch is unified with the catalog.
