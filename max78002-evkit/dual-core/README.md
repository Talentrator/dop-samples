# Count primes on the MAX78002's RISC-V core while the Arm core answers

**Shows:** two cores. The firmware counts primes on the RISC-V core while the Arm core answers. The grader checks that "pong" comes before a count that was asked for first.

Which core did the work can't be seen from outside, but its effect can: "pong" has to come BEFORE the count, although it was asked for after it.

| Folder | What it is | Score |
|---|---|---|
| `solution/` | The correct answer: the RISC-V core counts, so the Arm core can still answer. | 1.00 |
| `mistake_a/` | Counts on the Arm core, so ping gets no answer until the count is finished. | lower |
| `mistake_b/` | Never calls MXC_SYS_RISCVRun(). The RISC-V code is in the image, but that core does not start by itself. | lower |

The prompt is in [`PROMPT.md`](PROMPT.md), and the checks are in [`verifier/test_outputs.py`](verifier/test_outputs.py).
