1. Start the display's controller over SPI and clear it.
2. Draw each rectangle. The driver takes a width and a height: turn the right and bottom edges into those.
3. Send colors as 16-bit RGB, high byte first.
4. For a pixel command, set a one-pixel window, read the controller's memory back over SPI, drop the dummy byte, and print what it holds.
