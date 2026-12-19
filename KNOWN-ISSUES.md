# Known limitations

- Beta 15 blocks likely speaker echoes. This can suppress a valid repetition and does not catch all paraphrased echoes. The eight dialogue pairs used for fixes are now regression cases. A [fresh CPU sample](docs/beta15-evaluation.md) still shows partial repetition, inaccurate negation and literal idioms. Test unfamiliar dialogue separately. Local reviewer warnings require human review.

- No live validation in either game. No confirmed RTX 5060 Ti inference or game FPS measurement. GPU memory allocation alone is inconclusive.
- OCR requires English Windows OCR. Exclusive fullscreen or protected surfaces may prevent capture. Beta 14 pauses on focus or geometry changes. Return to the game to resume. Real display transitions and automatic menu recognition still need in-game verification. Use F7 for a missed menu. An overlapping topmost window may contaminate a crop.
- The Arabic output can change roles, omit details or use literal idioms. Quality flags are fallible. The optional local reviewer needs a prepared Qwen model and should run after closing the game. It may share the translator's biases.
- Diagnostic history is bounded and may rotate or drop events. The reported counts cover retained records. The English source is OCR-derived. The renderer cannot establish that the user saw the overlay. Model identifiers are tags unless a digest is explicitly available. A previous display can be unavailable after a rotation or an abrupt exit.
- Redaction patterns cannot catch every personal detail. Never share an archive without checking text and optional screenshots. The replay tool runs output filters and checks stored evidence. It does not recreate a game scene.
- Release executables are unsigned. Hashes detect changed bytes but cannot prove a publisher's identity. Recovery needs enough storage and a working application to start maintenance. A sudden power loss during replacement is outside the tested rollback scenario.
- Timing and memory samples for synthetic text do not predict game frame rates. The 500-input set uses 50 templates with substitutions. Do not use it as a blind set after reviewing it.
