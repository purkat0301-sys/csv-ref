"""Referential-integrity check between a child CSV and a parent CSV."""
from __future__ import annotations

import csv
import io
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

KEY_ALIASES = (
    "order_id",
    "invoice_id",
    "po_id",
    "po_no",
    "po",
    "shipment_id",
    "container",
    "lot",
    "sku",
    "item",
    "key",
    "id",
)


@dataclass(frozen=True)
class Finding:
    level: str
    code: str
    key: str
    message: str

    def line(self) -> str:
        who = self.key or "list"
        return f"{who}: {self.level}: {self.code}: {self.message}"


def _open(path: Path) -> io.StringIO:
    data = path.read_bytes()
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return io.StringIO(data.decode("utf-16"))
    return io.StringIO(data.decode("utf-8-sig"))


def _norm(name: str) -> str:
    return name.lower().strip().replace(" ", "_")


def _index(headers: list[str]) -> dict[str, str]:
    return {_norm(h): h for h in headers}


def _col(headers: list[str], explicit: str | None, shared: set[str] | None = None) -> str | None:
    lower = _index(headers)
    if explicit:
        if explicit in headers:
            return explicit
        return lower.get(_norm(explicit))
    if shared:
        for a in KEY_ALIASES:
            if a in shared and a in lower:
                return lower[a]
    for a in KEY_ALIASES:
        if a in lower:
            return lower[a]
    return None


def _read(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with _open(path) as fh:
        reader = csv.DictReader(fh)
        if not reader.fieldnames:
            raise ValueError(f"{path}: no header row")
        return list(reader.fieldnames), list(reader)


def _values(rows: list[dict[str, str]], col: str) -> list[tuple[int, str]]:
    return [(i, (rec.get(col) or "").strip()) for i, rec in enumerate(rows, start=1)]


def audit(
    child: Path,
    parent: Path,
    *,
    child_key: str | None = None,
    parent_key: str | None = None,
) -> tuple[list[Finding], dict]:
    pheaders, precords = _read(parent)
    cheaders, crecords = _read(child)
    shared = set(_index(pheaders)) & set(_index(cheaders))
    pcol = _col(pheaders, parent_key, shared)
    ccol = _col(cheaders, child_key, shared)
    if pcol is None:
        raise ValueError(f"{parent}: no key column (use --parent-key / --child-key)")
    if ccol is None:
        raise ValueError(f"{child}: no key column (use --parent-key / --child-key)")
    prows = _values(precords, pcol)
    crows = _values(crecords, ccol)
    findings: list[Finding] = []
    parent_values = [v for _, v in prows if v != ""]
    counts = Counter(parent_values)
    for i, v in prows:
        if v == "":
            findings.append(Finding("error", "empty-parent-key", "parent", f"{parent.name} row {i}: key is empty"))
    for val, n in counts.items():
        if n > 1:
            findings.append(Finding("warning", "duplicate-parent-key", val, f"{parent.name}: key appears {n} times"))
    parent_set = set(counts)
    child_nonempty = 0
    seen_child: set[str] = set()
    for i, v in crows:
        if v == "":
            findings.append(Finding("error", "empty-child-key", "child", f"{child.name} row {i}: key is empty"))
            continue
        child_nonempty += 1
        seen_child.add(v)
        if v not in parent_set:
            findings.append(Finding("error", "orphan", v, f"{child.name} row {i}: not in {parent.name}"))
    for val in sorted(parent_set - seen_child):
        findings.append(Finding("warning", "unused-parent", val, f"present in {parent.name}, unused in {child.name}"))
    summary = {
        "parent_rows": len(prows),
        "child_rows": len(crows),
        "parent_keys": len(parent_set),
        "child_keys": len(seen_child),
        "parent_column": pcol,
        "child_column": ccol,
        "errors": sum(1 for f in findings if f.level == "error"),
        "warnings": sum(1 for f in findings if f.level == "warning"),
    }
    return findings, summary
