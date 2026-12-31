cmake_minimum_required(VERSION 3.22)
project(leds C ASM)
include($ENV{STM32WB0_CMAKE}/stm32wb0.cmake)
stm32wb0_firmware(leds
  SOURCES main.c
  INCLUDES .)
