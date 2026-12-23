# Solution

## Status
done

## What was wrong / what was added
Approval-dialog previews and job-console titles joined args with a bare space, so an argument containing a space (e.g. `/mnt/my folder`) looked like two arguments. Added `quote_display_arg` and `display_args` to `crates/rocm-dash-tui/src/ui/exec.rs`: the former double-quotes empty values or values containing whitespace, `"`, or any of `[ ] ( ) & ; |`, escaping inner `"` as `\"`, and otherwise returns the value unchanged; the latter joins quoted args with single spaces. All display joins in `crates/rocm-dash-tui/src/ui` now use `display_args`; spawned processes still receive the original `Vec<String>`.

## Files changed
- `crates/rocm-dash-tui/src/ui/exec.rs` — added `quote_display_arg` and `display_args` plus unit tests
- `crates/rocm-dash-tui/src/ui/update_manager.rs` — approval preview now uses `display_args`
- `crates/rocm-dash-tui/src/ui/engine_manager.rs` — approval preview now uses `display_args`
- `crates/rocm-dash-tui/src/ui/install_manager.rs` — approval preview now uses `display_args`
- `crates/rocm-dash-tui/src/ui/serve_wizard.rs` — approval preview now uses `display_args`
- `crates/rocm-dash-tui/src/ui/config_manager.rs` — approval preview now uses `display_args`
- `crates/rocm-dash-tui/src/ui/runtime_manager.rs` — approval preview now uses `display_args`
- `crates/rocm-dash-tui/src/ui/command_screen.rs` — approval preview now uses `display_args`
- `crates/rocm-dash-tui/src/ui/onboarding.rs` — approval preview now uses `display_args`
- `crates/rocm-dash-tui/src/ui/automations_manager.rs` — approval preview now uses `display_args`
- `crates/rocm-dash-tui/src/ui/job_console.rs` — console title now uses `display_args`
- `crates/rocm-dash-tui/src/ui/tabs/instances.rs` — instance card args summary now uses `display_args`

## Tests run
- `cargo test -p rocm-dash-tui` — passed (811 passed, 0 failed, 4 ignored; plus 20 + 5 + 5 integration tests passed)
- `cargo fmt -p rocm-dash-tui -- --check` — initially flagged formatting in the new code; ran `cargo fmt -p rocm-dash-tui` and it then passed

## Assumptions
- "Whitespace" means `char::is_whitespace()` (space, tab, newline, and other Unicode whitespace).
- Only inner `"` is escaped (`\"`); backslashes and other characters are passed through as-is, per the spec.
- The instances detail pane that renders `launch_args` one-per-line does not join args, so it was left unchanged; the `src/skills.rs` join is outside `src/ui` and was left unchanged.
