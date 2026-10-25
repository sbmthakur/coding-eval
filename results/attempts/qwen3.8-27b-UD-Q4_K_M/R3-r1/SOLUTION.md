# Solution

## Status
done

## What was wrong / what was added
Approval-dialog previews and job-console titles built the command line with a
bare `args.join(" ")`, so an argument containing a space (e.g.
`--prefix "/mnt/my folder"`) rendered as if it were two arguments,
misrepresenting what would actually run. The spawned process already receives
the args as a `Vec<String>`, so this was display-only.

Two functions were added to `crates/rocm-dash-tui/src/ui/exec.rs`:
- `quote_display_arg(&str) -> String` — wraps a value in double quotes when it
  is empty or contains whitespace, `"`, or any of `[ ] ( ) & ; |`, escaping
  inner `"` as `\"`; otherwise returns it unchanged.
- `display_args(&[String]) -> String` — joins the args with single spaces,
  quoting each via `quote_display_arg`.

Every display site in `crates/rocm-dash-tui/src/ui` that joined args with a
bare space was switched to `display_args`.

## Files changed
- `crates/rocm-dash-tui/src/ui/exec.rs` — added `quote_display_arg` and
  `display_args`, plus unit tests for both.
- `crates/rocm-dash-tui/src/ui/update_manager.rs` — approval preview uses
  `display_args(&action.args())`.
- `crates/rocm-dash-tui/src/ui/install_manager.rs` — approval preview uses
  `display_args(&args)`.
- `crates/rocm-dash-tui/src/ui/serve_wizard.rs` — approval preview uses
  `display_args(&args)`.
- `crates/rocm-dash-tui/src/ui/engine_manager.rs` — approval preview uses
  `display_args(&args)`.
- `crates/rocm-dash-tui/src/ui/runtime_manager.rs` — approval preview uses
  `display_args(&args)`.
- `crates/rocm-dash-tui/src/ui/config_manager.rs` — approval preview uses
  `display_args(&args)`.
- `crates/rocm-dash-tui/src/ui/command_screen.rs` — approval preview uses
  `display_args(&args)`.
- `crates/rocm-dash-tui/src/ui/onboarding.rs` — approval preview uses
  `display_args(&args)`.
- `crates/rocm-dash-tui/src/ui/automations_manager.rs` — approval preview uses
  `display_args(&args)`.
- `crates/rocm-dash-tui/src/ui/job_console.rs` — console title uses
  `display_args(&job.args)`; added import.
- `crates/rocm-dash-tui/src/ui/tabs/instances.rs` — instance detail `args:`
  line uses `display_args` over the first four `launch_args`; added import.

## Tests run
- `cargo test -p rocm-dash-tui` — passed (814 lib + 20 + 5 + 5 integration;
  0 failed). Includes 7 new tests in `ui::exec::tests` covering plain values,
  empty, whitespace, each shell metachar, inner-quote escaping, and
  `display_args` joining/empty.

## Assumptions
- `launcher.rs:592` (`["generate", "an", "image"].join(" ")`) was left
  untouched: it builds a literal search needle inside a test, not a command
  line, so it is not an arg-joining display site.
- The instances detail line still shows only the first four `launch_args`
  (existing `take(4)` behavior); only the joining/quoting changed.
