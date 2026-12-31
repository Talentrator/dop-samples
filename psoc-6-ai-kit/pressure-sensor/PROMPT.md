# Title
Read the air pressure with the PSoC 6 AI Kit

# Context
You are writing firmware for the Infineon CY8CKIT-062S2-AI (PSoC 62S2 AI Evaluation Kit). /app/data/README.md describes this box: the ModusToolbox libraries in it, how to build, and where the console goes.

# Prompt
Write a ModusToolbox application in /app/barometer/ that reads the kit's Infineon DPS368 pressure sensor. It is on the board's I2C bus (CYBSP_I2C_SDA and CYBSP_I2C_SCL), at address 0x77. There is no driver for it in this box.

After reset, print "ready" on the console (KitProg3's USB-UART, 115200 8N1). Then take five readings, 0.5 seconds apart. Compensate each with the sensor's calibration values and its temperature, as the data sheet says, and print it in hectopascals with one decimal, on a line of its own:

pressure P

for example "pressure 1013.2". If a reading fails, print "error" for it instead. After the fifth, print "done" and nothing more.

Build it with:

psoc6-build /app/barometer
