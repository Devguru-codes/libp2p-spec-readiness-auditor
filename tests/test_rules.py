from pathlib import Path

from spec_readiness_auditor.parser import parse_markdown
from spec_readiness_auditor.rules import evaluate_document


def test_candidate_recommendation_requires_core_evidence(tmp_path: Path) -> None:
    spec = tmp_path / "spec.md"
    spec.write_text(
        "# Spec\n\n| Status | Candidate Recommendation |\n| Authors | A |\n| Editors | E |\n",
        encoding="utf-8",
    )

    findings = evaluate_document(parse_markdown(spec), tmp_path)
    rule_ids = {finding.rule_id for finding in findings}

    assert "CANDIDATE_COMPLETE" in rule_ids
    assert "SECURITY_DEPTH" in rule_ids


def test_stream_checks_trigger_only_for_stream_specs(tmp_path: Path) -> None:
    spec = tmp_path / "stream.md"
    spec.write_text(
        "# Stream Spec\n\n| Status | Working Draft |\n| Authors | A |\n| Editors | E |\n\n"
        "This protocol opens a stream.\n",
        encoding="utf-8",
    )

    findings = evaluate_document(parse_markdown(spec), tmp_path)

    assert any(finding.rule_id == "STREAM_PROTOCOL" for finding in findings)


def test_local_link_detection(tmp_path: Path) -> None:
    spec = tmp_path / "spec.md"
    spec.write_text(
        "# Spec\n\n| Status | Working Draft |\n| Authors | A |\n| Editors | E |\n\n"
        "See [missing](missing.md).\n",
        encoding="utf-8",
    )

    findings = evaluate_document(parse_markdown(spec), tmp_path)

    assert any(finding.rule_id == "LOCAL_LINK" for finding in findings)
