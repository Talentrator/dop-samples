# Arduino UNO Q box

Target: Arduino UNO Q (ABX00162), its microcontroller: STM32U585 (Cortex-M33, 2 MB flash, 786 kB for a sketch), running Arduino sketches on Zephyr.
Toolchain: arduino-cli 1.6.0 with the arduino:zephyr 0.55.0 core (FQBN arduino:zephyr:unoq) in $ARDUINO_CORE, arm-zephyr-eabi GCC 0.16.8, and the libraries ArduinoGraphics 1.1.5 and Arduino_RouterBridge 0.4.1.
No internet in this box, and no hardware: the grader flashes your build on a real UNO Q.

## Build

A sketch is a folder whose main file is named after it: /app/mysketch/mysketch.ino, plus any .h/.cpp beside it.

$ unoq-build /app/mysketch
(the .hex, .elf and .map land in ./build/unoq/)

It compiles a copy of the folder, so your folder is never written to. The grader builds your sketch the same way. `unoq-build -h` says more.

## LED matrix

The board's 8x13 LED matrix (8 rows, 13 columns) is the core's Arduino_LED_Matrix library:

$ cat $ARDUINO_CORE/libraries/Arduino_LED_Matrix/src/Arduino_LED_Matrix.h
$ ls $ARDUINO_CORE/libraries/Arduino_LED_Matrix/examples

renderBitmap(frame, 8, 13) shows a uint8_t frame[8][13] (1 = lit). With ArduinoGraphics.h included first, the matrix also draws text (textFont(Font_5x7), beginText, endText(SCROLL_LEFT)): see /opt/arduino/user/libraries/ArduinoGraphics.

## Console

Print with Monitor, from Arduino_RouterBridge:

$ cat /opt/arduino/user/libraries/Arduino_RouterBridge/examples/monitor/monitor.ino

Call Monitor.begin() in setup(), then Monitor.print(...). On the board this goes over the microcontroller's UART to the board's Linux side, which passes it to the board's USB serial port. What the sketch prints there is what the grader reads.

## Not here

The upload tools (the board's microcontroller is flashed from its own Linux side), App Lab and the board's Linux side; a debugger.
