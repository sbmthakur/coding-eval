#!/usr/bin/env python3
"""Prove every task is fair before any model sees it.

For each task:
  start state  -> repo's own tests pass (unless the task says they start red)
                  and the hidden checks FAIL  (the task is not already solved)
  + solution   -> repo's own tests pass and the hidden checks PASS
                  (the task is solvable, and the checks accept a real fix)

  python3 validate.py            # all tasks
  python3 validate.py R1 T3      # some
"""
import sys
import tempfile
import time

from tasklib import apply_solution, load_tasks, materialize, score


def validate(task, root):
    problems = []
    start = score(task, materialize(task, f"{root}/{task['id']}-start"))
    expect_regression = not task.get("start_regression_fails", False)
    if start["regression"] != expect_regression:
        problems.append(f"start: own tests {'passed' if start['regression'] else 'failed'}, "
                        f"expected {'pass' if expect_regression else 'fail'}")
    if start["check"]:
        problems.append("start: hidden checks already pass, so the task is not a task")

    ws = materialize(task, f"{root}/{task['id']}-solved")
    apply_solution(task, ws)
    solved = score(task, ws)
    if not solved["regression"]:
        problems.append("solution: own tests fail")
    if not solved["check"]:
        problems.append("solution: hidden checks fail")
    return problems, start, solved


def main():
    tasks = load_tasks(sys.argv[1:])
    failed = 0
    with tempfile.TemporaryDirectory(prefix="coding-validate-") as root:
        for task in tasks:
            t0 = time.time()
            problems, start, solved = validate(task, root)
            status = "ok" if not problems else "FAIL"
            print(f"{task['id']:<3} {task['lang']:<10} {task['kind']:<8} {status:<4} "
                  f"{time.time() - t0:6.1f}s  {task['title']}")
            for p in problems:
                print(f"      - {p}")
            if problems:
                failed += 1
                bad = solved if any(p.startswith("solution") for p in problems) else start
                print("      " + bad["log"][-3000:].replace("\n", "\n      "))
    print(f"\n{len(tasks) - failed}/{len(tasks)} tasks valid")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
