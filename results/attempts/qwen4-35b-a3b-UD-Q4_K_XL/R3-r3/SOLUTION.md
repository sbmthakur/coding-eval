# Solution

## Status
done

## What was wrong / what was added
Approval-dialog previews and job-console titles built command lines with `args.join(" ")`, so an argument containing a space (e.g. `--prefix "/mnt/my folder"`) displayed as two arguments and misrepresented what would run. Added `quote_display_arg` and `display_args` to `crates/rocm-dash-tui/src/ui/exec.rs`: the former wraps a value in double quotes (escaping inner `"` as `\"`) when it is empty or contains whitespace, `"`, or any of `[ ] ( ) & ; |`, otherwise returns it unchanged; the latter joins args with single spaces, quoting each. All display join sites under `src/ui` now use `display_args`.

## Files changed
- crates/rocm-dash-tui/src/ui/exec.rs — added `quote_display_arg` and `display_args` plus unit tests
- crates/rocm-dash-tui/src/ui/automations_manager.rs — approval preview uses `display_args`
- crates/rocm-dash-tui/src/ui/command_screen.rs — approval preview uses `display_args`
- crates/rocm-dash-tui/src/ui/config_manager.rs — approval preview uses `display_args`
- crates/rocm-dash-tui/src/ui/engine_manager.rs — approval preview uses `display_args`
- crates/rocm-dash-tui/src/ui/install_manager.rs — approval preview uses `display_args`
- crates/rocm-dash-tui/src/ui/job_console.rs — job console title uses `display_args`
- crates/rocm-dash-tui/src/ui/onboarding.rs — approval preview uses `display_args`
- crates/rocm-dash-tui/src/ui/runtime_manager.rs — approval preview uses `display_args`
- crates/rocm-dash-tui/src/ui/serve_wizard.rs — approval preview uses `display_args`
- crates/rocm-dash-tui/src/ui/tabs/instances.rs — instance summary "args:" line uses `display_args`
- crates/rocm-dash-tui/src/ui/update_manager.rs — approval preview uses `display_args`

## Tests run
- `cargo test -p rocm-dash-tui` — passed (810 + 20 + 5 + 5 unit/integration tests, 0 failed; includes new `quote_display_arg`/`display_args` tests)
- `cargo fmt -p rocm-dash-tui -- --check` — clean after formatting the new code

## Assumptions
- The task scoped changes to `src/ui`, so `src/skills.rs` (a non-ui display join) was left alone.
- `launcher.rs`'s `["generate", "an", "image"].join(" ")` is a test search needle, not a command-line display, so it was not changed; likewise the instance detail modal's `launch_args` pane, which renders one arg per line (no join).
