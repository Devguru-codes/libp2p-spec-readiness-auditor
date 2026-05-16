"""Shared data structures for audit results."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path


class Severity(str, Enum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass(frozen=True)
class Finding:
    rule_id: str
    severity: Severity
    path: str
    message: str
    evidence: str
    recommendation: str
    line: int | None = None


@dataclass(frozen=True)
class DocumentAudit:
    path: Path
    score: int
    status: str | None
    findings: list[Finding] = field(default_factory=list)


@dataclass(frozen=True)
class AuditResult:
    root: Path
    documents: list[DocumentAudit]

    @property
    def findings(self) -> list[Finding]:
        return [finding for document in self.documents for finding in document.findings]

    @property
    def error_count(self) -> int:
        return sum(1 for finding in self.findings if finding.severity is Severity.ERROR)

    @property
    def warning_count(self) -> int:
        return sum(1 for finding in self.findings if finding.severity is Severity.WARNING)

    @property
    def info_count(self) -> int:
        return sum(1 for finding in self.findings if finding.severity is Severity.INFO)
