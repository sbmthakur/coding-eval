# Solution

## Status
done

## What was wrong / what was added
Approval-dialog previews (and the job-console title, and the instances-card
args summary) built command lines with `args.join(" ")`, so an argument
containing a space — e.g. `--prefix "/mnt/my folder"` — rendered as two
arguments. Added display-only helpers to `crates/rocm-dash-tui/src/ui/exec.rs`:
`quote_display_arg(&str) -> String` (wraps a value in double quotes when it is
empty or contains whitespace, `"`, or any of `[ ] ( ) & ; |`, escaping inner
`"` as `\"`; otherwise returns it unchanged) and `display_args(&[String]) -> String`
(joins quoted args with single spaces). Every `join(" ")` over args in
`crates/rocm-dash-tui/src/ui` now uses `display_args`. The spawned process
still receives `Vec<String>` unchanged; nothing about the spawned command
changed.

## Files changed
- `crates/rocm-dash-tui/src/ui/exec.rs` — added `quote_display_arg` and `display_args` (with unit tests)
- `crates/rocm-dash-tui/src/ui/automations_manager.rs` — approval preview via `display_args`
- `crates/rocm-dash-tui/src/ui/command_screen.rs` — approval preview via `display_args`
- `crates/rocm-dash-tui/src/ui/config_manager.rs` — approval preview via `display_args`
- `crates/rocm-dash-tui/src/ui/engine_manager.rs` — approval preview via `display_args`
- `crates/rocm-dash-tui/src/ui/install_manager.rs` — approval preview via `display_args`
- `crates/rocm-dash-tui/src/ui/job_console.rs` — job-console title via `display_args`
- `crates/rocm-dash-tui/src/ui/onboarding.rs` — approval preview via `display_args`
- `crates/rocm-dash-tui/src/ui/runtime_manager.rs` — approval preview via `display_args`
- `crates/rocm-dash-tui/src/ui/serve_wizard.rs` — approval cmdline via `display_args`
- `crates/rocm-dash-tui/src/ui/tabs/instances.rs` — instances-card args summary via `display_args`
- `crates/rocm-dash-tui/src/ui/update_manager.rs` — approval preview via `display_args`

## Tests run
- `cargo test -p rocm-dash-tui` — passed (811 unit tests incl. 4 new ones, plus integration suites: 20 + 5 + 5, 0 failed)

## Assumptions
- `launcher.rs`'s `join(" ")` on a literal `["generate", "an", "image"]` needle is not an
  args display, so it was left unchanged (same for the `skills.rs` join outside `ui/`,
  which is outside the requested scope).
- The command/exe label is intentionally not quoted by the helpers — only args are.
