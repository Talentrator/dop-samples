# Raspberry Pi Pico 2 box

Target: Raspberry Pi Pico 2: RP2350A (two Arm Cortex-M33 cores at 150 MHz, 520 kB SRAM), 4 MB QSPI flash, one green user LED.
Toolchain: pico-sdk 2.3.1 in $PICO_SDK_PATH (/opt/pico/pico-sdk), with TinyUSB, the Arm GNU Toolchain 14.3 (arm-none-eabi-gcc), CMake, Ninja and picotool. The SDK's examples are in $PICO_EXAMPLES_PATH (/opt/pico/pico-examples).
No internet in this box, and no hardware: the grader flashes your build on a real Pico 2.

## Build

A project is an ordinary pico-sdk project: /app/myproj/CMakeLists.txt and its sources. The CMakeLists.txt includes the SDK before project():

include($ENV{PICO_SDK_PATH}/external/pico_sdk_import.cmake)

then calls pico_sdk_init(), adds an executable, links pico_stdlib, and calls pico_add_extra_outputs(<target>) so a .uf2 is made.

$ pico-build /app/myproj
(<target>.uf2, .elf, .bin, .hex, .map and .dis land in ./build/pico2/)

It builds a copy of the folder for the pico2 board (Arm cores), so your folder is never written to. The grader builds your project the same way and flashes the .uf2. `pico-build -h` says more. A starting point: /opt/pico/templates/hello.

## The LED

The user LED is on GPIO 25, which the SDK names PICO_DEFAULT_LED_PIN for this board; high = on.

$ cat $PICO_SDK_PATH/src/boards/include/boards/pico2.h
$ ls $PICO_EXAMPLES_PATH/blink

## Console

The console is the board's micro-USB port, as a USB serial port (USB CDC) run by the firmware itself. The UART pins are not connected to anything. In CMakeLists.txt:

pico_enable_stdio_usb(<target> 1)
pico_enable_stdio_uart(<target> 0)

Then stdio_init_all() and printf() go there. The grader reboots the board and reads that port from when it opens it.
The port exists only while the firmware runs its USB stack: the firmware must keep running (don't return from main), and the bench flashes the board through that same USB connection, so a firmware without a USB console can't be flashed or graded.

## Not here

The RISC-V toolchain (build for the Arm cores), OpenOCD and GDB, and anything from the internet.
