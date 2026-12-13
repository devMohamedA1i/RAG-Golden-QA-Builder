"""CLI for rag-golden-qa-builder."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import build_dataset, load_and_validate


def build_parser():
    p = argparse.ArgumentParser(
        prog="rag-golden-qa-builder",
        description="Validate and build versioned golden QA JSONL datasets.",
    )
    sub = p.add_subparsers(dest="command", required=True)
    v = sub.add_parser("validate", help="validate a JSONL dataset")
    v.add_argument("file", type=Path)
    v.add_argument("--json", action="store_true")
    v.add_argument("--fail-on-issues", action="store_true")
    b = sub.add_parser("build", help="normalize records into a dataset file")
    b.add_argument("input", type=Path, help="JSON list or JSONL input")
    b.add_argument("--output", "-o", type=Path, required=True)
    b.add_argument("--dataset-version", default="1")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def _load_records(path):
    text = Path(path).read_text(encoding="utf-8")
    stripped = text.strip()
    if stripped.startswith("["):
        return json.loads(stripped)
    return [json.loads(line) for line in stripped.splitlines() if line.strip()]


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "validate":
            report = load_and_validate(args.file)
            if args.json:
                print(json.dumps(report.to_dict(), indent=2))
            else:
                print(f"valid={report.valid} count={report.count} issues={len(report.issues)}")
                for issue in report.issues:
                    print(f"line {issue.line}: {issue.field}: {issue.message}")
            return 1 if args.fail_on_issues and not report.valid else 0
        records = build_dataset(_load_records(args.input), args.output, args.dataset_version)
        print(f"wrote {len(records)} records to {args.output}")
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
