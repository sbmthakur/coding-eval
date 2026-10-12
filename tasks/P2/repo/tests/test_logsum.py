import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SAMPLE = os.path.join(HERE, "sample.log")


def run(*args, stdin=None):
    return subprocess.run(
        [sys.executable, os.path.join(ROOT, "logsum.py"), *args],
        input=stdin, capture_output=True, text=True, check=True,
    ).stdout


class TextOutputTest(unittest.TestCase):
    def test_full_summary(self):
        self.assertEqual(run(SAMPLE), (
            "entries: 7\n"
            "span: 2026-08-01T09:58:00Z .. 2026-08-01T10:07:30Z\n"
            "levels:\n"
            "  DEBUG 1\n"
            "  INFO  3\n"
            "  WARN  1\n"
            "  ERROR 2\n"
            "top services:\n"
            "  billing      4\n"
            "  auth         2\n"
            "  search       1\n"
            "malformed lines: 2\n"
        ))

    def test_min_level_and_top(self):
        out = run(SAMPLE, "--min-level", "WARN", "--top", "1")
        self.assertIn("entries: 3\n", out)
        self.assertIn("  billing      3\n", out)
        self.assertNotIn("auth", out)

    def test_reads_stdin(self):
        out = run(stdin="2026-08-01T10:00:00Z INFO api ok\n")
        self.assertTrue(out.startswith("entries: 1\n"))


if __name__ == "__main__":
    unittest.main()
