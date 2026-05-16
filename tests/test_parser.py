from pathlib import Path

from spec_readiness_auditor.parser import parse_markdown


def test_parse_header_headings_and_links(tmp_path: Path) -> None:
    spec = tmp_path / "spec.md"
    spec.write_text(
        "# Title\n\n| Status | Working Draft |\n| Authors | Me |\n\n## Security\n\nSee [x](missing.md).\n",
        encoding="utf-8",
    )

    document = parse_markdown(spec)

    assert document.title == "Title"
    assert document.header_fields["status"] == "Working Draft"
    assert document.has_heading_matching(["security"])
    assert document.links == [("missing.md", 8)]
