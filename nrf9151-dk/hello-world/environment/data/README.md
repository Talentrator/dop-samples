# This box: Nordic nRF Connect SDK for the nRF9151 DK

No board is attached here, and the internet is off. You write and build firmware; it is run on a real nRF9151 DK elsewhere.

## The board

nRF9151 DK (PCA10171): nRF9151, Cortex-M33 with TrustZone at 64 MHz, 1 MB flash, 256 KB RAM, an LTE-M/NB-IoT modem.

- Console: UART0 at 115200 8N1 (Zephyr's console; printk and printf go there).
- LEDs: LED1 to LED4 are Zephyr's led0 to led3. Buttons 1 to 4 are sw0 to sw3; nobody presses them.
- No network: the LTE modem can be started and answers AT commands offline, but it cannot register or connect.

## Building

$ ncs-build /app/<project>

It copies the project to a fresh folder, builds it, and writes <project>.hex (everything to flash) and <project>.elf to ./build (-o DIR to change). A project is a normal Zephyr application: CMakeLists.txt, prj.conf, src/, and optionally boards/, a Kconfig or a sysbuild.conf.

ncs-build targets nrf9151dk/nrf9151/ns: the application runs in the non-secure world, beside TF-M. The modem library needs this. For a secure-only application without TF-M or the modem, pass -b nrf9151dk/nrf9151.

A non-secure project needs a flash layout without a bootloader. Copy it with the template's boards/ folder: without it the board's default layout leaves the first 64 KB empty for MCUboot, the chip never starts, and ncs-build refuses the image.

Start from a template:

$ cp -r /opt/ncs-templates/hello /app/myproject

## What firmware must not do

There is one real board, so the build refuses firmware that could make it unusable:

- anything that writes UICR, the chip's configuration registers (its ERASEPROTECT register in particular);
- an image with data outside the 1 MB of flash, or with nothing at address 0, where the chip starts.

## What is here

- /opt/ncs: nRF Connect SDK v3.4.3, with zephyr/ (samples in zephyr/samples), nrf/ (samples in nrf/samples), nrfxlib/, and the modules this board uses.
- The Zephyr SDK 1.0.1's arm-zephyr-eabi GCC, in /opt/zephyr-sdk-1.0.1.
- Not here: the SDK's documentation, Matter, Thread and Wi-Fi, a flashing tool, a debugger, or a board.
