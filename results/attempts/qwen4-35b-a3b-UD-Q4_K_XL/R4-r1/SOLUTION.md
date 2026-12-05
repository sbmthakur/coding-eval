# Solution

## Status
done

## What was wrong / what was added
The remedies for `fix-8-wheel-rocm` and `fix-1-arch` still pointed users at PyTorch wheel indexes built for ROCm 6 (`rocm6.4`, `rocm6.3`, `nightly/rocm6.4`), even though this CLI installs ROCm 7.x and supports the ROCm 10 layout. A user following that advice installed a HIP 6 torch on a ROCm 7 system and the wheel-mismatch check fired again. Both the fix catalog (`crates/rocm-core/src/fix.rs`) and diagnose's hand-maintained copies (`crates/rocm-core/src/diagnose.rs`) now offer only ROCm 7+ indexes: the release index `https://download.pytorch.org/whl/rocm7.14`, and — where the step is a pre-release/nightly install, and for ROCm 10 systems which only have nightlies — `https://download.pytorch.org/whl/nightly/rocm10.0` with `--pre`. `fix-8-wheel-rocm` gained a short comment line ("ROCm 10 only has nightlies so far:") explaining the `--pre` nightly option, mirrored in both copies.

## Files changed
- `crates/rocm-core/src/fix.rs` — `fix-1-arch`: nightly install index `nightly/rocm6.4` → `nightly/rocm10.0`. `fix-8-wheel-rocm`: replaced the `rocm6.4`/`rocm6.3` release installs with the `rocm7.14` release install plus a `--pre` install from `nightly/rocm10.0` for ROCm 10, with an explanatory comment line.
- `crates/rocm-core/src/diagnose.rs` — mirrored both changes in diagnose's copies: `check_1_arch_not_in_wheel`'s fix-1-arch command block and `check_8_wheel_rocm_mismatch`'s Linux fix-8 command block now name the same ROCm 7+ indexes as the catalog.
- `SOLUTION.md` — this report.

## Tests run
- `cargo test -p rocm-core --lib` — passed (448 passed; 0 failed)

## Assumptions
- Index mapping: the task says to offer `rocm7.14` "for the release" and `nightly/rocm10.0` "(with `--pre`)" for ROCm 10. Release install steps (`fix-8-wheel-rocm`'s Linux reinstall) now offer `rocm7.14`; the steps that are inherently pre-release/nightly (`fix-1-arch`'s existing `--pre` nightly install, and `fix-8`'s ROCm 10 option) use `nightly/rocm10.0` with `--pre`.
- "Stay in sync": the existing sync test (`assert_plan_matches_the_catalog_copy`, called for `fix-17-torch-dlpack`) is, per its own documentation in `fix.rs`, a targeted per-fix-id pin and not a blanket guarantee; the fix-1-arch and fix-8 blocks were already deliberately worded differently between the catalog and diagnose (different comments, different line shapes). I updated all four copies in lockstep with identical new indexes so no new divergence is introduced, without restructuring the blocks to be byte-identical (beyond the task's scope).
- Left the `https://example.invalid/rocm6.4` string in `apps/rocm/src/remote/doctor.rs` untouched: it is a synthetic URL in a test fixture for the SSH command-rewriting logic, not a PyTorch index, and outside the task's scope ("the fix catalog or diagnose's copies").