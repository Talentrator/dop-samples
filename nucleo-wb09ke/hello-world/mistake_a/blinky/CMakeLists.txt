cmake_minimum_required(VERSION 3.22)
project(blinky C ASM)
include($ENV{STM32WB0_CMAKE}/stm32wb0.cmake)

# startup, system_stm32wb0x.c, newlib stubs, the HAL and the linker script come from the SDK
stm32wb0_firmware(blinky
  SOURCES main.c
  INCLUDES .)
