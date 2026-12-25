# Solution

## Status
done

## What was wrong / what was added
`src/ui` approval previews joined spawned-argv with a bare space (`args.join(" ")`), so arguments containing spaces or special characters were ambiguous in the UI even though the spawned process receives the raw `Vec<String>` argv unchanged. Added two display-only helpers in `crates/rocm-dash-tui/src/ui/exec.rs`:

- `pub fn quote_display_arg(value: &str) -> String` — wraps a value in double quotes if it is empty or contains whitespace or any of `"`, `[`, `]`, `(`, `)`, `&`, `;`, `|`; escapes inner `"` as `\"`; otherwise returns it unchanged.
- `pub fn display_args(args: &[String]) -> String` — joins the args with single spaces, each passed through `quote_display_arg`.

Six unit tests were added to `exec.rs`'s existing `mod tests` (plain values stay bare, empty quotes, whitespace + inner-quote escaping, each special shell char quoted, per-arg quoting in `display_args`, empty slice).

## Files changed
- `crates/rocm-dash-tui/src/ui/exec.rs` — added the two pub functions + 6 unit tests (lines ~25-96).
- `crates/rocm-dash-tui/src/ui/update_manager.rs` — import + `display_args(&action.args())` at line 171.
- `crates/rocm-dash-tui/src/ui/serve_wizard.rs` — import + `display_args(&args)` at line 349.
- `crates/rocm-dash-tui/src/ui/runtime_manager.rs` — import + `display_args(&args)` at line 297.
- `crates/rocm-dash-tui/src/ui/onboarding.rs` — import + `display_args(&args)` at line 487.
- `crates/rocm-dash-tui/src/ui/job_console.rs` — import + `display_args(&job.args)` in the console title at line 96.
- `crates/rocm-dash-tui/src/ui/install_manager.rs` — import + `display_args(&args)` at line 285.
- `crates/rocm-dash-tui/src/ui/engine_manager.rs` — import + `display_args(&args)` at line 179.
- `crates/rocm-dash-tui/src/ui/config_manager.rs` — import + `display_args(&args)` at line 165.
- `crates/rocm-dash-tui/src/ui/command_screen.rs` — import + `display_args(&args)` at line 134.
- `crates/rocm-dash-tui/src/ui/automations_manager.rs` — import + `display_args(&args)` at line 177.
- `crates/rocm-dash-tui/src/ui/tabs/instances.rs` — import + `display_args(...)` over the first 4 `launch_args` at lines 493-505.

Untouched as decided: `launcher.rs:592` (test needle, not an args display) and `src/skills.rs:55` (outside `src/ui`).

## Tests run
- `cargo test -p rocm-dash-tui` — 817 lib tests: 813 passed, 0 failed, 4 ignored; integration suites 20/5/5 all passed.
- `cargo build -p rocm-dash-tui` — clean, no warnings.
- `cargo test -p rocm-dash-tui --lib display_args` — 2 passed; `--lib quote_display_arg` — 4 passed.

## Assumptions
- `display_args` takes `&[String]` so every call site can pass `&args`/`&action.args()`/`&job.args` directly; all 11 sites were verified to own a `Vec<String>` (or `Vec<String>`-derived slice via `.cloned().collect()`), which compiled without type errors.
- `tabs/instances.rs` `inst.launch_args` is `Vec<String>`; the `.take(4).cloned().collect::<Vec<_>>()` adapter was preserved (now feeding `display_args`).
