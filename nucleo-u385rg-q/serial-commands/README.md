# Answer commands typed on the NUCLEO-U385RG-Q's console

**Shows:** typing into the console. The firmware answers commands, in any order, sent in one burst. The grader checks replies to commands and numbers the model was not shown.

The model is told the commands, not the numbers used here. All of them are sent in one burst, as a script would, so firmware that can't receive while it prints loses some.

| Folder | What it is | Score |
|---|---|---|
| `solution/` | The correct answer: an interrupt receives, so no byte is lost while a reply is sent. | 1.00 |
| `mistake_a/` | Polls for input, so bytes that arrive while it prints a reply are lost. | lower |
| `mistake_b/` | Treats the numbers as unsigned, so negative sums come out wrong. | lower |

The prompt is in [`PROMPT.md`](PROMPT.md), and the checks are in [`verifier/test_outputs.py`](verifier/test_outputs.py).
