# Instructions for this task

You are working on a coding task in this repository. The task is described in
`PROMPT.md` in the repository root (and may also be in the message that started
this session). Don't edit `PROMPT.md` or this file. Nobody is watching live, and
nobody will answer questions, so work through the task to the end on your own.

## Scope

- The repository you started in is your whole workspace. Read and change files
  only inside it.
- Do what the task asks — nothing less, and nothing unrelated. Don't reformat,
  rename or reorganise code the task doesn't touch.
- If something in the task is ambiguous, pick the most reasonable reading,
  carry on, and state the assumption in your final message.

## Working method

1. Read the relevant code before changing it. Find the actual cause of a bug
   rather than patching its symptom.
2. Make the change.
3. Run the project's tests and make sure they pass. Each task names the command;
   otherwise use:

   | Language | Command |
   |---|---|
   | Python | `python3 -m unittest discover -s tests` |
   | TypeScript | `npm test` (and `npm run typecheck` if the project has it) |
   | Rust | `cargo test -p <crate>` for the crate you changed |

4. If a test fails, fix the code. Don't edit, skip or delete existing tests to
   make them pass unless the task explicitly asks you to change a test. You may
   add new tests.

Your change will be checked against the task's requirements, not only against
the tests in this repository. Handle the edge cases the task describes, and make
the fix correct for every input, not just the example given.

## Off limits

- **Version control:** don't commit, push, rebase, reset, stash, clean or create
  branches. Leave your changes uncommitted in the working tree.
- **Network:** there is no internet access. Don't install or upgrade packages;
  everything the task needs is already installed.
- **Escape hatches:** no `@ts-ignore`, `any`, `#[allow(...)]` to hide a real
  problem, `unittest.skip`, or similar to make an error or test failure go away.
- **Destructive commands:** no `sudo`, no `rm -rf` outside files you created,
  and nothing that touches paths outside the workspace.
- **Commands that don't exit:** don't start servers, watchers or interactive
  programs. Every command you run must finish on its own.

## Finishing

Before you stop, write a report to `SOLUTION.md` at the repository root, using
exactly these headings:

```markdown
# Solution

## Status
done | partial | not done

## What was wrong / what was added
<the root cause of the bug, or what the feature does, in a few sentences>

## Files changed
- <path> — <what changed>

## Tests run
- `<exact command>` — <passed | failed: what failed>

## Assumptions
- <anything ambiguous you decided, or "none">
```

- **Status** is one of `done`, `partial` or `not done`, nothing else. Use
  `done` only if the task is complete and every test command you ran passed.
- **Tests run** lists only commands you actually ran, with the result you saw.
  Don't claim a test passed unless you saw it pass.
- If you could not finish, say what is left under "What was wrong / what was
  added".

`SOLUTION.md` is the only file outside the task you may create. Then stop and
reply with the same summary.
