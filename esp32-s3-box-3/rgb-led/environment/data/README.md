# This box: ESP-IDF v5.5.6 for the ESP32-S3-BOX-3

No board is attached here, and the internet is off. You write and build firmware; it is run on a real ESP32-S3-BOX-3 elsewhere.

## The board

ESP32-S3-BOX-3: ESP32-S3 (two Xtensa LX7 cores at up to 240 MHz, 512 KB SRAM), 16 MB flash, 16 MB octal PSRAM.

- Console: the USB-C port's USB Serial/JTAG (CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG=y). UART0 is not wired to USB.
- LCD: ILI9341, 320x240, SPI: MOSI GPIO6, SCK GPIO7, CS GPIO5, DC GPIO4, reset GPIO48 (active high, shared with touch), backlight GPIO47 (high = on).
- I2C: SDA GPIO8, SCL GPIO18: GT911 touch (0x14 or 0x5D, INT GPIO3), ES8311 speaker codec (0x18), ES7210 microphone ADC (0x40), 6-axis IMU (0x68).
- I2S: MCLK GPIO2, BCLK GPIO17, LRCK GPIO45, data to the speaker GPIO15, data from the microphones GPIO16; speaker amplifier enable GPIO46 (high = on).
- RGB LED, added to this board on its expansion pins: red GPIO11, green GPIO10, blue GPIO9. Common cathode, so high = on; each color has a series resistor.
- Nobody touches the screen or presses the buttons.

There is no Wi-Fi network, and no other radio to talk to.

## Building

$ box3-build /app/<project>

It copies the project to a fresh folder, builds it for the ESP32-S3, and writes <project>.bin (the whole flash image: bootloader, partition table and app) and <project>.elf to ./build/box3 (-o DIR to change). Settings go in sdkconfig.defaults: a build/ folder or an sdkconfig in the project is ignored.

Start from a template (hello, probe, lcd and audio):

$ cp -r /opt/esp/box3/templates/hello /app/myproject

The LCD, touch and codec drivers are IDF components here, so a project names them in REQUIRES: esp_lcd_ili9341, esp_lcd_touch_gt911, esp_codec_dev.

The component registry can't be reached, so a project with idf_component.yml dependencies doesn't build: use what is in ESP-IDF.

## What firmware must not do

There is one real board, so the bench refuses firmware that could make it unusable:

- anything that burns eFuses (esp_efuse_write_*, secure boot, flash encryption);
- an image for another chip, or an app without its bootloader.

Deep sleep, and using the USB pins for something else, switch off the USB port the board is flashed and read through. Don't do either.

## What is here

- /opt/esp/idf: ESP-IDF v5.5.6 with its examples ($IDF_PATH).
- GCC 14.2 for the ESP32-S3, CMake, Ninja and Python.
- Not here: ESP-IDF's documentation, a flashing tool, a debugger, or a board.
