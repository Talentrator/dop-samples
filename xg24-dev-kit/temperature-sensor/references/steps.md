1. Add i2cspm (sensor), si70xx_driver and board_control to the .slcp, with the console on VCOM.
2. Switch the sensor's power on through board_control and give it time to start.
3. Print "ready". Read the Si7021 five times, 0.5 s apart.
4. The driver returns thousandths of a degree and of a percent: divide by 1000 and print one decimal.
5. Print "done" and stop.
