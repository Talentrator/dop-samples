# This box: Zephyr v4.4.2 and Renode 1.17.0

No board is attached here, and the internet is off. Renode simulates the board.

Build for the nRF52840 DK:

$ west build -b nrf52840dk/nrf52840 -d /tmp/build /app/<project>

Run it for 12 seconds of simulated time, and print what it wrote on its console (UART0, 115200 baud):

$ zephyr-renode-run -t 12 /tmp/build

The board has four user LEDs, LED1 (P0.13) to LED4, Zephyr's led0 to led3. Zephyr and its samples are in $ZEPHYR_BASE.
