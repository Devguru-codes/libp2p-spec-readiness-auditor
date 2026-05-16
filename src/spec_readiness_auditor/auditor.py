"""Audit orchestration for files and repositories."""

from __future__ import annotations

from pathlib import Path

from .models import AuditResult, DocumentAudit, Severity
from .parser import parse_markdown
from .rules import evaluate_document


class Auditor:
    """Run readiness checks over one Markdown file or a repository tree."""

    def __init__(self, root: Path) -> None:
        self.root = root.resolve()

    def run(self) -> AuditResult:
        documents = []
        for path in self._markdown_files():
            parsed = parse_markdown(path)
            findings = evaluate_document(parsed, self.root if self.root.is_dir() else self.root.parent)
            documents.append(
                DocumentAudit(
                    path=path,
                    status=parsed.header_fields.get("status"),
                    score=_score(findings),
                    findings=findings,
                )
            )
        return AuditResult(root=self.root, documents=documents)

    def _markdown_files(self) -> list[Path]:
        if self.root.is_file():
            if self.root.suffix.lower() != ".md":
                raise ValueError("audit target file must be Markdown")
            return [self.root]
        if not self.root.exists():
            raise ValueError(f"audit target does not exist: {self.root}")
        ignored = {".git", "node_modules", ".venv", "venv", "dist", "build"}
        files = [
            path
            for path in self.root.rglob("*.md")
            if not any(part in ignored for part in path.parts)
        ]
        return sorted(files)


def _score(findings: list) -> int:
    score = 100
    for finding in findings:
        if finding.severity is Severity.ERROR:
            score -= 20
        elif finding.severity is Severity.WARNING:
            score -= 8
        else:
            score -= 3
    return max(0, score)
