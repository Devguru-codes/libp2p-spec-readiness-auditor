"""Explainable readiness rules for libp2p-style Markdown specs."""

from __future__ import annotations

import re
from pathlib import Path

from .models import Finding, Severity
from .parser import MarkdownDocument

STATUS_VALUES = {
    "raw": "early idea before rough consensus",
    "draft": "pre-working-draft development",
    "working draft": "rough consensus and active technical direction",
    "candidate recommendation": "technically complete with implementation evidence",
    "recommendation": "interoperable and stable",
    "stagnant": "inactive or parked work",
}

REQUIRED_HEADER_FIELDS = {"status", "editors", "authors"}
SECURITY_HEADINGS = ["security", "privacy", "threat"]
WIRE_HEADINGS = ["wire", "message format", "encoding", "protobuf", "protocol id", "protocol ids"]
IMPLEMENTATION_HEADINGS = ["implementation", "implementations", "implementation status"]
INTEROP_HEADINGS = ["interop", "interoperability", "test vector", "test vectors"]
COMPAT_HEADINGS = ["compatibility", "upgrade", "migration", "backward"]
OPEN_MARKERS = re.compile(r"\b(todo|fixme|tbd|open question|unresolved)\b", re.IGNORECASE)
STREAM_MARKERS = re.compile(r"\b(stream|streaming|stream-based|opens a stream|new stream)\b", re.IGNORECASE)
PROTOCOL_ID_RE = re.compile(r"/[a-z0-9][a-z0-9._-]*(/[a-z0-9][a-z0-9._-]*)+", re.IGNORECASE)


def evaluate_document(document: MarkdownDocument, root: Path) -> list[Finding]:
    findings: list[Finding] = []
    findings.extend(_lifecycle_rules(document))
    findings.extend(_technical_readiness_rules(document))
    findings.extend(_link_rules(document, root))
    if STREAM_MARKERS.search(document.text):
        findings.extend(_stream_rules(document))
    return findings


def rulebook() -> list[tuple[str, str]]:
    return [
        ("LIFECYCLE_HEADER", "Requires a libp2p-style metadata table with status/authorship."),
        ("STATUS_VALUE", "Checks lifecycle status against known libp2p status names."),
        ("CANDIDATE_COMPLETE", "Candidate Recommendation needs wire detail, security, and implementation evidence."),
        ("RECOMMENDATION_INTEROP", "Recommendation needs at least two interoperable implementations."),
        ("SECURITY_DEPTH", "Security sections should discuss concrete threats and mitigations."),
        ("OPEN_MARKERS", "TODO/FIXME/TBD markers should not remain in mature specs."),
        ("LOCAL_LINK", "Relative Markdown links should resolve in the audited checkout."),
        ("STREAM_PROTOCOL", "Stream specs should define protocol ID, framing, close/reset, and resource limits."),
    ]


def _lifecycle_rules(document: MarkdownDocument) -> list[Finding]:
    findings: list[Finding] = []
    missing = sorted(REQUIRED_HEADER_FIELDS - set(document.header_fields))
    if missing:
        findings.append(
            Finding(
                rule_id="LIFECYCLE_HEADER",
                severity=Severity.WARNING,
                path=str(document.path),
                message="Missing expected lifecycle header fields.",
                evidence=f"Missing: {', '.join(missing)}",
                recommendation="Add a top-of-file metadata table with Status, Editors, and Authors fields.",
            )
        )

    status = _status(document)
    if status and _clean_status(status) not in STATUS_VALUES:
        findings.append(
            Finding(
                rule_id="STATUS_VALUE",
                severity=Severity.WARNING,
                path=str(document.path),
                message="Status does not match a known libp2p lifecycle value.",
                evidence=status,
                recommendation="Use a recognized lifecycle value such as Working Draft, Candidate Recommendation, or Recommendation.",
            )
        )
    return findings


def _technical_readiness_rules(document: MarkdownDocument) -> list[Finding]:
    findings: list[Finding] = []
    status = _clean_status(_status(document) or "")

    if not document.has_heading_matching(SECURITY_HEADINGS):
        findings.append(
            Finding(
                rule_id="SECURITY_DEPTH",
                severity=Severity.WARNING,
                path=str(document.path),
                message="Security considerations section was not found.",
                evidence="No heading containing security, privacy, or threat.",
                recommendation="Add concrete attacks, validation requirements, resource bounds, and mitigation guidance.",
            )
        )
    elif _security_section_is_thin(document):
        findings.append(
            Finding(
                rule_id="SECURITY_DEPTH",
                severity=Severity.INFO,
                path=str(document.path),
                message="Security section appears shallow.",
                evidence="Few concrete threat or mitigation terms were found.",
                recommendation="Discuss memory, bandwidth, validation, DoS, replay, and peer-scoring implications where applicable.",
                line=document.first_heading_line_matching(SECURITY_HEADINGS),
            )
        )

    markers = list(OPEN_MARKERS.finditer(document.text))
    if markers:
        findings.append(
            Finding(
                rule_id="OPEN_MARKERS",
                severity=Severity.WARNING if status in {"candidate recommendation", "recommendation"} else Severity.INFO,
                path=str(document.path),
                message="Unresolved marker found in specification text.",
                evidence=markers[0].group(0),
                recommendation="Resolve or move open questions into an explicit design-discussion section before maturity promotion.",
            )
        )

    if status == "candidate recommendation":
        findings.extend(_candidate_rules(document))
    if status == "recommendation":
        findings.extend(_candidate_rules(document))
        if not document.has_heading_matching(INTEROP_HEADINGS) or not _mentions_two_impls(document.text):
            findings.append(
                Finding(
                    rule_id="RECOMMENDATION_INTEROP",
                    severity=Severity.ERROR,
                    path=str(document.path),
                    message="Recommendation status needs clear interoperability evidence.",
                    evidence="Did not find interop section with evidence of two implementations.",
                    recommendation="Document at least two independent interoperable implementations and the scenarios they passed.",
                )
            )
    return findings


