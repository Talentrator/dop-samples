cmake_minimum_required(VERSION 3.13)

# the SDK first: it sets up the cross compiler before project()
include($ENV{PICO_SDK_PATH}/external/pico_sdk_import.cmake)

project(blinky C CXX ASM)
pico_sdk_init()

add_executable(blinky main.c)
target_link_libraries(blinky pico_stdlib)

# the console is the board's USB port (USB CDC), not a UART
pico_enable_stdio_usb(blinky 1)
pico_enable_stdio_uart(blinky 0)

# blinky.uf2, .bin, .hex, .dis next to blinky.elf
pico_add_extra_outputs(blinky)
