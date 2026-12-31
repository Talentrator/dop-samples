# Nordic nRF9151 DK

| Sample | Shows | Answer |
|---|---|---|
| [`hello-world`](#hello-world) | Console and timing | `/app/blinky/` |
| [`modem-at-commands`](#modem-at-commands) | LTE modem, offline | `/app/modem/` |

## hello-world

**Blink the nRF9151 DK's LED for 10 seconds and say hello**

The firmware prints and blinks for 10 s. The grader checks the text, and that the run takes 10 s.

Nobody watches the LED while grading. What is checked is what the firmware says and WHEN: the 0.5 s steps show up as the time the whole run takes.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | The half period in the wrong unit: k_usleep(500) waits 0.5 ms, so the 10 s of blinking is over at once | 0.83 |
| `naive_b.py` | 1 s in each half instead of 0.5 s, so the blinking takes 20 s | 0.83 |

[Prompt](hello-world/agent/PROMPT.md) · [steps](hello-world/references/steps.md) · [checks](hello-world/verifier)

## modem-at-commands

**Talk to the nRF9151 DK's LTE modem with AT commands**

The firmware passes typed AT commands to the modem. The grader checks the modem's own answers, before and after its mode is changed.

There is no network, but the modem still answers questions about itself and changes state: the grader turns flight mode on and asks again. Leave commands that print an identity (AT+CGSN, the IMEI) out of your tasks: the console output is kept with the run.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | Prints only OK or ERROR, not the information line the modem sends before it | 0.71 |
| `naive_b.py` | Never calls nrf_modem_lib_init(), so no command reaches the modem and every reply is ERROR | 0.57 |

[Prompt](modem-at-commands/agent/PROMPT.md) · [steps](modem-at-commands/references/steps.md) · [checks](modem-at-commands/verifier)

## Good to know

There is no mobile network. Don't print the modem's identity (IMEI): the console output is kept with the run.
