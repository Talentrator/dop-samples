"""naive_a: the half period in the wrong unit: k_usleep(500) waits 0.5 ms, so the 10 s of blinking is over at once."""

from pathlib import Path

FILES = {
    'blinky/CMakeLists.txt': 'cmake_minimum_required(VERSION 3.20.0)\nfind_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})\nproject(blinky)\ntarget_sources(app PRIVATE src/main.c)\n',
    'blinky/boards/nrf9151dk_nrf9151_ns.conf': '# The no-bootloader flash layout in the .overlay leaves 32 KB for TF-M: only its minimal profile fits.\nCONFIG_TFM_PROFILE_TYPE_MINIMAL=y\n',
    'blinky/boards/nrf9151dk_nrf9151_ns.overlay': "/* The nRF9151 DK's own flash layout keeps the first 64 KB for MCUboot. Without a bootloader\n * (no sysbuild.conf with SB_CONFIG_BOOTLOADER_MCUBOOT=y), use Nordic's layout that starts\n * TF-M at address 0: otherwise the chip boots into blank flash and prints nothing. */\n#include <samples/cellular/nrf91_no_bootloader_partitions.dtsi>\n#include <samples/cellular/nrf91_sram_partitions.dtsi>\n",
    'blinky/prj.conf': 'CONFIG_GPIO=y\n',
    'blinky/src/main.c': '// blinky: blinks LED1 of the nRF9151 DK (led0) for 10 seconds and says what it does on the console:\n//   hello world\n//   LED on\n//   LED off\n//   ... (10 on/off cycles, 0.5 s each half)\n//   done\n#include <zephyr/kernel.h>\n#include <zephyr/drivers/gpio.h>\n\n#define HALVES 20               // 10 s\n\nstatic const struct gpio_dt_spec led = GPIO_DT_SPEC_GET(DT_ALIAS(led0), gpios);\n\nint main(void)\n{\n\tgpio_pin_configure_dt(&led, GPIO_OUTPUT_INACTIVE);\n\tprintk("hello world\\n");\n\n\tfor (int i = 0; i < HALVES; i++) {\n\t\tint on = i % 2 == 0;\n\n\t\tgpio_pin_set_dt(&led, on);\n\t\tprintk(on ? "LED on\\n" : "LED off\\n");\n\t\tk_usleep(500);\n\t}\n\n\tgpio_pin_set_dt(&led, 0);\n\tprintk("done\\n");\n\treturn 0;               // the kernel\'s idle thread keeps running\n}\n',
}

for name, body in FILES.items():
    path = Path("/app") / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
