# Solution

## Status
done

## What was wrong / what was added
`rocm fix`/`rocm diagnose` pointed ROCm 7 users at ROCm 6 PyTorch indexes: the
`fix-8-wheel-rocm` remedy offered only `whl/rocm6.4` and `whl/rocm6.3` indexes,
and `fix-1-arch` pinned `whl/nightly/rocm6.4`. A user following that advice
installs a HIP 6 torch on a ROCm 7 system and the wheel/ROCm mismatch check
fires again. The remedies now name no PyTorch index older than ROCm 7:
`https://download.pytorch.org/whl/rocm7.14` for the release, and
`https://download.pytorch.org/whl/nightly/rocm10.0` (with `--pre`, since ROCm 10
only has nightlies) for ROCm 10. Both the fix catalog (`fix.rs`) and diagnose's
hand-maintained copies (`diagnose.rs`, in `check_1_arch_not_in_wheel` and
`check_8_wheel_rocm_mismatch`) were updated in lockstep, and the URL-bearing
lines in the two copies remain identical to each other.

## Files changed
- `crates/rocm-core/src/fix.rs` — `fix-1-arch` recipe: nightly index
  `nightly/rocm6.4` -> `nightly/rocm10.0` (keeps the existing `--pre`);
  `fix-8-wheel-rocm` recipe: the `rocm6.4`/`rocm6.3` index examples replaced
  with the `rocm7.14` release index and the `nightly/rocm10.0` index with
  `--pre`.
- `crates/rocm-core/src/diagnose.rs` — the matching copies of the same two
  command blocks (`check_1_arch_not_in_wheel`, `check_8_wheel_rocm_mismatch`
  Linux branch) updated with the identical new index URLs.

## Tests run
- `cargo test -p rocm-core --lib` — passed (448 passed; 0 failed; 0 ignored)

## Assumptions
- For `fix-1-arch` (whose remedy is the nightly that ships the new gfx kernels,
  already invoked with `--pre`), the pinned nightly index was updated to
  `nightly/rocm10.0` rather than the release `rocm7.14` index, since the fix is
  specifically about nightly wheels and the task names `nightly/rocm10.0` (with
  `--pre`) as the ROCm 10 offering; `rocm7.14` is offered in `fix-8-wheel-rocm`
  as the release index.
- The Windows branch of `fix-8-wheel-rocm` names no PyTorch index (only
  TheRock), so it was left unchanged.
- The existing byte-equality sync test (`assert_plan_matches_the_catalog_copy`)
  is wired only to `fix-17-torch-dlpack`; `fix-1-arch` and `fix-8-wheel-rocm`
  copies were kept consistent by editing both copies identically for the URL
  lines, preserving each copy's existing surrounding prose and structure.
