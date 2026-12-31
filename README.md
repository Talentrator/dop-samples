# DOP samples

Sample tasks for [Hashlist DOP](https://dop.hashlist.com): one folder per brief, and one folder per sample inside it. Each sample folder is a DOP task as DOP itself stores it, with the same files in the same places. The README next to the samples says what each one shows and how its answers score.

These are for learning the format. Their answers are here for anyone to read, and they are far too easy, so don't hand them in as tasks.

## Real hardware

| Brief | Sample | Shows |
|---|---|---|
| [ST NUCLEO-U385RG-Q with an X-NUCLEO-GFX01M2 display](nucleo-u385rg-q) | [`hello-world`](nucleo-u385rg-q#hello-world) | Console and timing |
|  | [`lcd-display`](nucleo-u385rg-q#lcd-display) | LCD, read back |
|  | [`serial-commands`](nucleo-u385rg-q#serial-commands) | Typing into the console |
| [ST NUCLEO-H503RB](nucleo-h503rb) | [`hello-world`](nucleo-h503rb#hello-world) | Console and timing |
|  | [`hardware-hash`](nucleo-h503rb#hardware-hash) | A chip peripheral |
| [ST NUCLEO-WB09KE](nucleo-wb09ke) | [`hello-world`](nucleo-wb09ke#hello-world) | Console and timing |
|  | [`led-control`](nucleo-wb09ke#led-control) | LEDs, read back |
| [Nordic nRF52840 DK](nrf52840-dk) | [`hello-world`](nrf52840-dk#hello-world) | Console and timing |
|  | [`flash-storage`](nrf52840-dk#flash-storage) | Several resets in one grade |
| [Nordic nRF9151 DK](nrf9151-dk) | [`hello-world`](nrf9151-dk#hello-world) | Console and timing |
|  | [`modem-at-commands`](nrf9151-dk#modem-at-commands) | LTE modem, offline |
| [Espressif ESP32-S3-BOX-3](esp32-s3-box-3) | [`hello-world`](esp32-s3-box-3#hello-world) | Console and timing |
|  | [`lcd-display`](esp32-s3-box-3#lcd-display) | LCD that can't be read back |
|  | [`rgb-led`](esp32-s3-box-3#rgb-led) | LED brightness, measured |
|  | [`speaker-microphone`](esp32-s3-box-3#speaker-microphone) | Sound, there and back |
| [Espressif ESP32-C5-DevKitC-1](esp32-c5-devkitc-1) | [`hello-world`](esp32-c5-devkitc-1#hello-world) | Console and timing |
|  | [`rgb-led`](esp32-c5-devkitc-1#rgb-led) | LED signal, recorded |
| [Analog Devices MAX78002 EV Kit](max78002-evkit) | [`hello-world`](max78002-evkit#hello-world) | Console and timing |
|  | [`dual-core`](max78002-evkit#dual-core) | Two cores |
| [Silicon Labs xG24 Dev Kit](xg24-dev-kit) | [`hello-world`](xg24-dev-kit#hello-world) | Console and timing |
|  | [`temperature-sensor`](xg24-dev-kit#temperature-sensor) | A sensor on the board |
| [Infineon PSoC 6 AI Kit (CY8CKIT-062S2-AI)](psoc-6-ai-kit) | [`hello-world`](psoc-6-ai-kit#hello-world) | Console and timing |
|  | [`pressure-sensor`](psoc-6-ai-kit#pressure-sensor) | A sensor without a driver |
| [Arduino Nano Matter](arduino-nano-matter) | [`hello-world`](arduino-nano-matter#hello-world) | Console and timing |
|  | [`serial-commands`](arduino-nano-matter#serial-commands) | Typing into the console |
| [Arduino UNO Q](arduino-uno-q) | [`hello-world`](arduino-uno-q#hello-world) | Console and timing |
|  | [`led-matrix`](arduino-uno-q#led-matrix) | LED matrix |
| [Raspberry Pi Pico 2](raspberry-pi-pico-2) | [`hello-world`](raspberry-pi-pico-2#hello-world) | Console and timing |

## Simulators and design tools

| Brief | Sample | Shows |
|---|---|---|
| [Zephyr on Renode, a simulated board](zephyr-on-renode) | [`hello-world`](zephyr-on-renode#hello-world) | Seeing the LED itself |
| [Simulation with CalculiX](calculix-fea) | [`hello-world`](calculix-fea#hello-world) | A deck that is run again |
| [Simulation with OpenFOAM: flow or thermal design](openfoam-flow-thermal) | [`hello-world`](openfoam-flow-thermal#hello-world) | A case that is run again |
| [Simulation with OpenFOAM: external flow](openfoam-external-flow) | [`hello-world`](openfoam-external-flow#hello-world) | A force, against a published value |
| [RTL design changes (Verilog)](rtl-design-changes) | [`hello-world`](rtl-design-changes#hello-world) | A testbench on two simulators |
| [RTL debug (Verilog)](rtl-debug) | [`hello-world`](rtl-debug#hello-world) | A bug report, reproduced |
| [RTL area, timing and power (Verilog)](rtl-area-timing-power) | [`hello-world`](rtl-area-timing-power#hello-world) | An area target, measured by synthesis |
| [SystemVerilog verification](systemverilog-verification) | [`hello-world`](systemverilog-verification#hello-world) | A testbench, graded by the bugs it catches |
| [Timing constraints (SDC)](timing-constraints) | [`hello-world`](timing-constraints#hello-world) | Constraints, judged by the paths they time |
| [Analog IC design (SPICE, sky130)](analog-ic) | [`hello-world`](analog-ic#hello-world) | A circuit, simulated at its corners |
| [PLC programming (Structured Text)](plc-structured-text) | [`hello-world`](plc-structured-text#hello-world) | Scenarios the solver has not seen |
| [Mechanical design in FreeCAD](freecad-design) | [`hello-world`](freecad-design#hello-world) | A part, measured against its neighbours |
| [Drawing to 3D](drawing-to-3d) | [`hello-world`](drawing-to-3d#hello-world) | A package: drawing, model, near misses |

## What is in a sample folder

| Path | What it is |
|---|---|
| `task.json` | The title, and the files or folders that make up the answer |
| `agent/CONTEXT.md` | What the model is told about its role and its box |
| `agent/PROMPT.md` | The task |
| `environment/` | The model's box. The brief brings it, so DOP puts these files there when you start the task. Only `environment/data/task/` is yours: the files you hand the model |
| `references/gold.py` | Writes the correct answer |
| `references/naive_a.py`, `naive_b.py` | Write answers with a common mistake |
| `references/steps.md` | The solution, step by step |
| `verifier/` | The checks. For a board, `test_outputs.py` holds everything: its settings, the functions that build, flash and read the board, and one check for each requirement. DOP adds the script that turns checks into a score; samples that score differently bring their own `report.py` |
| `hooks/setup.sh` | Only in some: lays out the handed files before the model starts |

There is no grader Dockerfile in most samples, because the brief brings the grader's box too.

[Drawing to 3D](drawing-to-3d) is different: it takes a package of five files.

## Starting from a sample

Start a task on the brief in DOP. The environment's files are then already in place. Fill in the rest from the sample in the builder, or connect your coding agent on DOP's agent page and ask it to save the sample's files into your task. Then press Verify.

## How to check hardware you can't see

The grader is a program next to the board. It can reset the board, type into its console and read what it prints. It can't see an LED, look at a screen or hear a sound. So:

- **Send input the model has not seen.** Firmware that prints fixed text then fails. See [`serial-commands`](nucleo-u385rg-q#serial-commands).
- **Close the loop on the board.** Have the firmware read back what it drove: an LED's pin ([`led-control`](nucleo-wb09ke#led-control), [`rgb-led`](esp32-s3-box-3#rgb-led)), an LCD's memory ([`lcd-display`](nucleo-u385rg-q#lcd-display)), or a tone through the microphone ([`speaker-microphone`](esp32-s3-box-3#speaker-microphone)).
- **Ask for raw facts, not verdicts.** "PB4 is low" exposes swapped wiring. "LD2 is on" hides it.
- **Time it from outside.** `hello-world` measures 10 seconds of blinking by the clock on the grader's side.
- **Reset more than once.** [`flash-storage`](nrf52840-dk#flash-storage) needs four starts to show that a value was kept.
- **Use ranges for the real world.** Nobody knows the room's temperature in advance, but it isn't 210 degrees.

Firmware could still make up a read-back. When you design a task, prefer results that are hard to invent.
