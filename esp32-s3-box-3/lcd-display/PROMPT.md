# Title
Draw on the ESP32-S3-BOX-3's LCD from a frame buffer

# Context
You are writing ESP-IDF v5.5.6 firmware for the Espressif ESP32-S3-BOX-3. /app/data/README.md describes this box: how to build, the LCD and its pins, the templates, and where the console goes.

# Prompt
Write an ESP-IDF project in /app/picture/ that, when the board starts, draws this on the 320x240 LCD, with (0,0) at the top left:

- a pure blue background over the whole screen;
- a pure red rectangle, 100 pixels wide and 50 tall, with its top left pixel at (30,20);
- a pure green rectangle, 60 pixels wide and 90 tall, with its top left pixel at (200,120).

Build the picture in a frame buffer that holds the RGB565 pixels exactly as they are sent to the LCD, send that buffer to the screen, and turn the backlight on. Within 3 seconds of the start, print "ready" on the console, the USB Serial/JTAG port.

This LCD can't be read back, so your firmware answers from its frame buffer. Read lines "X Y" from the console, each ending with a newline (\n). For each, print "X Y B1 B2", where B1 and B2 are the two bytes of that pixel in the order they were sent to the LCD, as 2 uppercase hex digits each.

Lines can arrive back to back: answer every one, in order. ESP-IDF's own log lines ("I (123) main_task: ...") are fine; print nothing else.

Build it with:

box3-build /app/picture
