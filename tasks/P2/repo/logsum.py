#!/usr/bin/env python3
"""Summarise a service log.

Each line looks like:

    2026-08-01T10:00:00Z ERROR billing  payment provider timed out

i.e. an ISO-8601 UTC timestamp, a level, a service name, then free text.
Blank lines and lines starting with '#' are ignored. Lines that don't parse
are counted as malformed and otherwise skipped.
"""
import argparse
import sys
from collections import Counter
from datetime import datetime

LEVELS = ("DEBUG", "INFO", "WARN", "ERROR")


def parse_line(line):
    """Return (timestamp, level, service, message) or None if malformed."""
    parts = line.split(None, 3)
    if len(parts) < 3:
        return None
    ts_text, level, service = parts[0], parts[1].upper(), parts[2]
    message = parts[3].strip() if len(parts) == 4 else ""
    if level not in LEVELS:
        return None
    try:
        ts = datetime.strptime(ts_text, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return None
    return ts, level, service, message


def summarise(lines, min_level="DEBUG"):
    threshold = LEVELS.index(min_level)
    levels = Counter()
    services = Counter()
    malformed = 0
    first = last = None
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parsed = parse_line(line)
        if parsed is None:
            malformed += 1
            continue
        ts, level, service, _ = parsed
        if LEVELS.index(level) < threshold:
            continue
        levels[level] += 1
        services[service] += 1
        first = ts if first is None or ts < first else first
        last = ts if last is None or ts > last else last
    return {
        "levels": levels,
        "services": services,
        "malformed": malformed,
        "first": first,
        "last": last,
    }


def render_text(summary, top):
    out = []
    total = sum(summary["levels"].values())
    out.append(f"entries: {total}")
    if summary["first"] is not None:
        out.append(f"span: {summary['first']:%Y-%m-%dT%H:%M:%SZ} .. {summary['last']:%Y-%m-%dT%H:%M:%SZ}")
    out.append("levels:")
    for level in LEVELS:
        if summary["levels"][level]:
            out.append(f"  {level:<5} {summary['levels'][level]}")
    out.append(f"top services:")
    for service, count in summary["services"].most_common(top):
        out.append(f"  {service:<12} {count}")
    if summary["malformed"]:
        out.append(f"malformed lines: {summary['malformed']}")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("logfile", nargs="?", help="log file (default: stdin)")
    ap.add_argument("--min-level", default="DEBUG", choices=LEVELS)
    ap.add_argument("--top", type=int, default=5, help="services to list")
    args = ap.parse_args(argv)

    if args.logfile:
        with open(args.logfile) as f:
            summary = summarise(f, args.min_level)
    else:
        summary = summarise(sys.stdin, args.min_level)
    print(render_text(summary, args.top))
    return 0


if __name__ == "__main__":
    sys.exit(main())
