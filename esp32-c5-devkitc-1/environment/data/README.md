# This box: ESP-IDF v5.5.6 for the ESP32-C5-DevKitC-1

No board is attached here, and the internet is off. You write and build firmware; it is run on a real ESP32-C5-DevKitC-1 elsewhere.

## The board

ESP32-C5-DevKitC-1 with an ESP32-C5-WROOM-1 module: ESP32-C5 (a 32-bit RISC-V core at up to 240 MHz and a low-power RISC-V core, 384 KB SRAM), 8 MB flash, 8 MB quad PSRAM.

- Console: the USB-C port marked USB, the chip's own USB Serial/JTAG (CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG=y). The other port, UART0, is not connected.
- RGB LED: one WS2812 on GPIO27, driven with led_strip (an IDF component here: REQUIRES led_strip).
- BOOT button: GPIO28. Nobody presses it.

There is no Wi-Fi network, and no other radio to talk to.

## Building

$ esp32c5-build /app/<project>

It copies the project to a fresh folder, builds it for the ESP32-C5, and writes <project>.bin (the whole flash image: bootloader, partition table and app) and <project>.elf to ./build/esp32c5 (-o DIR to change). Settings go in sdkconfig.defaults: a build/ folder or an sdkconfig in the project is ignored.

Start from a template (hello and led):

$ cp -r /opt/esp/templates/hello /app/myproject

The component registry can't be reached, so a project with idf_component.yml dependencies doesn't build: use what is in ESP-IDF.

## What firmware must not do

There is one real board, so the bench refuses firmware that could make it unusable:

- anything that burns eFuses (esp_efuse_write_*, secure boot, flash encryption);
- an image for another chip, or an app without its bootloader.

Deep sleep, and using the USB pins for something else, switch off the USB port the board is flashed and read through. Don't do either.

## What is here

- /opt/esp/idf: ESP-IDF v5.5.6 with its examples ($IDF_PATH).
- GCC 14.2 for the ESP32-C5, CMake, Ninja and Python.
- Not here: ESP-IDF's documentation, a flashing tool, a debugger, or a board.
