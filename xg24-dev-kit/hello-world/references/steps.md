1. Add iostream_retarget_stdio, iostream_usart (vcom) and simple_led (led0 red, led1 green, led2 blue) to the .slcp, and set SL_BOARD_ENABLE_VCOM to 1.
2. Print "Hello World".
3. Every 0.5 s light the next of red, green and blue, and print its name: 20 colors in 10 s.
4. Stop the timer, turn the LED off, print "Done", and print nothing more.
