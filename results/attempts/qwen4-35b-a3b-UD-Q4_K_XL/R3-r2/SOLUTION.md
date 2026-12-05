# Solution

## Status
done

## What was wrong / what was added
Approval-dialog previews and job-console titles (and other display surfaces) built the
command line with `args.join(" ")`, so an argument containing a space (e.g.
`--prefix "/mnt/my folder"`) rendered as if it were two arguments, misrepresenting what
would run. This was display only — spawned processes already received the raw
`Vec<String>` — but the previews were misleading.

Added `quote_display_arg` (wraps a value in double quotes, escaping inner `"` as `\"`,
when it is empty or contains whitespace, `"`, or any of `[ ] ( ) & ; |`; otherwise
returns it unchanged) and `display_args` (quotes each arg and joins with single spaces)
in `crates/rocm-dash-tui/src/ui/exec.rs`, and switched every display site under
`crates/rocm-dash-tui/src/ui` that joined args with a bare space over to `display_args`.
New unit tests cover plain pass-through, quoting of empty/whitespace/special values,
quote escaping, and `display_args` joining (including the empty slice and empty-arg
edge cases).

## Files changed
- `crates/rocm-dash-tui/src/ui/exec.rs` — added `pub fn quote_display_arg` and
  `pub fn display_args` plus three unit tests.
- `crates/rocm-dash-tui/src/ui/automations_manager.rs` — approval preview uses
  `display_args(&args)`.
- `crates/rocm-dash-tui/src/ui/command_screen.rs` — approval preview uses
  `display_args(&args)`.
- `crates/rocm-dash-tui/src/ui/config_manager.rs` — approval preview uses
  `display_args(&args)`.
- `crates/rocm-dash-tui/src/ui/engine_manager.rs` — approval preview uses
  `display_args(&args)`.
- `crates/rocm-dash-tui/src/ui/install_manager.rs` — approval preview uses
  `display_args(&args)`.
- `crates/rocm-dash-tui/src/ui/job_console.rs` — job-console title uses
  `display_args(&job.args)`.
- `crates/rocm-dash-tui/src/ui/onboarding.rs` — approval preview uses
  `display_args(&args)`.
- `crates/rocm-dash-tui/src/ui/runtime_manager.rs` — approval preview uses
  `display_args(&args)`.
- `crates/rocm-dash-tui/src/ui/serve_wizard.rs` — approval preview uses
  `display_args(&args)`.
- `crates/rocm-dash-tui/src/ui/tabs/instances.rs` — instance-card "args:" line renders
  the first four launch args via `display_args` instead of a bare join.
- `crates/rocm-dash-tui/src/ui/update_manager.rs` — approval preview uses
  `display_args(&action.args())`.

## Tests run
- `cargo test -p rocm-dash-tui` — passed (810 unit tests incl. 3 new `ui::exec` tests,
  20 characterization, 5 journeys, 5 job-bridge tests; 0 failed).
- `cargo clippy -p rocm-dash-tui --all-targets` — passed (0 warnings).
- `cargo fmt -p rocm-dash-tui -- --check` — passed (no diffs).

## Assumptions
- "Every place ... that currently joins args with a bare space for display" includes the
  Instances tab's compact "args:" line (`src/ui/tabs/instances.rs`), which joined the
  first four launch args for display; it now uses `display_args` with the existing
  take(4)/"(none)"/truncation behavior preserved. The `["generate", "an", "image"].join(" ")`
  in a `launcher.rs` test builds a search needle from literal words, not command args, so
  it was left unchanged.
- Whitespace triggering quotes means any `char::is_whitespace` character (space, tab,
  newline, etc.), not just the space character.
