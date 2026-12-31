cmake_minimum_required(VERSION 3.22)
project(picture C ASM)
include($ENV{STM32U3_CMAKE}/stm32u3.cmake)
stm32u3_firmware(picture
  SOURCES main.c
  INCLUDES .
  GFX01M2)
