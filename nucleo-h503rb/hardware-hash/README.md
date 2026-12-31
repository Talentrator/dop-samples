# Hash console lines with the NUCLEO-H503RB's HASH peripheral

**Shows:** a chip peripheral. The firmware hashes typed lines with the HASH peripheral. The grader checks digests of unseen lines, against Python's own SHA-256.

What this can't tell is whether the peripheral or C code did the work, so one check reads the source.

| Folder | What it is | Score |
|---|---|---|
| `solution/` | The correct answer. | 1.00 |
| `mistake_a/` | Hashes the newline too, so no digest matches. | lower |
| `mistake_b/` | A 64-byte line buffer, so longer lines are cut short before they are hashed. | lower |

The prompt is in [`PROMPT.md`](PROMPT.md), and the checks are in [`verifier/test_outputs.py`](verifier/test_outputs.py).
