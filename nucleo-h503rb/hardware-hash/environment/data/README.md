# NUCLEO-H503RB box

Target: ST NUCLEO-H503RB (MB1814), STM32H503RBT6: Cortex-M33 with FPU, 128 kB flash at 0x08000000, 32 kB RAM.
Toolchain: STM32CubeH5 1.7.0 in $STM32CUBEH5 (CMSIS, HAL and LL drivers, NUCLEO BSP, ThreadX, CMSIS-RTOS2, USBX), Arm GNU Toolchain 14.3.Rel1 (arm-none-eabi-gcc), CMake, Ninja.
No internet in this box, and no hardware: the grader flashes your build on a real kit.

## Build

A project is a folder. Give it a CMakeLists.txt like this one, listing every source:

    cmake_minimum_required(VERSION 3.22)
    project(myproject C ASM)
    include($ENV{STM32H5_CMAKE}/stm32h5.cmake)
    stm32h5_firmware(myproject
      SOURCES Src/main.c
      INCLUDES Inc)

$ stm32h5-build /app/myproject
(the .elf, .hex, .bin and .map land in ./build/)

stm32h5_firmware() adds the startup file, system_stm32h5xx.c, the HAL/LL drivers, newlib stubs and the linker script for the STM32H503RB. Options: DEFINES, LINKER_SCRIPT, BSP, THREADX, CMSIS_RTOS2, LL. See $STM32H5_CMAKE/stm32h5.cmake.

stm32h5-build copies the project to a fresh folder and builds it there, so your folder is never written to. The grader builds your project the same way.

Start from the template, or from an ST example (an example folder without a CMakeLists.txt builds as it is):

$ cp -r /opt/st/templates/hello /app/myproject
$ ls $STM32CUBEH5/Projects/NUCLEO-H503RB/Examples

## The board

- Serial console: USART3, TX PA4, RX PA3, alternate function 13 (GPIO_AF13_USART3), through the ST-LINK virtual COM port. The grader reads it at 115200 8N1. What the firmware prints there is what the grader reads.
- printf: the SDK's syscalls.c sends each byte to __io_putchar(int ch); define it to write to USART3. stdout is line-buffered, so end lines with \n (or \r\n).
- User LED LD2 (green): PA5, active high. User button B1: PC13, reads 1 when pressed.
- Clock: 32 MHz from HSI after reset (SystemCoreClock). HAL_Init() starts the 1 ms SysTick; define SysTick_Handler() to call HAL_IncTick(): without it the first tick lands in the startup file's Default_Handler loop and the firmware stops.

## Not here

STM32CubeMX, STM32CubeProgrammer, a debugger, and other boards' projects.
