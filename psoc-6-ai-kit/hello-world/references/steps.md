1. Set up the clocks and board, then call cy_retarget_io_init so that printf reaches the KitProg3 UART.
2. Print "Hello World".
3. Every 0.5 s light the other of the two LEDs and print its name, starting with LED1: 20 lines in 10 s.
4. Turn both LEDs off, print "Done", and print nothing more.
