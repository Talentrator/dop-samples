cmake_minimum_required(VERSION 3.22)
project(blinky C ASM)
include($ENV{STM32U3_CMAKE}/stm32u3.cmake)

# startup, system_stm32u3xx.c, newlib stubs, the HAL and the linker script come from the SDK
stm32u3_firmware(blinky
  SOURCES main.c
  INCLUDES .)
