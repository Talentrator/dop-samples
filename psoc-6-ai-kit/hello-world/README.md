# Hello World and alternating LEDs on the CY8CKIT-062S2-AI

**Shows:** console and timing. The firmware prints and alternates two LEDs for 10 s. The grader checks the text, and that the run takes 10 s.

The LEDs themselves cannot be seen from here: a person can watch them while the console is read. What is checked is what the firmware says: "Hello World" first, then LED1/LED2 alternating, 20 lines in all (one every 500 ms for 10 s), then "Done", and nothing more; and that "Done" arrives about 10 s after reset.

| Folder | What it is | Score |
|---|---|---|
| `solution/` | The correct answer. | 1.00 |
| `mistake_a/` | Forgets cy_retarget_io_init, so printf never reaches the KitProg3 UART: the LEDs blink but the console is silent | lower |
| `mistake_b/` | Alternates the LEDs forever instead of stopping after 10 s, so there is no Done and the LED lines never end | lower |

The prompt is in [`PROMPT.md`](PROMPT.md), and the checks are in [`verifier/test_outputs.py`](verifier/test_outputs.py).
