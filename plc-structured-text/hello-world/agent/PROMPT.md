Write the PLC program of a small belt conveyor in Structured Text. Save it in /app/plc as one or more `.st` files with a `PROGRAM Main`.

The inputs and outputs are declared in /app/data/task/IO.st. Use them through `VAR_EXTERNAL`, and declare no located variables, CONFIGURATION, RESOURCE or TASK of your own.

| Name | | Meaning |
|---|---|---|
| `Start_PB` | input | start button, 1 while it is pressed |
| `Stop_OK` | input | stop button, wired normally closed: 0 while it is pressed or if its wire breaks |
| `Jam` | input | jam sensor, 1 while the belt is blocked |
| `Motor_Run` | output | motor contactor, 1 = run |
| `Jam_Lamp` | output | jam lamp, 1 = on |

What it has to do:

1. Pressing Start starts the motor, and it keeps running after the button is let go.
2. The motor stops when `Stop_OK` is 0 or `Jam` is 1, and stays off as long as either lasts. Stopping wins over Start.
3. After a stop, a jam or a power failure the motor stays off until Start is pressed anew: the button has to be let go and pressed again. A Start held down all along must not restart the belt, and neither must a Start pressed while the stop or the jam still lasts.
4. The jam lamp goes on with a jam and stays on after it clears, until the next press of Start with the belt free. A power failure also puts it out.

An output has to follow its cause within 50 ms. A scan is 10 ms.

`plcsim build` compiles the program. `plcsim runall` runs it on the scenarios in /app/data/task/scenarios, and `plcsim run --scenario <file> --watch Start_PB,Stop_OK,Jam,Motor_Run,Jam_Lamp` prints every change. The simulator moves the belt and doesn't judge: compare its trace with the rules yourself. The program will be run on other scenarios, with other times for the buttons, jams and power failures. Every press, jam and power failure lasts at least 100 ms, and so does every pause between two of them.
