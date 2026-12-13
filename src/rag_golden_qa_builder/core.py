"""Schema-validated builder and linter for golden QA datasets."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class GoldenIssue:
    line: int
    message: str
    field: str = ""

    def to_dict(self):
        return {"line": self.line, "field": self.field, "message": self.message}


@dataclass(frozen=True, slots=True)
class GoldenReport:
    valid: bool
    count: int
    issues: tuple[GoldenIssue, ...]

    def to_dict(self):
        return {
            "valid": self.valid,
            "count": self.count,
            "issues": [i.to_dict() for i in self.issues],
        }


def validate_record(record, seen_ids):
    issues = []
    if not isinstance(record, dict):
        return [GoldenIssue(0, "record must be an object")]
    rid = record.get("id")
    if not rid or not isinstance(rid, str):
        issues.append(GoldenIssue(0, "id is required and must be a string", "id"))
    elif rid in seen_ids:
        issues.append(GoldenIssue(0, f"duplicate id: {rid}", "id"))
    else:
        seen_ids.add(rid)
    for field in ("question", "answer"):
        value = record.get(field)
        if not isinstance(value, str) or not value.strip():
            issues.append(GoldenIssue(0, f"{field} is required", field))
    doc_ids = record.get("doc_ids")
    if not isinstance(doc_ids, list) or not doc_ids:
        issues.append(GoldenIssue(0, "doc_ids must be a non-empty list", "doc_ids"))
    elif not all(isinstance(x, str) and x.strip() for x in doc_ids):
        issues.append(GoldenIssue(0, "doc_ids entries must be non-empty strings", "doc_ids"))
    version = record.get("dataset_version")
    if version is not None and not isinstance(version, str):
        issues.append(GoldenIssue(0, "dataset_version must be a string", "dataset_version"))
    return issues


def validate_lines(lines):
    issues = []
    seen = set()
    count = 0
    for lineno, raw in enumerate(lines, 1):
        if not raw.strip():
            continue
        count += 1
        try:
            record = json.loads(raw)
        except json.JSONDecodeError as exc:
            issues.append(GoldenIssue(lineno, f"invalid JSON: {exc.msg}", ""))
            continue
        for issue in validate_record(record, seen):
            issues.append(GoldenIssue(lineno, issue.message, issue.field))
    return GoldenReport(valid=not issues, count=count, issues=tuple(issues))


def load_and_validate(path):
    return validate_lines(Path(path).read_text(encoding="utf-8").splitlines())


def build_dataset(records, output_path=None, dataset_version="1"):
    seen = set()
    issues = []
    normalized = []
    for index, record in enumerate(records, 1):
        issues.extend(GoldenIssue(index, i.message, i.field) for i in validate_record(record, seen))
        item = {
            "id": str(record.get("id", "")),
            "question": str(record.get("question", "")).strip(),
            "answer": str(record.get("answer", "")).strip(),
            "doc_ids": [str(x) for x in record.get("doc_ids", [])],
            "dataset_version": str(record.get("dataset_version", dataset_version)),
        }
        normalized.append(item)
    if issues:
        raise ValueError("invalid golden records: " + "; ".join(i.message for i in issues[:5]))
    text = "\n".join(json.dumps(item) for item in normalized) + "\n"
    if output_path:
        Path(output_path).write_text(text, encoding="utf-8")
    return normalized
