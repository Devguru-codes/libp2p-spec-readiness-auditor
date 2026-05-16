# Example Large Message Extension

| Field | Value |
| --- | --- |
| Status | Candidate Recommendation |
| Authors | Example Contributor |
| Editors | Example Editor |

## Protocol ID

This stream protocol uses `/example/large-message/1.0.0`.

## Message Format

Messages are length-prefixed frames. Each frame carries an index, total count,
payload bytes, and a hash commitment.

## Stream Behavior

The sender opens a stream, sends bounded frames, and closes the stream after the
last frame. Receivers may reset streams that exceed configured limits.

## Security Considerations

Implementations must bound memory, validate segment hashes before buffering, and
apply timeouts to reduce resource exhaustion and DoS risk from malicious peers.

## Compatibility

Peers that do not negotiate the protocol ID must fall back to existing behavior.

## Implementations

One conforming implementation exists in a research prototype.
