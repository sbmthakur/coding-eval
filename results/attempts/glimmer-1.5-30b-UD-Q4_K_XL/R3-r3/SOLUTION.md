# Solution

## Status
done

## What was wrong / what was added
Approval-dialog previews and job-console titles joined argv with a bare space, so an argument containing a space or shell-special characters looked like multiple arguments. Added `quote_display_arg` and `display_args` to `crates/rocm-dash-tui/src/ui/exec.rs` (display-only quoting; spawned processes still receive `Vec<String>`), and switched every display join of args in `crates/rocm-dash-tui/src/ui` to `display_args`.

## Files changed
- `crates/rocm-dash-tui/src/ui/exec.rs` — added `quote_display_arg` (double-quotes empty values or values containing whitespace, `"`, or `[ ] ( ) & ; |`, escaping inner `"` as `\"`) and `display_args` (single-space join of quoted args), plus unit tests.
- `crates/rocm-dash-tui/src/ui/update_manager.rs` — approval preview now uses `display_args`.
- `crates/rocm-dash-tui/src/ui/serve_wizard.rs` — approval preview now uses `display_args`.
- `crates/rocm-dash-tui/src/ui/runtime_manager.rs` — approval preview now uses `display_args`.
- `crates/rocm-dash-tui/src/ui/onboarding.rs` — approval preview now uses `display_args`.
- `crates/rocm-dash-tui/src/ui/install_manager.rs` — approval preview now uses `display_args`.
- `crates/rocm-dash-tui/src/ui/engine_manager.rs` — approval preview now uses `display_args`.
- `crates/rocm-dash-tui/src/ui/config_manager.rs` — approval preview now uses `display_args`.
- `crates/rocm-dash-tui/src/ui/command_screen.rs` — approval preview now uses `display_args`.
- `crates/rocm-dash-tui/src/ui/automations_manager.rs` — approval preview now uses `display_args`.
- `crates/rocm-dash-tui/src/ui/job_console.rs` — console title now uses `display_args`.
- `crates/rocm-dash-tui/src/ui/tabs/instances.rs` — launch-args display (first 4) now uses `display_args`.

## Tests run
- `cargo test -p rocm-dash-tui` — passed (811 unit tests, 20 + 5 + 5 integration tests, 0 failed).
- `cargo fmt --check -p rocm-dash-tui` — passed.

## Assumptions
- The `launch_args` display in `tabs/instances.rs` counts as joining args for display and was converted; the remaining `["generate", "an", "image"].join(" ")` in `launcher.rs` is a test search needle for words, not argv display, and was left unchanged.
- "Whitespace" means Rust `char::is_whitespace`; only inner `"` is escaped (backslashes are left as-is), per the spec.
