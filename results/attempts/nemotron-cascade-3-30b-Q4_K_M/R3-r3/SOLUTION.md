# Solution

## Status
done

## What was wrong / what was added
- Command-line previews (approval-dialog previews, job-console titles, instances launch-args preview) previously joined args with a bare space, which misrenders arguments containing spaces or shell-special characters.
- Added `quote_display_arg` and `display_args` to `crates/rocm-dash-tui/src/ui/exec.rs`:
  - `quote_display_arg(value)` wraps a value in `"` when it is empty or contains whitespace (via `char::is_whitespace`), `"`, or any of `[ ] ( ) & ; |`, escaping inner `"` as `\"`; otherwise returns the value unchanged.
  - `display_args(args)` joins args with single spaces, quoting each arg via `quote_display_arg`.
- `exe_label(&cmd)` stays unquoted; only the args portion goes through `display_args`.
- Updated all 11 args-join-for-display sites to use `display_args`:
  - `config_manager.rs:165`, `engine_manager.rs:179`, `command_screen.rs:134`, `automations_manager.rs:177`, `runtime_manager.rs:297`, `job_console.rs:96` (job-console title uses `job.args`), `onboarding.rs:487`, `install_manager.rs:285`, `serve_wizard.rs:349`, `update_manager.rs:171` (`action.args()`), and `tabs/instances.rs:496` (first-4 `launch_args` slice, now `&inst.launch_args[..len.min(4)]` preserving the old truncation behavior).
- All imports updated to the shared style `{display_args, exe_label, resolve_exe}` (or `display_args` only where `exe_label`/`resolve_exe` aren't used, e.g. `job_console.rs` and `tabs/instances.rs`).
- Spawned processes still receive args as `Vec<String>`; only display text is quoted.
- New unit tests in `exec.rs` `mod tests` cover empty value, whitespace/tab/newline quoting, inner `"` escaping, special-character sets, plain values unchanged, per-arg quoting with space joins, and empty-slice join.

## Files changed
- `crates/rocm-dash-tui/src/ui/exec.rs` — added `quote_display_arg`, `display_args`, and unit tests
- `crates/rocm-dash-tui/src/ui/config_manager.rs` — display join updated
- `crates/rocm-dash-tui/src/ui/engine_manager.rs` — display join updated
- `crates/rocm-dash-tui/src/ui/command_screen.rs` — display join updated
- `crates/rocm-dash-tui/src/ui/automations_manager.rs` — display join updated
- `crates/rocm-dash-tui/src/ui/runtime_manager.rs` — display join updated
- `crates/rocm-dash-tui/src/ui/job_console.rs` — title join updated
- `crates/rocm-dash-tui/src/ui/onboarding.rs` — display join updated
- `crates/rocm-dash-tui/src/ui/install_manager.rs` — display join updated
- `crates/rocm-dash-tui/src/ui/serve_wizard.rs` — display join updated
- `crates/rocm-dash-tui/src/ui/update_manager.rs` — title join updated
- `crates/rocm-dash-tui/src/ui/tabs/instances.rs` — launch-args display join updated (first-4-args slice preserved)

## Tests run
- `cargo test -p rocm-dash-tui` — all test binaries pass: 815 passed / 0 failed / 4 ignored (lib), 20 passed (dash_characterization), 5 passed (dash_journeys), 5 passed (wave0_job_bridge), 0 doc-tests; 845 tests total, 0 failures.
- `cargo test -p rocm-dash-tui quote_display_arg` — 5 passed, 0 failed (new helper tests).
- `cargo clippy -p rocm-dash-tui --all-targets` — finished with no warnings.

## Assumptions
- No ambiguous requirements found; the task explicitly allowed new unit tests in `exec.rs mod tests`, and existing tests were left unmodified.
- `launcher.rs:592` `.join(" ")` remains untouched since it joins a literal `["generate", "an", "image"]` search needle, not command args for display.
