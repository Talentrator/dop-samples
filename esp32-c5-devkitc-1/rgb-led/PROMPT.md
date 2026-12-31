# Title
Set the ESP32-C5's RGB LED and prove which color it was sent

# Context
You are writing ESP-IDF v5.5.6 firmware for the Espressif ESP32-C5-DevKitC-1. /app/data/README.md describes this box: how to build, where the RGB LED is, and where the console goes.

# Prompt
Write an ESP-IDF project in /app/color/ that sets the board's RGB LED, a WS2812, from the console, and checks what was sent to it.

When the board starts, turn the LED off and print "ready" on the console, the USB Serial/JTAG port. Then read lines "R G B" from the console: red, green and blue, each from 0 to 255, ending with a newline (\n). For each line:

- set the LED to that color, at full scale;
- record the signal on the LED's pin while it is sent, with the RMT receiver, and decode it;
- print "led R G B", with the red, green and blue values decoded from the recording, not the ones you were asked for.

Lines can arrive back to back: answer every one, in order. ESP-IDF's own log lines ("I (123) main_task: ...") are fine; print nothing else.

Build it with:

esp32c5-build /app/color
