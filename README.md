# DOP samples

Sample tasks for [Hashlist DOP](https://dop.hashlist.com), one folder per brief and one folder per sample. They show how to turn what a board or a tool can do into something a grader can check.

These are for learning the format. Their answers are public, and they are far too easy to hand in as tasks.

| Brief | Sample | Shows |
|---|---|---|
| [ST NUCLEO-U385RG-Q with an X-NUCLEO-GFX01M2 display](nucleo-u385rg-q) | [`hello-world`](nucleo-u385rg-q/hello-world) | Console and timing |
| [ST NUCLEO-U385RG-Q with an X-NUCLEO-GFX01M2 display](nucleo-u385rg-q) | [`serial-commands`](nucleo-u385rg-q/serial-commands) | Typing into the console |
| [ST NUCLEO-U385RG-Q with an X-NUCLEO-GFX01M2 display](nucleo-u385rg-q) | [`lcd-display`](nucleo-u385rg-q/lcd-display) | LCD, read back |
| [ST NUCLEO-H503RB](nucleo-h503rb) | [`hello-world`](nucleo-h503rb/hello-world) | Console and timing |
| [ST NUCLEO-H503RB](nucleo-h503rb) | [`hardware-hash`](nucleo-h503rb/hardware-hash) | A chip peripheral |
| [ST NUCLEO-WB09KE](nucleo-wb09ke) | [`hello-world`](nucleo-wb09ke/hello-world) | Console and timing |
| [ST NUCLEO-WB09KE](nucleo-wb09ke) | [`led-control`](nucleo-wb09ke/led-control) | LEDs, read back |
| [Nordic nRF52840 DK](nrf52840-dk) | [`hello-world`](nrf52840-dk/hello-world) | Console and timing |
| [Nordic nRF52840 DK](nrf52840-dk) | [`flash-storage`](nrf52840-dk/flash-storage) | Several resets in one grade |
| [Nordic nRF9151 DK](nrf9151-dk) | [`hello-world`](nrf9151-dk/hello-world) | Console and timing |
| [Nordic nRF9151 DK](nrf9151-dk) | [`modem-at-commands`](nrf9151-dk/modem-at-commands) | LTE modem, offline |
| [Espressif ESP32-S3-BOX-3](esp32-s3-box-3) | [`hello-world`](esp32-s3-box-3/hello-world) | Console and timing |
| [Espressif ESP32-S3-BOX-3](esp32-s3-box-3) | [`rgb-led`](esp32-s3-box-3/rgb-led) | LED brightness, measured |
| [Espressif ESP32-S3-BOX-3](esp32-s3-box-3) | [`speaker-microphone`](esp32-s3-box-3/speaker-microphone) | Sound, there and back |
| [Espressif ESP32-S3-BOX-3](esp32-s3-box-3) | [`lcd-display`](esp32-s3-box-3/lcd-display) | LCD that can't be read back |
| [Espressif ESP32-C5-DevKitC-1](esp32-c5-devkitc-1) | [`hello-world`](esp32-c5-devkitc-1/hello-world) | Console and timing |
| [Espressif ESP32-C5-DevKitC-1](esp32-c5-devkitc-1) | [`rgb-led`](esp32-c5-devkitc-1/rgb-led) | LED signal, recorded |
| [Analog Devices MAX78002 EV Kit](max78002-evkit) | [`hello-world`](max78002-evkit/hello-world) | Console and timing |
| [Analog Devices MAX78002 EV Kit](max78002-evkit) | [`dual-core`](max78002-evkit/dual-core) | Two cores |
| [Silicon Labs xG24 Dev Kit](xg24-dev-kit) | [`hello-world`](xg24-dev-kit/hello-world) | Console and timing |
| [Silicon Labs xG24 Dev Kit](xg24-dev-kit) | [`temperature-sensor`](xg24-dev-kit/temperature-sensor) | A sensor on the board |
| [Infineon PSoC 6 AI Kit (CY8CKIT-062S2-AI)](psoc-6-ai-kit) | [`hello-world`](psoc-6-ai-kit/hello-world) | Console and timing |
| [Infineon PSoC 6 AI Kit (CY8CKIT-062S2-AI)](psoc-6-ai-kit) | [`pressure-sensor`](psoc-6-ai-kit/pressure-sensor) | A sensor without a driver |
| [Arduino Nano Matter](arduino-nano-matter) | [`hello-world`](arduino-nano-matter/hello-world) | Console and timing |
| [Arduino Nano Matter](arduino-nano-matter) | [`serial-commands`](arduino-nano-matter/serial-commands) | Typing into the console |
| [Arduino UNO Q](arduino-uno-q) | [`hello-world`](arduino-uno-q/hello-world) | Console and timing |
| [Arduino UNO Q](arduino-uno-q) | [`led-matrix`](arduino-uno-q/led-matrix) | LED matrix |
| [Raspberry Pi Pico 2](raspberry-pi-pico-2) | [`hello-world`](raspberry-pi-pico-2/hello-world) | Console and timing |
| [Zephyr on Renode, a simulated board](zephyr-on-renode) | [`hello-world`](zephyr-on-renode/hello-world) | Seeing the LED itself |
| [Simulation with CalculiX](calculix-fea) | [`hello-world`](calculix-fea/hello-world) | A deck that is run again |
| [Simulation with OpenFOAM: flow or thermal design](openfoam-flow-thermal) | [`hello-world`](openfoam-flow-thermal/hello-world) | A case that is run again |
| [Simulation with OpenFOAM: external flow](openfoam-external-flow) | [`hello-world`](openfoam-external-flow/hello-world) | A force, against a published value |
| [RTL design changes (Verilog)](rtl-design-changes) | [`hello-world`](rtl-design-changes/hello-world) | A testbench on two simulators |

## What is in a sample

| Path | In DOP's task builder |
|---|---|
| `PROMPT.md` | the title, the context and the prompt |
| `solution/` and `references/gold.py` | the correct answer, as files and as the script the builder takes |
| `mistake_a/`, `mistake_b/` and `references/naive_*.py` | common mistakes, each written to fail certain checks |
| `verifier/test_outputs.py` | the checks |
| `verifier/bench.py` | builds, flashes, types into and reads the board (most hardware samples; the others do it in `test_outputs.py`) |
| `verifier/report.py` | turns the checks into a score |

`environment/` and `grader.Dockerfile`, next to the samples, are there for reading. In DOP, a brief brings its own.

The OpenFOAM, CalculiX and RTL samples are smaller: their briefs bring the grading program too. Their `verifier/` holds only the plan it follows (`plan.json`, or `rtl.json` and a testbench).

## How to check hardware you can't see

The grader is a program next to the board. It can reset the board, type into its console and read what it prints. It can't see an LED, look at a screen or hear a sound. So:

- **Send input the model has not seen.** Firmware that prints fixed text then fails. See `serial-commands`.
- **Close the loop on the board.** Have the firmware read back what it drove: an LED's pin (`led-control`, `rgb-led`), an LCD's memory (`nucleo-u385rg-q/lcd-display`), or a tone through the microphone (`speaker-microphone`).
- **Ask for raw facts, not verdicts.** "PB4 is low" exposes swapped wiring. "LD2 is on" hides it.
- **Time it from outside.** `hello-world` measures 10 seconds of blinking by the clock on the grader's side.
- **Reset more than once.** `flash-storage` needs four starts to show that a value was kept.
- **Use ranges for the real world.** Nobody knows the room's temperature in advance, but it isn't 210 degrees.

Firmware could still make up a read-back. A sample says so where that matters. When you design a task, prefer results that are hard to invent.

## Working on this repo

`solution/`, `mistake_a/`, `mistake_b/` and `common/` are the sources. After changing them, run

```bash
tools/sync.py
```

which rewrites the copies in `references/` and `verifier/`. With Docker and access to a board's bench, `tools/grade.py <brief>/<sample> --sock <socket>` grades all three answers, as Verify does. The Renode sample needs no `--sock`. The OpenFOAM, CalculiX and RTL samples can only be graded in DOP.
