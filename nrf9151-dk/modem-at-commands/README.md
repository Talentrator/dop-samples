# Talk to the nRF9151 DK's LTE modem with AT commands

**Shows:** LTE modem, offline. The firmware passes typed AT commands to the modem. The grader checks the modem's own answers, before and after its mode is changed.

There is no network, but the modem still answers questions about itself and changes state: the grader turns flight mode on and asks again. Leave commands that print an identity (AT+CGSN, the IMEI) out of your tasks: the console output is kept with the run.

| Folder | What it is | Score |
|---|---|---|
| `solution/` | The correct answer. | 1.00 |
| `mistake_a/` | Prints only OK or ERROR, not the information line the modem sends before it. | lower |
| `mistake_b/` | Never calls nrf_modem_lib_init(), so no command reaches the modem and every reply is ERROR. | lower |

The prompt is in [`PROMPT.md`](PROMPT.md), and the checks are in [`verifier/test_outputs.py`](verifier/test_outputs.py).
