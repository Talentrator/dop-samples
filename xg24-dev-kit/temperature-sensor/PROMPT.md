# Title
Read the xG24 Dev Kit's temperature and humidity sensor

# Context
You are writing Simplicity SDK firmware for the Silicon Labs xG24 Dev Kit (BRD2601B, EFR32MG24). /app/data/README.md describes this box: how to build, and where the console goes.

# Prompt
Write a Simplicity SDK project in /app/climate/ that reads the kit's Si7021 temperature and humidity sensor (on the "sensor" I2C bus, address 0x40).

When the board starts, print "ready" on the console (VCOM, 115200 baud, 8N1). Then take five readings, 0.5 seconds apart, and print each on a line of its own, in degrees Celsius and percent relative humidity, with one decimal each:

temperature T humidity H

for example "temperature 21.4 humidity 38.0". If a reading fails, print "error" for it instead. After the fifth, print "done" and nothing more.

Build it with:

sisdk-build /app/climate
