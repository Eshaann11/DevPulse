from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from devpulse.scanner import scan_project


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="devpulse",
        description="Inspect a project directory and report lightweight maintenance signals.",
    )
    parser.add_argument("path", nargs="?", default=".", help="Project directory to scan (default: .)")
    parser.add_argument("--format", choices=("text", "json"), default="text", help="Output format")
    parser.add_argument(
        "--max-file-size-mb", type=float, default=10,
        help="Flag files larger than this many MiB (default: 10)",
    )
    return parser


def render_text(report) -> str:
    lines = [
        "DevPulse — project health report",
        f"Path: {report.path}",
        f"Score: {report.score}/100  |  Grade: {report.grade}",
        "",
        "Checks",
    ]
    for check in report.checks:
        status = "PASS" if check.passed else "WARN"
        lines.append(f"  {status:<4}  {check.name}: {check.detail}")
    lines.extend(["", "Repository hygiene"])
    if report.hygiene_findings:
        lines.extend(f"  WARN  {finding}" for finding in report.hygiene_findings)
    else:
        lines.append("  No obvious hygiene flags detected.")
    if report.large_files:
        lines.extend(["", "Large files"])
        lines.extend(f"  {entry['path']} ({entry['size_mb']} MiB)" for entry in report.large_files)
    recommendations = [check.recommendation for check in report.checks if not check.passed and check.recommendation]
    if recommendations:
        lines.extend(["", "Recommendations"])
        lines.extend(f"  • {item}" for item in recommendations)
    lines.extend(["", "Note: This heuristic is informational, not a security audit."])
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        report = scan_project(Path(args.path), args.max_file_size_mb)
    except (OSError, ValueError) as exc:
        print(f"devpulse: error: {exc}", file=sys.stderr)
        return 2
    if args.format == "json":
        print(json.dumps(report.to_dict(), indent=2))
    else:
        print(render_text(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
