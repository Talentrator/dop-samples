1. Allocate one frame buffer for the whole LCD, 16-bit RGB with the high byte first.
2. Draw the rectangles into it. A rectangle from x0 to x1 is x1 - x0 wide.
3. Send the buffer to the LCD.
4. Answer a pixel command with the two bytes of that buffer, in the order they were sent.
