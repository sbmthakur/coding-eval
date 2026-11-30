# Solution

## Status
done

## What was wrong / what was added
Approval-dialog previews and job-console titles built the command line by
joining args with a bare space (`args.join(" ")`), so an argument containing a
space — e.g. `--prefix "/mnt/my folder"` — rendered as two arguments and the
preview misrepresented what would run. This was display-only; the spawned
process already receives the args as a `Vec<String>`.

Added two functions to `crates/rocm-dash-tui/src/ui/exec.rs`:
- `quote_display_arg(value: &str) -> String` — wraps a value in double quotes
  if it is empty or contains whitespace, `"`, or any of `[ ] ( ) & ; |`,
  escaping inner `"` as `\"`. Otherwise returns the value unchanged.
- `display_args(args: &[String]) -> String` — joins the args with single
  spaces, quoting each one as above.

All approval-preview / job-console / instance-card display sites in
`crates/rocm-dash-tui/src/ui` that joined args with a bare space now use
`display_args` instead.

## Files changed
- `crates/rocm-dash-tui/src/ui/exec.rs` — added `quote_display_arg` and `display_args` (plus unit tests)
- `crates/rocm-dash-tui/src/ui/automations_manager.rs` — preview line now uses `display_args`
- `crates/rocm-dash-tui/src/ui/command_screen.rs` — preview line now uses `display_args`
- `crates/rocm-dash-tui/src/ui/config_manager.rs` — preview line now uses `display_args`
- `crates/rocm-dash-tui/src/ui/engine_manager.rs` — preview line now uses `display_args`
- `crates/rocm-dash-tui/src/ui/install_manager.rs` — preview line now uses `display_args`
- `crates/rocm-dash-tui/src/ui/job_console.rs` — console title now uses `display_args`
- `crates/rocm-dash-tui/src/ui/onboarding.rs` — preview line now uses `display_args`
- `crates/rocm-dash-tui/src/ui/runtime_manager.rs` — preview line now uses `display_args`
- `crates/rocm-dash-tui/src/ui/serve_wizard.rs` — preview cmdline now uses `display_args`
- `crates/rocm-dash-tui/src/ui/tabs/instances.rs` — instance card args line now uses `display_args`
- `crates/rocm-dash-tui/src/ui/update_manager.rs` — preview line now uses `display_args`

## Tests run
- `cargo test -p rocm-dash-tui` — passed (815 lib tests + 20 + 5 + 5 integration tests, 0 failed)

## Assumptions
- `crates/rocm-dash-tui/src/ui/launcher.rs` also joins a string with `" "`, but
  it is a test needle assertion (`["generate", "an", "image"].join(" ")`), not a
  display of args, so it was left unchanged.
- `services_manager.rs` formats a service-lifecycle command line with explicit
  embeds rather than `args.join(" ")`, so it was left unchanged.
