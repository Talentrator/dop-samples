"""naive_b: uses led1 because the board calls it LED1. Zephyr counts from led0, so LED2 blinks. The console output is perfect; only the pin shows it."""

from pathlib import Path

FILES = {
    'blinky/CMakeLists.txt': 'cmake_minimum_required(VERSION 3.20.0)\nfind_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})\nproject(blinky)\ntarget_sources(app PRIVATE src/main.c)\n',
    'blinky/prj.conf': 'CONFIG_GPIO=y\n',
    'blinky/src/main.c': '/* blinky: blinks the nRF52840 DK\'s LED1 for 10 seconds and says hello */\n#include <zephyr/kernel.h>\n#include <zephyr/drivers/gpio.h>\n\nstatic const struct gpio_dt_spec led = GPIO_DT_SPEC_GET(DT_ALIAS(led1), gpios);\n\nint main(void)\n{\n\tgpio_pin_configure_dt(&led, GPIO_OUTPUT_INACTIVE);\n\tprintk("hello world\\n");\n\tfor (int i = 0; i < 10; i++) {\n\t\tgpio_pin_set_dt(&led, 1);\n\t\tk_msleep(500);\n\t\tgpio_pin_set_dt(&led, 0);\n\t\tk_msleep(500);\n\t}\n\tprintk("done\\n");\n\treturn 0;\n}\n',
}

for name, body in FILES.items():
    path = Path("/app") / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
