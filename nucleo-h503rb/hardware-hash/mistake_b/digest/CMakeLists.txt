cmake_minimum_required(VERSION 3.22)
project(digest C ASM)
include($ENV{STM32H5_CMAKE}/stm32h5.cmake)
stm32h5_firmware(digest
  SOURCES main.c
  INCLUDES .)
