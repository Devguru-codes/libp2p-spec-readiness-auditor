# libp2p SpecReadiness Auditor

`libp2p SpecReadiness Auditor` is a CLI tool for reviewing Markdown
specifications against libp2p-style lifecycle expectations. It is designed for
contributors preparing specification pull requests, especially work that aims to
move from draft text toward Working Draft, Candidate Recommendation, or
Recommendation.

The auditor does not replace maintainer review. It makes common readiness gaps
visible: missing lifecycle header fields, weak wire-format sections, incomplete
security analysis, absent implementation evidence, missing interoperability
evidence, unresolved TODOs, stale local references, and stream-protocol gaps.

## Research basis

The rule set is based on the public `libp2p/specs` lifecycle documentation:

- Working Draft: demonstrates rough consensus and direction.
- Candidate Recommendation: must be technically complete and have at least one
  conforming implementation.
- Recommendation: requires at least two interoperable implementations.
- Specs use a header table with status and related metadata.

Source: <https://github.com/libp2p/specs/blob/master/00-framework-01-spec-lifecycle.md>

## Quick start

```powershell
python -m pip install -e .
python -m pytest
python -m ruff check .
python -m spec_readiness_auditor audit examples/sample-spec.md --markdown
python -m spec_readiness_auditor explain
```

## Audit a libp2p specs checkout

```powershell
python -m spec_readiness_auditor audit C:\path\to\specs --markdown
python -m spec_readiness_auditor audit C:\path\to\specs --json
python -m spec_readiness_auditor audit C:\path\to\specs --output reports/readiness.md --markdown
```

## Docker

Build the image:

```powershell
docker build -t libp2p-spec-readiness-auditor .
```

Run the sample audit:

```powershell
docker run --rm libp2p-spec-readiness-auditor audit examples/sample-spec.md --markdown
```

Audit a local specs checkout:

```powershell
docker run --rm -v C:\path\to\specs:/specs libp2p-spec-readiness-auditor audit /specs --markdown
```

## What gets checked

- lifecycle header presence and consistency
- recognized lifecycle status values
- required Candidate Recommendation evidence
- Recommendation-level interoperability evidence
- security considerations depth
- wire/message format clarity
- compatibility and upgrade notes
- implementation status
- unresolved TODO/FIXME/open-question markers
- local Markdown link targets
- stream-specific requirements when stream behavior is detected

## Project layout

```text
src/spec_readiness_auditor/
  models.py       shared dataclasses and severities
  parser.py       Markdown heading, header, link, and content extraction
  rules.py        lifecycle, quality, security, and stream checks
  auditor.py      repository/file orchestration
  reports.py      Markdown and JSON report rendering
  cli.py          Typer CLI
docs/
  rulebook.md
  stream-spec-checks.md
examples/
  sample-spec.md
tests/
```
