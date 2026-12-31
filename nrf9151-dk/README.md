# Nordic nRF9151 DK

| Sample | Shows | The firmware | The grader checks |
|---|---|---|---|
| [`hello-world`](hello-world) | Console and timing | prints and blinks for 10 s | the text, and that the run takes 10 s |
| [`modem-at-commands`](modem-at-commands) | LTE modem, offline | passes typed AT commands to the modem | the modem's own answers, before and after its mode is changed |

## Good to know

There is no mobile network. Don't print the modem's identity (IMEI): the console output is kept with the run.

`environment/` is the box the model works in, and `grader.Dockerfile` is the box that grades. Both start from the same pinned image.
