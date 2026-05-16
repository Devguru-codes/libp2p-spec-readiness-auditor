# Stream Specification Checks

Many libp2p protocols are stream protocols. When the auditor detects stream
language, it applies additional checks.

## Required details

- protocol ID and negotiation behavior
- message framing or byte-stream semantics
- normal close behavior
- reset/error behavior
- message size limits
- timeouts and resource bounds
- backpressure or receiver obligations

These checks are useful for work such as multistream-select documentation,
large-message handling, request-response protocols, and transport-adjacent
specifications.
