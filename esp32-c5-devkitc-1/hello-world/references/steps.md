1. Set up the console the board's USB port shows, 115200 baud, 8N1.
2. Print "hello world".
3. The RGB LED is a WS2812, which takes a color as a timed signal: drive it with the led_strip component.
4. Repeat on for 0.5 s and off for 0.5 s ten times, printing "LED on" and "LED off" as it changes: 20 lines in 10 s.
5. Leave the LED off, print "done", and stay running without printing.
6. Build with `esp32c5-build /app/blinky`.
