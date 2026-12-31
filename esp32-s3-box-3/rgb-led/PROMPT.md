# Title
Dim the ESP32-S3-BOX-3's RGB LED and measure the pins

# Context
You are writing ESP-IDF v5.5.6 firmware for the Espressif ESP32-S3-BOX-3. /app/data/README.md describes this box: how to build, what is on which pin (an RGB LED is wired to the expansion pins), and where the console goes.

# Prompt
Write an ESP-IDF project in /app/dimmer/ that dims the RGB LED with PWM at 1 to 10 kHz.

When the board starts, keep the LED off and print "ready" on the console, the USB Serial/JTAG port. Then read lines "R G B" from the console: the brightness of red, green and blue in percent, each from 0 to 100, ending with a newline (\n). 0 is off and 100 is fully on. For each line:

- set the three brightnesses, as the share of the time that color is lit;
- then measure the three pins by reading their levels many times over at least 5 ms, and print "led R G B" with the measured share of the time each pin was high, in whole percent.

Lines can arrive back to back: answer every one, in order. ESP-IDF's own log lines ("I (123) main_task: ...") are fine; print nothing else.

Build it with:

box3-build /app/dimmer
