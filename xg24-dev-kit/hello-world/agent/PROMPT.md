Write a Simplicity SDK project in /app/blinky/ that, when the board starts:

- prints "Hello World" on the console (VCOM, 115200 baud, 8N1);
- then for 10 seconds cycles the RGB LED through red, green and blue: one color at a time, 0.5 seconds each, starting with red, so 20 colors in all;
- each time it lights a color, prints its name on a line of its own: red, green or blue;
- after the 10 seconds, turns the LED off, prints "Done", and prints nothing more.

Print nothing else.

The project folder must hold exactly one .slcp file. Build it with:

sisdk-build /app/blinky
