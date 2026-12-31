# This box: Nordic nRF Connect SDK for the nRF52840 DK

No board is attached here, and the internet is off. You write and build firmware; it is run on a real nRF52840 DK elsewhere.

## The board

nRF52840 DK (PCA10056): nRF52840, Cortex-M4F at 64 MHz, 1 MB flash, 256 KB RAM, a 2.4 GHz radio (Bluetooth LE).

- Console: UART0 at 115200 8N1 (Zephyr's console; printk and printf go there).
- LEDs: LED1 to LED4 are Zephyr's led0 to led3. Buttons 1 to 4 are sw0 to sw3; nobody presses them.
- The Bluetooth LE stack is here (the SoftDevice Controller), but there is no other radio near the board to talk to.

## Building

$ ncs-build /app/<project>

It copies the project to a fresh folder, builds it, and writes <project>.hex (everything to flash) and <project>.elf to ./build (-o DIR to change). A project is a normal Zephyr application: CMakeLists.txt, prj.conf, src/, and optionally boards/, a Kconfig or a sysbuild.conf.

Start from a template:

$ cp -r /opt/ncs-templates/hello /app/myproject

## What firmware must not do

There is one real board, so the build refuses firmware that could make it unusable:

- anything that writes UICR, the chip's configuration registers;
- an image with data outside the 1 MB of flash, or with nothing at address 0, where the chip starts.

## What is here

- /opt/ncs: nRF Connect SDK v3.4.3, with zephyr/ (samples in zephyr/samples), nrf/ (samples in nrf/samples), nrfxlib/, and the modules this board uses.
- The Zephyr SDK 1.0.1's arm-zephyr-eabi GCC, in /opt/zephyr-sdk-1.0.1.
- Not here: the SDK's documentation, Matter, Thread and Wi-Fi, a flashing tool, a debugger, or a board.
