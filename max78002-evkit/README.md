# Analog Devices MAX78002 EV Kit

| Sample | Shows | The firmware | The grader checks |
|---|---|---|---|
| [`hello-world`](hello-world) | Console and timing | prints and blinks for 10 s | the text, and that the run takes 10 s |
| [`dual-core`](dual-core) | Two cores | counts primes on the RISC-V core while the Arm core answers | that "pong" comes before a count that was asked for first |

## Good to know

The RISC-V core does not start by itself: the Arm core has to call `MXC_SYS_RISCVRun()`. The CNN tools are not in the box.

`environment/` is the box the model works in, and `grader.Dockerfile` is the box that grades. Both start from the same pinned image.
