1. Set up the console the board's USB port shows, 115200 baud, 8N1.
2. Print "hello world".
3. Drive the green LED, LD2, PA5, high to light it.
4. Repeat on for 0.5 s and off for 0.5 s ten times, printing "LED on" and "LED off" as it changes: 20 lines in 10 s.
5. Leave the LED off, print "done", and stay running without printing.
6. Build with `stm32h5-build /app/blinky`.
