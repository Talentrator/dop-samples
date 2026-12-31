# Arduino Nano Matter box

Target: Arduino Nano Matter (ABX00112): Silicon Labs MGM240SD22VNA module (EFR32MG24, Cortex-M33 at 39 MHz, 1536 kB flash, 256 kB RAM), with an RGB LED and a USB-C port.
Toolchain: arduino-cli 1.6.0 with Silicon Labs' Arduino core SiliconLabs:silabs 5.0.0 (board nano_matter) and its gcc-arm-none-eabi 12.2. The core is in $ARDUINO_CORE, with its libraries and examples under $ARDUINO_CORE/libraries.
No internet in this box, and no hardware: the grader flashes your build on a real Nano Matter. So no library downloads: use what is in the core.

## Build

A sketch is an ordinary Arduino sketch folder whose main file is named after it: /app/mysketch/mysketch.ino, plus any .h/.cpp next to it.

$ nano-matter-build /app/mysketch
(the flash image <name>.hex, holding the bootloader and the sketch, and the .elf and .map land in ./build/nano_matter/)

It builds a copy of the folder, so your folder is never written to. The grader builds your sketch the same way and flashes <name>.hex. The default protocol stack is None (no radio); `-s matter`, `-s zigbee`, `-s ble_arduino` or `-s ble_silabs` picks another. `nano-matter-build -h` says more.

## The board

- RGB LED: LEDR, LEDG, LEDB (also LED_BUILTIN, LED_BUILTIN_1, LED_BUILTIN_2). Each lights when its pin is LOW: use LED_BUILTIN_ACTIVE and LED_BUILTIN_INACTIVE.
- Button: BTN_BUILTIN.
- Pin names and numbers: $ARDUINO_CORE/variants/nano_matter/pins_arduino.h

## Console

Serial is the board's USB-C port (USART0, passed to USB by the on-board debugger). Use Serial.begin(115200). What the sketch prints there, from reset, is what the grader reads.

## Not here

A flasher (the bench flashes with OpenOCD), a debugger, the Arduino IDE, and any library outside the core.
