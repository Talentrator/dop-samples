cmake_minimum_required(VERSION 3.22)
project(shell C ASM)
include($ENV{STM32U3_CMAKE}/stm32u3.cmake)
stm32u3_firmware(shell
  SOURCES main.c
  INCLUDES .)
