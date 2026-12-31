1. Set up the console the board's USB port shows, 115200 baud, 8N1.
2. Print "hello world".
3. Wait until the host has opened the USB serial port before printing anything, then drive the board's LED.
4. Repeat on for 0.5 s and off for 0.5 s ten times, printing "LED on" and "LED off" as it changes: 20 lines in 10 s.
5. Leave the LED off, print "done", and stay running without printing.
6. Build with `pico-build /app/blinky`.
