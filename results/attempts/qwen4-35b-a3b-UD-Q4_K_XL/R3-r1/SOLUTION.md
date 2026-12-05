# Solution

## Status
done

## What was wrong / what was added
Approval-dialog previews and job-console titles rendered a command line with
`args.join(" ")`, so an argument that itself contains a space (e.g. `--prefix`
followed by `/mnt/my folder`) was displayed as if it were two arguments, and an
empty argument vanished entirely. The spawned process was never affected — it
already receives the real `Vec<String>` — so this was purely a display defect.

Added two helpers to `crates/rocm-dash-tui/src/ui/exec.rs`:

- `quote_display_arg(value: &str) -> String` — returns the value unchanged
  unless it is empty or contains whitespace, `"`, or any of `[ ] ( ) & ; |`;
  in that case it wraps the value in double quotes and escapes inner `"` as `\"`.
- `display_args(args: &[String]) -> String` — joins the args with single spaces,
  quoting each one via `quote_display_arg`.

Both are used at every place under `src/ui` that previously joined args with a
bare space for display: the approval previews in `automations_manager`,
`command_screen`, `config_manager`, `engine_manager`, `install_manager`,
`onboarding`, `runtime_manager`, `serve_wizard` and `update_manager`; the job
console popup title in `job_console`; and the instance-card "args:" line in
`tabs/instances`. Unit tests cover the plain / empty / whitespace / quote /
shell-metacharacter cases and the join behaviour.

## Files changed
- `crates/rocm-dash-tui/src/ui/exec.rs` — added `quote_display_arg`,
  `display_args` (plus the `AMBIGUOUS_CHARS` const) and unit tests for both.
- `crates/rocm-dash-tui/src/ui/automations_manager.rs` — approval preview uses
  `display_args(&args)`; import updated.
- `crates/rocm-dash-tui/src/ui/command_screen.rs` — same.
- `crates/rocm-dash-tui/src/ui/config_manager.rs` — same.
- `crates/rocm-dash-tui/src/ui/engine_manager.rs` — same.
- `crates/rocm-dash-tui/src/ui/install_manager.rs` — same.
- `crates/rocm-dash-tui/src/ui/onboarding.rs` — same.
- `crates/rocm-dash-tui/src/ui/runtime_manager.rs` — same.
- `crates/rocm-dash-tui/src/ui/serve_wizard.rs` — same.
- `crates/rocm-dash-tui/src/ui/update_manager.rs` — same (`display_args(&action.args())`).
- `crates/rocm-dash-tui/src/ui/job_console.rs` — popup title uses
  `display_args(&job.args)`; import added.
- `crates/rocm-dash-tui/src/ui/tabs/instances.rs` — instance-card "args:" line
  renders the first four launch args through `display_args`; import added.

## Tests run
- `cargo test -p rocm-dash-tui` — passed (812 lib + 20 characterization +
  5 journeys + 5 job-bridge integration tests, 0 failed, 4 ignored).
- `cargo clippy -p rocm-dash-tui --all-targets -- -D warnings` — passed.
- `cargo fmt --all --check` — passed.

## Assumptions
- `src/skills.rs` (`Step::describe` also does `args.join(" ")`) was left
  untouched: the task scoped the change to `crates/rocm-dash-tui/src/ui`.
- `src/ui/services_manager.rs` builds its approval preview with
  `format!("{} services {} {} --yes", ...)` rather than joining an args slice,
  so it was not converted to `display_args`.
- `src/ui/launcher.rs:592` still uses `["generate", "an", "image"].join(" ")`,
  but that is a test search needle, not a command-line display.
- The job-console title keeps `job.cmd` unquoted/untrimmed as before; only the
  args segment changed.
