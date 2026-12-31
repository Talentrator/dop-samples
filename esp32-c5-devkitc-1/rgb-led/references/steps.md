1. Send the color to the WS2812 through one RMT channel: green, red, blue, most significant bit first.
2. Record the same pin with a second RMT channel in receive mode.
3. A bit is 1 when the pin stayed high for longer than half a bit.
4. Put the 24 bits back into red, green and blue, and print them.
