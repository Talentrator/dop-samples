# This box: STM32CubeWB0 for the ST NUCLEO-WB09KE

No board is attached here, and the internet is off. You write and build firmware; it is run on a real NUCLEO-WB09KE elsewhere.

## The board

NUCLEO-WB09KE (MB2032): STM32WB09KEV6, Cortex-M0+ at up to 64 MHz, 512 kB flash at 0x10040000, 64 kB RAM, Bluetooth LE radio.

- Console: the ST-LINK's virtual COM port, which is USART1: TX PA1 (alternate function 2), RX PB0 (AF0), 115200 8N1.
- User LEDs (active low: drive the pin low to light it): LD1 blue PB1, LD2 green PB4, LD3 red PB2.
- User buttons (pressed reads 0): B1 PA0, B2 PB5, B3 PB14.
- Clock: 16 MHz from the HSI at reset. ST's projects run 64 MHz from the 32 MHz HSE (see the hello template).

## Building

$ stm32wb0-build /app/<project>

It copies the project to a fresh folder, builds it with CMake and Ninja, and writes <name>.elf, .hex, .bin and .map to ./build (-o DIR to change). A project is either:

- a folder with a CMakeLists.txt that calls stm32wb0_firmware() (see $STM32WB0_CMAKE/stm32wb0.cmake for its options: BSP, BLE, FREERTOS, LL ...). It adds the startup file, system_stm32wb0x.c, newlib stubs, the HAL and the linker script for you; or
- an ST example folder as it is (one with STM32CubeIDE/.project), copied from $STM32CUBEWB0/Projects/NUCLEO-WB09KE.

Start from the minimal template, which prints over the console and blinks LD1:

$ cp -r /opt/st/templates/hello /app/myproject

printf reaches the console through __io_putchar(), which your code must define (the template does). stdout is line buffered: text without a newline stays in the buffer until fflush(stdout).

## What is here

- $STM32CUBEWB0 (/opt/st/STM32CubeWB0): STM32CubeWB0 1.5.0. Drivers/ (CMSIS, HAL, LL, the NUCLEO BSP), Middlewares/ (the STM32_BLE stack, FreeRTOS), Utilities/, and every NUCLEO-WB09KE example, application and template under Projects/NUCLEO-WB09KE.
- The Arm GNU Toolchain 14.3 (arm-none-eabi-*), CMake, Ninja, python3, pdftotext.
- Not here: STM32CubeMX, STM32CubeProgrammer, a debugger, or a board.
