# Solution

## Status
done

## What was wrong / what was added
The PyTorch wheel-index remedies still pointed at ROCm 6: `fix-1-arch` pinned `nightly/rocm6.4`, and `fix-8-wheel-rocm` offered the `rocm6.4` / `rocm6.3` release indexes. A user following the advice would install a HIP 6 torch on a ROCm 7 system and trip the same check again. Each remedy now offers the release index `https://download.pytorch.org/whl/rocm7.14` (ROCm 7) and, for ROCm 10, which only has nightlies, `https://download.pytorch.org/whl/nightly/rocm10.0` with `--pre`. The fix.rs catalog copy and the diagnose.rs copies were updated in lockstep (same indexes, same flags, same steps); they are hand-maintained and intentionally not byte-identical, so each keeps its own wording and line-wrapping style.

## Files changed
- crates/rocm-core/src/fix.rs — fix-1-arch: release step now installs from `rocm7.14` (keeping the multi-line backslash-continuation shape) and adds the `ROCm 10 (nightly only)` line with `--pre` from `nightly/rocm10.0`; comment updated from "ROCm nightly" to "ROCm 7.x wheel". fix-8-wheel-rocm: the two `rocm6.4`/`rocm6.3` release lines replaced by a single `rocm7.14` line plus an `ROCm 10 (nightly only)` `--pre` line from `nightly/rocm10.0`.
- crates/rocm-core/src/diagnose.rs — check_1_arch_not_in_wheel: release step now installs from `rocm7.14` (multi-line shape preserved) and adds the `ROCm 10 (nightly only)` `--pre` line from `nightly/rocm10.0`; recommended comment updated from "PyTorch ROCm nightly" to "the ROCm 7.x wheel". check_8_wheel_rocm_mismatch (Linux branch): the two `rocm6.4`/`rocm6.3` lines replaced by `rocm7.14` plus an `ROCm 10 (nightly only)` `--pre` line from `nightly/rocm10.0`; the stale plural "Examples:" comment dropped. No step in either file now names an index older than ROCm 7.

## Tests run
- `cargo test -p rocm-core --lib` — passed (448 passed, 0 failed)

## Assumptions
- The two PyTorch-index remedy blocks (fix-1 and fix-8) in the catalog and in diagnose are hand-maintained copies that are deliberately not byte-identical (different comments/wording and line-wrapping); only the index URLs, release/nightly split, `--pre` flag, and uninstall step were updated, keeping each copy's style. The byte-identity sync helper is only wired up for fix-17 (and a needs_reboot check for fix-5), so the sync requirement was satisfied by keeping both copies consistent in content, not by restructuring them into one byte-equal block.
- The synthetic string `https://example.invalid/rocm6.4` in `apps/rocm/src/remote/doctor.rs` is a test fixture (not a PyTorch wheel index and not a remedy) and was left unchanged.
- `PROMPT.md` itself still mentions the old indexes by design (it describes the bug to fix) and was not edited.