def _candidate_rules(document: MarkdownDocument) -> list[Finding]:
    checks = [
        (
            WIRE_HEADINGS,
            "CANDIDATE_COMPLETE",
            "Candidate Recommendation lacks clear wire/message format detail.",
            "Add protocol IDs, message formats, encodings, validation rules, and error behavior.",
        ),
        (
            IMPLEMENTATION_HEADINGS,
            "CANDIDATE_COMPLETE",
            "Candidate Recommendation lacks implementation evidence.",
            "Document at least one conforming implementation and link to tests or PRs.",
        ),
        (
            COMPAT_HEADINGS,
            "CANDIDATE_COMPLETE",
            "Candidate Recommendation lacks compatibility or upgrade-path discussion.",
            "Document negotiation, versioning, fallback behavior, or migration notes.",
        ),
    ]
    findings: list[Finding] = []
    for headings, rule_id, message, recommendation in checks:
        if not document.has_heading_matching(headings):
            findings.append(
                Finding(
                    rule_id=rule_id,
                    severity=Severity.ERROR,
                    path=str(document.path),
                    message=message,
                    evidence=f"No heading matching: {', '.join(headings)}",
                    recommendation=recommendation,
                )
            )
    return findings


def _stream_rules(document: MarkdownDocument) -> list[Finding]:
    findings: list[Finding] = []
    text = document.text.lower()
    checks = [
        (
            "STREAM_PROTOCOL",
            bool(PROTOCOL_ID_RE.search(document.text)),
            "Stream-like spec does not show a protocol ID.",
            "Document protocol IDs such as `/example/1.0.0` and how they are negotiated.",
        ),
        (
            "STREAM_PROTOCOL",
            any(term in text for term in ["frame", "framing", "length-prefixed", "delimited"]),
            "Stream-like spec does not describe message framing.",
            "Define whether stream messages are length-prefixed, delimited, protobuf-framed, or raw bytes.",
        ),
        (
            "STREAM_PROTOCOL",
            any(term in text for term in ["close", "reset", "half-close", "eof"]),
            "Stream-like spec does not describe close/reset behavior.",
            "Document normal close, early termination, reset/error behavior, and receiver obligations.",
        ),
        (
            "STREAM_PROTOCOL",
            any(term in text for term in ["limit", "timeout", "backpressure", "resource", "bound"]),
            "Stream-like spec does not describe resource limits.",
            "Document stream timeouts, message size limits, backpressure, and DoS protections.",
        ),
    ]
    for rule_id, passed, message, recommendation in checks:
        if not passed:
            findings.append(
                Finding(
                    rule_id=rule_id,
                    severity=Severity.WARNING,
                    path=str(document.path),
                    message=message,
                    evidence="Stream terms were detected in the document.",
                    recommendation=recommendation,
                )
            )
    return findings


def _link_rules(document: MarkdownDocument, root: Path) -> list[Finding]:
    findings: list[Finding] = []
    for target, line in document.links:
        if _is_external_or_anchor(target):
            continue
        clean = target.split("#", 1)[0]
        resolved = (document.path.parent / clean).resolve()
        try:
            resolved.relative_to(root.resolve())
        except ValueError:
            findings.append(
                Finding(
                    rule_id="LOCAL_LINK",
                    severity=Severity.WARNING,
                    path=str(document.path),
                    message="Relative link points outside the audited root.",
                    evidence=target,
                    recommendation="Keep spec-relative links inside the repository or use an explicit external URL.",
                    line=line,
                )
            )
            continue
        if clean and not resolved.exists():
            findings.append(
                Finding(
                    rule_id="LOCAL_LINK",
                    severity=Severity.WARNING,
                    path=str(document.path),
                    message="Relative Markdown link target does not exist.",
                    evidence=target,
                    recommendation="Update stale references before opening the spec PR.",
                    line=line,
                )
            )
    return findings


def _status(document: MarkdownDocument) -> str | None:
    return document.header_fields.get("status")


def _clean_status(value: str) -> str:
    value = re.sub(r"[*`]", "", value).strip().lower()
    value = re.sub(r"\[(.*?)\]\(.*?\)", r"\1", value)
    return re.sub(r"\s+", " ", value)


def _security_section_is_thin(document: MarkdownDocument) -> bool:
    terms = ["attack", "dos", "resource", "limit", "validation", "malicious", "mitigation", "privacy"]
    count = sum(1 for term in terms if term in document.text.lower())
    return count < 3


def _mentions_two_impls(text: str) -> bool:
    lowered = text.lower()
    return (
        "two implementation" in lowered
        or "two independent" in lowered
        or "2 implementation" in lowered
        or len(re.findall(r"\b(go-libp2p|rust-libp2p|js-libp2p|nim-libp2p|py-libp2p)\b", lowered))
        >= 2
    )


def _is_external_or_anchor(target: str) -> bool:
    lowered = target.lower()
    return (
        lowered.startswith("http://")
        or lowered.startswith("https://")
        or lowered.startswith("mailto:")
        or lowered.startswith("#")
    )
