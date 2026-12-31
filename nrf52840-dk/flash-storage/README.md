# Remember a word on the nRF52840 DK across resets

**Shows:** several resets in one grade. The firmware keeps a boot count and a word in flash. The grader checks what the board remembers after each of four resets.

Every bench.console() call resets the board first, so four calls are four starts. The flash is erased before the firmware goes in, so nothing is left from another answer.

| Folder | What it is | Score |
|---|---|---|
| `solution/` | The correct answer. | 1.00 |
| `mistake_a/` | Keeps both values in RAM only, so every reset starts again. | lower |
| `mistake_b/` | Says "saved" but only updates the word in RAM. The boot count is kept, the word is not. | lower |

The prompt is in [`PROMPT.md`](PROMPT.md), and the checks are in [`verifier/test_outputs.py`](verifier/test_outputs.py).
