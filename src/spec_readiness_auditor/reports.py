"""Render audit results as Markdown or JSON."""

from __future__ import annotations

import json
from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import Any

from .models import AuditResult


def result_to_json(result: AuditResult) -> str:
    return json.dumps(_primitive(result), indent=2, sort_keys=True)


def result_to_markdown(result: AuditResult) -> str:
    lines = [
        "# libp2p SpecReadiness Audit Report",
        "",
        f"- Root: `{result.root}`",
        f"- Documents: {len(result.documents)}",
        f"- Errors: {result.error_count}",
        f"- Warnings: {result.warning_count}",
        f"- Info: {result.info_count}",
        "",
        "## Documents",
        "",
        "| Score | Status | File | Findings |",
        "| ---: | --- | --- | ---: |",
    ]
    for document in result.documents:
        status = document.status or "unknown"
        lines.append(
            f"| {document.score} | {status} | `{document.path}` | {len(document.findings)} |"
        )

    lines.extend(["", "## Findings", ""])
    if not result.findings:
        lines.append("No findings.")
    for finding in result.findings:
        location = f"{finding.path}:{finding.line}" if finding.line else finding.path
        lines.extend(
            [
                f"### {finding.severity.value.upper()} {finding.rule_id}",
                "",
                f"- Location: `{location}`",
                f"- Message: {finding.message}",
                f"- Evidence: {finding.evidence}",
                f"- Recommendation: {finding.recommendation}",
                "",
            ]
        )
    return "\n".join(lines).rstrip() + "\n"


def write_output(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _primitive(value: Any) -> Any:
    if isinstance(value, Path):
        return str(value)
    if is_dataclass(value):
        return {key: _primitive(inner) for key, inner in asdict(value).items()}
    if isinstance(value, list):
        return [_primitive(item) for item in value]
    if isinstance(value, dict):
        return {key: _primitive(item) for key, item in value.items()}
    return value
