# Solution

## Status
done

## What was wrong / what was added
The ROCm dash TUI built display-only command lines by naively joining the
spawn argument vector with a bare space (`args.join(" ")`), so an argument
containing a space (e.g. `--prefix "/mnt/my folder"`) was rendered as if it were
multiple arguments. The spawned process already received the args as a
`Vec<String>`; only the approval-dialog previews and job-console titles were
wrong.

Added `quote_display_arg` / `display_args` helpers in
`crates/rocm-dash-tui/src/ui/exec.rs` that quote values containing whitespace or
shell metacharacters (`"`, `[ ] ( ) & ; |`, or empty) with escaped inner quotes,
and join args with single spaces using those quotes. All display join sites in
`crates/rocm-dash-tui/src/ui` now go through `display_args`.

## Files changed
- `crates/rocm-dash-tui/src/ui/exec.rs` — added `pub fn quote_display_arg`,
  `pub fn display_args`, plus unit tests.
- `crates/rocm-dash-tui/src/ui/job_console.rs` — job-console title now uses
  `display_args(&job.args)`.
- `crates/rocm-dash-tui/src/ui/command_screen.rs` — approval preview now uses
  `display_args(&args)`.
- `crates/rocm-dash-tui/src/ui/serve_wizard.rs` — staged cmdline now uses
  `display_args(&args)`.
- `crates/rocm-dash-tui/src/ui/update_manager.rs` — staged cmdline now uses
  `display_args(&action.args())`.
- `crates/rocm-dash-tui/src/ui/engine_manager.rs` — staged cmdline now uses
  `display_args(&args)`.
- `crates/rocm-dash-tui/src/ui/install_manager.rs` — staged cmdline now uses
  `display_args(&args)`.
- `crates/rocm-dash-tui/src/ui/runtime_manager.rs` — staged cmdline now uses
  `display_args(&args)`.
- `crates/rocm-dash-tui/src/ui/onboarding.rs` — staged cmdline now uses
  `display_args(&args)`.
- `crates/rocm-dash-tui/src/ui/automations_manager.rs` — staged cmdline now uses
  `display_args(&args)`.
- `crates/rocm-dash-tui/src/ui/config_manager.rs` — staged cmdline now uses
  `display_args(&args)`.
- `crates/rocm-dash-tui/src/ui/tabs/instances.rs` — compact "args:" line now uses
  `display_args`.

## Tests run
- `cargo test -p rocm-dash-tui` — passed (814 unit tests + integration suites;
  all green, 0 failed).

## Assumptions
- `crates/rocm-dash-tui/src/skills.rs` also joins args for display, but it lives
  outside the stated scope (`src/ui`), so it was left untouched.
