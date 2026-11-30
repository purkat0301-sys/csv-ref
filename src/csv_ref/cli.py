"""Command line for csv-ref."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .check import audit


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="csv-ref",
        description="Check that every foreign key in a child CSV exists in a parent CSV.",
    )
    p.add_argument("--version", action="version", version=f"csv-ref {__version__}")
    p.add_argument("child", help="child CSV (the file with the foreign key)")
    p.add_argument("--parent", required=True, help="parent CSV (the file that should hold every key)")
    p.add_argument("--key", help="key column name shared by both files")
    p.add_argument("--child-key", help="child column (overrides --key)")
    p.add_argument("--parent-key", help="parent column (overrides --key)")
    p.add_argument("--strict", action="store_true", help="exit 1 on warnings as well as errors")
    p.add_argument("--format", choices=("text", "json"), default="text")
    a = p.parse_args(argv)
    child_key = a.child_key or a.key
    parent_key = a.parent_key or a.key
    try:
        findings, summary = audit(Path(a.child), Path(a.parent), child_key=child_key, parent_key=parent_key)
    except (OSError, ValueError, UnicodeDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if a.format == "json":
        json.dump({"summary": summary, "findings": [f.__dict__ for f in findings]}, sys.stdout, indent=2)
        sys.stdout.write("\n")
    else:
        print(
            f"{summary['child_rows']} child row(s), {summary['parent_rows']} parent row(s): "
            f"{summary['errors']} error(s), {summary['warnings']} warning(s)"
        )
        for f in findings:
            print(f"  {f.line()}")
    errors = any(f.level == "error" for f in findings)
    warnings = any(f.level == "warning" for f in findings)
    if errors or (a.strict and warnings):
        return 1
    return 0
