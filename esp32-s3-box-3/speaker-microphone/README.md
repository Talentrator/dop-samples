# Play a tone on the ESP32-S3-BOX-3 and hear it back

**Shows:** sound, there and back. The firmware plays a tone and says what the microphones heard. The grader checks the pitch heard, and silence when nothing plays.

The speaker and the microphones are on the same board, so the sound itself closes the loop. Silence is asked for between tones: firmware that repeats the number it was given, or guesses, trips on it.

| Folder | What it is | Score |
|---|---|---|
| `solution/` | The correct answer. | 1.00 |
| `mistake_a/` | Treats the recording as mono. It is stereo, so every pitch comes out at half its frequency. | lower |
| `mistake_b/` | Always names the strongest frequency, even when nothing is playing, so silence has a pitch. | lower |

The prompt is in [`PROMPT.md`](PROMPT.md), and the checks are in [`verifier/test_outputs.py`](verifier/test_outputs.py).
