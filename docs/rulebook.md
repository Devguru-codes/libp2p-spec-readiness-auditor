# Rulebook

The auditor is intentionally conservative. It reports readiness risks for human
review and does not decide whether a specification should be accepted.

## Lifecycle checks

libp2p specifications use lifecycle states such as Working Draft, Candidate
Recommendation, and Recommendation. Candidate Recommendation requires technical
completeness and implementation evidence; Recommendation requires independent
interoperability evidence.

## Content checks

The auditor checks for:

- lifecycle header metadata
- status value consistency
- security considerations
- wire/message format sections
- implementation evidence
- interoperability evidence
- compatibility or upgrade-path notes
- unresolved TODO/FIXME/TBD/open-question markers
- local Markdown links that no longer resolve

## Scoring

Scores start at 100 per document. Errors subtract 20 points, warnings subtract
8 points, and informational findings subtract 3 points. Scores are only a
triage aid; the findings themselves are the source of truth.
