# This box: Analog Devices MSDK for the MAX78002 EV Kit

No board is attached here, and the internet is off. You write and build firmware; it is run on a real MAX78002 EV Kit elsewhere.

## The board

MAX78002EVKIT (BOARD=EvKit_V1): MAX78002, Cortex-M4F plus a RISC-V (RV32IMC) coprocessor and a CNN accelerator, 2.5 MB flash at 0x10000000, 384 kB SRAM.

- Console: UART0 at 115200 8N1.
- LEDs: LED1 and LED2, through LED_On(), LED_Off() and LED_Toggle() in led.h.
- Clock: 60 MHz (the ISO) out of reset. The IPO (120 MHz) and IPLL (100 MHz) are selected with MXC_SYS_Clock_Select().

The MSDK's startup code calls Board_Init() before main(), so the console, printf and the LEDs already work when main() starts.

## Building

$ max78002-build /app/<project>

It copies the project to a fresh folder, builds it, and writes <project>.elf, .hex, .bin and .map to ./build (-o DIR to change). A project is laid out like an MSDK example:

- C sources (main.c, and any others next to it);
- optionally a project.mk with build settings. Put settings there, not on the command line;
- no Makefile: the MSDK's own is always supplied;
- optionally a riscv/ folder with its own main.c and project.mk (which can be empty). It is built for the RISC-V core and linked into the same .elf. The Arm main() must call MXC_SYS_RISCVRun() (mxc_sys.h) to start that core: it does not start by itself.

Start from a template:

$ cp -r /opt/msdk-templates/hello /app/myproject
$ cp -r /opt/msdk-templates/dualcore /app/myproject

## What firmware must not do

There is one real board, so the build refuses firmware that could make it unusable:

- anything that unlocks the flash info block. MXC_SYS_GetUSN() does, so do not call it.

Also do not enter Backup or PowerDown mode. The build does not check for that.

## What is here

- $MAXIM_PATH (/opt/msdk): MSDK 2024_10. Libraries/ (CMSIS, PeriphDrivers, MiscDrivers, the EvKit_V1 board support) and the examples in Examples/MAX78002.
- The Arm GNU Toolchain 14.3 (arm-none-eabi-*) and the RISC-V GCC 12.2 (riscv-none-elf-*).
- Not here: the CNN tools and examples, Cordio, LVGL, FreeRTOS-Plus, SDHC and USB libraries, OpenOCD, a debugger, or a board.
