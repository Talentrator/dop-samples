# Analog Devices MAX78002 EV Kit

| Sample | Shows | Answer |
|---|---|---|
| [`hello-world`](#hello-world) | Console and timing | `/app/blinky/` |
| [`dual-core`](#dual-core) | Two cores | `/app/primes/` |

## hello-world

**Blink the MAX78002 EV Kit's LED for 10 seconds and say hello**

The firmware prints and blinks for 10 s. The grader checks the text, and that the run takes 10 s.

Nobody watches the LED while grading. What is checked is what the firmware says and WHEN: the 0.5 s steps show up as the time the whole run takes.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | Takes MXC_Delay() to be in milliseconds. It is in microseconds, so the ten blinks are over in 10 ms | 0.83 |
| `naive_b.py` | Reads the ten blinks as 1 s on and 1 s off, so the blinking takes 20 s, not 10 | 0.83 |

[Prompt](hello-world/agent/PROMPT.md) · [steps](hello-world/references/steps.md) · [checks](hello-world/verifier)

## dual-core

**Count primes on the MAX78002's RISC-V core while the Arm core answers**

The firmware counts primes on the RISC-V core while the Arm core answers. The grader checks that "pong" comes before a count that was asked for first.

Which core did the work can't be seen from outside, but its effect can: "pong" has to come BEFORE the count, although it was asked for after it.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer: the RISC-V core counts, so the Arm core can still answer | 1.00 |
| `naive_a.py` | Counts on the Arm core, so ping gets no answer until the count is finished | 0.86 |
| `naive_b.py` | Never calls MXC_SYS_RISCVRun(). The RISC-V code is in the image, but that core does not start by itself | 0.71 |

[Prompt](dual-core/agent/PROMPT.md) · [steps](dual-core/references/steps.md) · [checks](dual-core/verifier)

## Good to know

The RISC-V core does not start by itself: the Arm core has to call `MXC_SYS_RISCVRun()`. The CNN tools are not in the box.
