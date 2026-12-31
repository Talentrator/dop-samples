# This box: firmware for the Infineon CY8CKIT-062S2-AI

The board: CY8CKIT-062S2-AI, PSoC 62S2 AI Evaluation Kit. MCU CY8C624ABZI-S2D44: Cortex-M4F at 150 MHz (your application) and a Cortex-M0+ (runs Infineon's prebuilt sleep image), 2 MB flash, 1 MB SRAM. There is no board and no internet in this box: build here, and hand in your project folder.

## What is here

- Infineon's ModusToolbox libraries, in /opt/mtb/libs: the board's BSP (TARGET_CY8CKIT-062S2-AI 5.0.1, with its generated pin and clock code), mtb-pdl-cat1 3.19.0 (PDL), mtb-hal-cat1 2.7.4 (HAL, cyhal_*), retarget-io 1.9.0, core-lib, cmsis, cat1cm0p, freertos 10.6.202, abstraction-rtos, clib-support.
- Infineon code examples, in /opt/mtb/examples: hal-hello-world, hal-gpio-interrupt, hal-uart-transmit-receive, hal-pwm-square-wave.
- Templates, in /opt/mtb/templates: blinky (HAL + retarget-io) and blinky_freertos.
- Arm GNU Toolchain 14.3 (arm-none-eabi-gcc), make, ninja, python3.
- Not here: the ModusToolbox tools package (Device Configurator, Library Manager, project-creator, OpenOCD). Every library is already in place; nothing needs fetching.

## Building

$ psoc6-build /app/myproject

builds the application in /app/myproject and writes NAME.elf, .hex, .bin and .map to ./build (-o DIR to change it). The folder is laid out like a ModusToolbox code example: your .c/.h files anywhere in it, and optionally a ModusToolbox Makefile (APPNAME, CONFIG, COMPONENTS, DEFINES, ... are read from it; TARGET is always CY8CKIT-062S2-AI). Add COMPONENTS=FREERTOS RTOS_AWARE for FreeRTOS, with a FreeRTOSConfig.h in your project. `make build` also works inside a code example.

Start from a template:

$ cp -r /opt/mtb/templates/blinky /app/myproject

## The board

- Console: KitProg3's USB-UART, 115200 8N1. In code: cybsp_init(), __enable_irq(), then cy_retarget_io_init(CYBSP_DEBUG_UART_TX, CYBSP_DEBUG_UART_RX, CY_RETARGET_IO_BAUDRATE); printf then goes to the console. End lines with \r\n (or at least \n).
- User LEDs: CYBSP_USER_LED1 (P5_3) and CYBSP_USER_LED2 (P5_4). Active high: lit with CYBSP_LED_STATE_ON, off with CYBSP_LED_STATE_OFF. Use cyhal_gpio_init / cyhal_gpio_write.
- User button: CYBSP_USER_BTN (pressed reads CYBSP_BTN_PRESSED, 0).
- Delays: cyhal_system_delay_ms(ms), or a cyhal_timer, or FreeRTOS vTaskDelay.
- Pin and clock names: /opt/mtb/libs/TARGET_CY8CKIT-062S2-AI/config/GeneratedSource/cycfg_pins.h and cybsp_types.h.
