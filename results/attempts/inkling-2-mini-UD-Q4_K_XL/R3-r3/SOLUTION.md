# Solution

## Status
done

## What was wrong / what was added
Approval-dialog previews and job-console titles built the command line with `args.join(" ")`, so an argument containing a space (e.g. `--prefix "/mnt/my folder"`) rendered as two arguments and misrepresented what would actually run. Added two display-only helpers to `crates/rocm-dash-tui/src/ui/exec.rs`:
- `pub fn quote_display_arg(value: &str) -> String` — returns the value unchanged when it is non-empty and contains no whitespace, `"`, or any of `[ ] ( ) & ; |`; otherwise wraps it in double quotes, escaping inner `"` as `\"`.
- `pub fn display_args(args: &[String]) -> String` — joins the args with single spaces, quoting each one via `quote_display_arg`.

Every bare-`join(" ")` display site in `crates/rocm-dash-tui/src/ui` now uses `display_args` (approval previews in automations/command/config/engine/install/onboarding/runtime/serve-wizard/update managers, the job-console title, and the instances-tab args summary). The spawned process still receives the raw `Vec<String>` args. The instances-tab summary now decides between `"(none)"` and the quoted preview based on the (truncated) arg count, not the joined string, preserving the `(none)` behaviour. The `["generate", "an", "image"].join(" ")` in launcher.rs is a test-needle, not an args display, so it was left alone.

## Files changed
- `crates/rocm-dash-tui/src/ui/exec.rs` — added `quote_display_arg` and `display_args`, plus unit tests for both.
- `crates/rocm-dash-tui/src/ui/automations_manager.rs` — preview line uses `display_args(&args)`.
- `crates/rocm-dash-tui/src/ui/command_screen.rs` — same.
- `crates/rocm-dash-tui/src/ui/config_manager.rs` — same.
- `crates/rocm-dash-tui/src/ui/engine_manager.rs` — same.
- `crates/rocm-dash-tui/src/ui/install_manager.rs` — same.
- `crates/rocm-dash-tui/src/ui/onboarding.rs` — same.
- `crates/rocm-dash-tui/src/ui/runtime_manager.rs` — same.
- `crates/rocm-dash-tui/src/ui/serve_wizard.rs` — `cmdline` uses `display_args(&args)`.
- `crates/rocm-dash-tui/src/ui/update_manager.rs` — preview uses `display_args(&action.args())`.
- `crates/rocm-dash-tui/src/ui/job_console.rs` — title uses `display_args(&job.args)`.
- `crates/rocm-dash-tui/src/ui/tabs/instances.rs` — args summary uses `display_args` on the truncated (≤4) arg slice.

## Tests run
- `cargo test -p rocm-dash-tui` — passed (812 unit tests + 20 dash_characterization + 5 dash_journeys + 5 wave0_job_bridge, 0 failed; includes 5 new tests for the two new helpers)

## Assumptions
- In the instances tab, the existing `take(4)` truncation and `"(none)"` fallback are preserved; only the join/quote step changed.
- The launcher.rs `join(" ")` at line 592 is a test needle comparing rendered output, not an args display, so it was not changed.
