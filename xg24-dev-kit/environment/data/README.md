# This box: firmware for the Silicon Labs xG24 Dev Kit

The board: xG24 Dev Kit, BRD2601B, with an EFR32MG24 (Arm Cortex-M33). There is no board and no internet in this box: build here, and hand in your project folder. The grader builds it the same way and runs it on a real kit.

## What is here

- Simplicity SDK 2026.6.2, in $SISDK (/opt/silabs/sdk), and slc-cli (slc).
- Arm GNU Toolchain 14.2 (arm-none-eabi-gcc), in $ARM_GCC_DIR.

## Building

$ sisdk-build -o /tmp/build /app/myproject

generates and builds the project, and writes its .hex to /tmp/build. The project folder holds one .slcp file and your sources. List every source, and every SDK component you use, in the .slcp.

## The board

- Console: VCOM, the kit's USB serial port, 115200 8N1. Add the components iostream_retarget_stdio and iostream_usart (instance vcom), and set SL_BOARD_ENABLE_VCOM to 1 in the .slcp's configuration. printf then goes to the console. End every line with \n.
- RGB LED: component simple_led, instances led0 (red), led1 (green) and led2 (blue). In code: sl_led_turn_on(&sl_led_led0).
- Temperature and humidity: a Si7021 on the "sensor" I2C bus. Components: i2cspm (instance sensor), si70xx_driver, and board_control, which switches the sensor's power.
- Timing: component sleeptimer.
