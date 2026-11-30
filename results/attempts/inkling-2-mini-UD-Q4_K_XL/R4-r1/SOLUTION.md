# Solution

## Status
done

## What was wrong / what was added
The fix catalog (`crates/rocm-core/src/fix.rs`) and diagnose's copies
(`crates/rocm-core/src/diagnose.rs`) offered PyTorch indexes pinned to ROCm 6:
`fix-1-arch` installed `--pre` from `nightly/rocm6.4`, and `fix-8-wheel-rocm`
offered `rocm6.4` and `rocm6.3`. A user on a ROCm 7.x system following the
 advice would install a HIP 6 torch, re-triggering the same check. The two
 recipes now offer ROCm 7+ indexes only: the release
 `https://download.pytorch.org/whl/rocm7.14`, and `https://download.pytorch.org/whl/nightly/rocm10.0`
 (with `--pre`) for ROCm 10, which only has nightlies. Both the catalog recipes
 and diagnose's per-module copies were updated, with matching wording so the two
 surfaces stay in sync (the existing catalog↔diagnose sync test still passes).

## Files changed
- `crates/rocm-core/src/fix.rs` — `fix-1-arch` commands now install from the
  rocm7.14 release index (plus the ROCm 10 nightly with `--pre`); `fix-8-wheel-rocm`
  commands now offer rocm7.14 and `nightly/rocm10.0` (`--pre`) instead of rocm6.4/rocm6.3.
- `crates/rocm-core/src/diagnose.rs` — the diagnose-side copies of the same two
  fixes (`check_1_arch` and `check_8_wheel_rocm_mismatch`, Linux branch) updated
  to the same indexes and wording, including the "ROCm 10 has only nightly wheels" note.

## Tests run
- `cargo test -p rocm-core --lib` — passed (448 passed, 0 failed)

## Assumptions
- The `example.invalid/rocm6.4` fixture in `apps/rocm/src/remote/doctor.rs` is a
  deliberately fake URL used to test ssh-rewrite of a multi-line fix command,
  not a PyTorch index; left unchanged.
- `fix-1-arch`'s diagnosis copy keeps its own (shorter) phrasing, as before;
  the catalog and diagnose copies are byte-identical only for the fix-17-torch-dlpack
  plan, which is what the existing sync test pins.
- The Windows branch of fix-8 (TheRock wheels) was left as-is — it names no
  PyTorch index.
- Each recipe now lists both indexes as install commands with a comment saying
  which ROCm major each is for, mirroring the pre-existing two-line pattern
  (release vs ROCm 10 nightly), rather than nesting one inside the other.
