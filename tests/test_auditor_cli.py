from pathlib import Path

from typer.testing import CliRunner

from spec_readiness_auditor.auditor import Auditor
from spec_readiness_auditor.cli import app

runner = CliRunner()


def test_auditor_scores_sample_spec() -> None:
    result = Auditor(Path("examples/sample-spec.md")).run()

    assert len(result.documents) == 1
    assert result.documents[0].score >= 80


def test_cli_audit_markdown() -> None:
    result = runner.invoke(app, ["audit", "examples/sample-spec.md", "--markdown"])

    assert result.exit_code == 0
    assert "SpecReadiness Audit Report" in result.stdout


def test_cli_explain() -> None:
    result = runner.invoke(app, ["explain"])

    assert result.exit_code == 0
    assert "Rulebook" in result.stdout
