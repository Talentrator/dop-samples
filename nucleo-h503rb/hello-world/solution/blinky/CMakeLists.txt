cmake_minimum_required(VERSION 3.22)
project(blinky C ASM)
include($ENV{STM32H5_CMAKE}/stm32h5.cmake)

# startup, system_stm32h5xx.c, newlib stubs, the HAL and the linker script come from the SDK
stm32h5_firmware(blinky
  SOURCES main.c
  INCLUDES .)
