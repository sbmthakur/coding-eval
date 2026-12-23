# Solution

## Status
done

## What was wrong / what was added
Approval previews and job-console titles joined args with a bare space, so an argument containing a space or other special characters looked like multiple arguments. Added `quote_display_arg` and `display_args` to `crates/rocm-dash-tui/src/ui/exec.rs`: arguments that are empty or contain whitespace, `"`, or any of `[ ] ( ) & ; |` are wrapped in double quotes with inner `"` escaped as `\"`; other arguments are unchanged. `display_args` joins the quoted arguments with single spaces. Switched every `ui` display site that previously used `args.join(" ")` (including the instances `launch_args` preview) to `display_args`; spawned processes still receive the original `Vec<String>`.

## Files changed
- `crates/rocm-dash-tui/src/ui/exec.rs` — added `quote_display_arg`, `display_args`, and unit tests for plain/empty/whitespace/special/quote-escaping cases
- `crates/rocm-dash-tui/src/ui/automations_manager.rs` — approval preview uses `display_args`
- `crates/rocm-dash-tui/src/ui/command_screen.rs` — approval preview uses `display_args`
- `crates/rocm-dash-tui/src/ui/config_manager.rs` — approval preview uses `display_args`
- `crates/rocm-dash-tui/src/ui/engine_manager.rs` — approval preview uses `display_args`
- `crates/rocm-dash-tui/src/ui/install_manager.rs` — approval preview uses `display_args`
- `crates/rocm-dash-tui/src/ui/job_console.rs` — console title uses `display_args`
- `crates/rocm-dash-tui/src/ui/onboarding.rs` — approval preview uses `display_args`
- `crates/rocm-dash-tui/src/ui/runtime_manager.rs` — approval preview uses `display_args`
- `crates/rocm-dash-tui/src/ui/serve_wizard.rs` — approval preview uses `display_args`
- `crates/rocm-dash-tui/src/ui/tabs/instances.rs` — `launch_args` preview uses `display_args` (first 4 args, as before)
- `crates/rocm-dash-tui/src/ui/update_manager.rs` — approval preview uses `display_args`

## Tests run
- `cargo test -p rocm-dash-tui` — passed (811 unit tests, 20 dash_characterization, 5 dash_journeys, 5 wave0_job_bridge; 4 ignored)

## Assumptions
- Whitespace is tested with `char::is_whitespace`, covering spaces, tabs, newlines, and other Unicode whitespace.
- The instances detail `launch_args` preview counts as an args display site and was converted, preserving the existing first-4-args truncation.
- The `["generate", "an", "image"].join(" ")` test needle in `launcher.rs` and the `args.join(" ")` in `src/skills.rs` (outside `src/ui`) were left unchanged, as they are not `ui` command-line display sites.
