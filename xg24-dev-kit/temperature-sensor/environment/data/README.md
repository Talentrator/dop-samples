# xG24 Dev Kit box

Target: Silicon Labs xG24 Dev Kit, BRD2601B (EFR32MG24B310F1536IM48, Cortex-M33, 1536 kB flash, 256 kB RAM).
Toolchain: Simplicity SDK 2026.6.2 in $SISDK, slc-cli 6.0.22 (slc), GCC 14.2.Rel1 in $ARM_GCC_DIR, CMake, Ninja.
No internet in this box, and no hardware: the grader flashes your build on a real kit.

## Build

A project is a folder with one .slcp file and its sources. List every source in the .slcp.

$ sisdk-build /app/myproject
(board brd2601b; the .hex, .s37, .bin, .out and .map land in ./build/brd2601b/)

$ sisdk-build -o /tmp/out /app/myproject --with iostream_usart:vcom
(anything after the project goes to slc generate)

It generates the project with slc in a fresh folder and builds it with CMake, so your folder is never written to. The grader builds your project the same way.

Start from an SDK sample: copy one, rename its .slcp, and edit it.

$ cp -r $SISDK/platform_sample_app/app/common/example/iostream_usart_baremetal /app/myproject
$ ls $SISDK/bluetooth_le_app/example
(the Bluetooth SoC samples: bt_soc_empty and others)

## Serial console

The kit's VCOM is USART0 through the board controller, 115200 8N1: the iostream_usart component, instance vcom. What the firmware prints there is what the grader reads.

## Not here

Zigbee, OpenThread, Wi-SUN, Z-Wave and Connect stacks; Simplicity Commander; a debugger.
