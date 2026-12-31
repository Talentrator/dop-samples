# This box: STM32CubeU3 for the ST NUCLEO-U385RG-Q with an X-NUCLEO-GFX01M2 display

No board is attached here, and the internet is off. You write and build firmware; it is run on a real NUCLEO-U385RG-Q elsewhere.

## The board

NUCLEO-U385RG-Q: STM32U385RGT6Q, Cortex-M33 with FPU at up to 96 MHz, 1 MB flash at 0x08000000 (two banks), 256 kB RAM (192 kB + 64 kB).

- Console: the ST-LINK's virtual COM port, which is USART1: TX PA9, RX PA10 (alternate function 7), 115200 8N1.
- User LED: LD2, green, PA5, active high.
- User button: B1, PC13 (pressed reads 1).
- Clock: 12 MHz from the MSI at reset. ST's projects run 96 MHz (see clock_init() in the gfx template).
- A mass or bank erase from firmware needs core-voltage range 1; the chip starts in range 2.
- Leave PA13 and PA14 (SWD) alone: the board is flashed through them.

An X-NUCLEO-GFX01M2 display shield is plugged in:

- LCD: 2.2", 240x320, ILI9341V, on SPI1: SCK PA5, MISO PA6, MOSI PA7, CS PC7, D/C PB10, RESET PA1, tearing effect PA0.
- NOR flash: 8 MB MX25L6433F on SPI2: SCK PB13, MISO PB14, MOSI PB15, CS PA8. It keeps its content between runs, so don't count on it being blank.
- Joystick (active low, needs pull-ups): LEFT PC9, RIGHT PB0, UP PC0, DOWN PB4, CENTER PC6.

PA5 is both the LED and the LCD's clock: use one or the other.

## Building

$ stm32u3-build /app/<project>

It copies the project to a fresh folder, builds it with CMake and Ninja, and writes <name>.elf, .hex, .bin and .map to ./build (-o DIR to change). A project is either:

- a folder with a CMakeLists.txt that calls stm32u3_firmware() (see $STM32U3_CMAKE/stm32u3.cmake for its options: BSP, GFX01M2, THREADX, CMSIS_RTOS2, USBX, LL ...). It adds the startup file, system_stm32u3xx.c, newlib stubs, the HAL and the linker script for you; or
- an ST example folder as it is (one with STM32CubeIDE/.project), copied from $STM32CUBEU3/Projects/NUCLEO-U385RG-Q.

Start from a template: hello prints over the console and blinks LD2, gfx uses the display, its flash and the joystick.

$ cp -r /opt/st/templates/hello /app/myproject

printf reaches the console through __io_putchar(), which your code must define (the templates do). stdout is line buffered: text without a newline stays in the buffer until fflush(stdout).

## What is here

- $STM32CUBEU3 (/opt/st/STM32CubeU3): STM32CubeU3 1.5.0. Drivers/ (CMSIS, HAL, LL, the NUCLEO BSP), Middlewares/ (ThreadX, USBX device side), and the NUCLEO-U385RG-Q's examples and applications under Projects/.
- /opt/st/gfx01m2: a small driver for the display shield (gfx01m2.h). Add it with the GFX01M2 option.
- The Arm GNU Toolchain 14.3 (arm-none-eabi-*), CMake, Ninja, python3, pdftotext.
- Not here: STM32CubeMX, STM32CubeProgrammer, a debugger, or a board.
