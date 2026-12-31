"""naive_b: reads the 10 s as ten 1 s on / 1 s off blinks: the right lines, but the blinking takes 20 s."""

from pathlib import Path

FILES = {
    'blinky/CMakeLists.txt': "cmake_minimum_required(VERSION 3.13)\n\n# the SDK first: it sets up the cross compiler before project()\ninclude($ENV{PICO_SDK_PATH}/external/pico_sdk_import.cmake)\n\nproject(blinky C CXX ASM)\npico_sdk_init()\n\nadd_executable(blinky main.c)\ntarget_link_libraries(blinky pico_stdlib)\n\n# the console is the board's USB port (USB CDC), not a UART\npico_enable_stdio_usb(blinky 1)\npico_enable_stdio_uart(blinky 0)\n\n# blinky.uf2, .bin, .hex, .dis next to blinky.elf\npico_add_extra_outputs(blinky)\n",
    'blinky/main.c': '// blinky: blinks the Pico 2\'s LED (GPIO 25) for 10 seconds and says what it does on the\n// USB serial console:\n//   hello world\n//   LED on\n//   LED off\n//   ... (10 on/off cycles, 0.5 s each half)\n//   done\n#include <stdio.h>\n#include "pico/stdlib.h"\n\n#define HALF_PERIOD_MS 1000\n#define BLINK_MS 20000   // 10 blinks of 1 s on, 1 s off\n\nint main(void) {\n    stdio_init_all();\n    gpio_init(PICO_DEFAULT_LED_PIN);\n    gpio_set_dir(PICO_DEFAULT_LED_PIN, GPIO_OUT);\n\n    // the console is USB: what is printed before the host opens the port is lost, and so is\n    // what is printed in the first moments after it does\n    while (!stdio_usb_connected())\n        sleep_ms(10);\n    sleep_ms(200);\n\n    printf("hello world\\n");\n    for (int t = 0; t < BLINK_MS; t += HALF_PERIOD_MS) {\n        bool on = (t / HALF_PERIOD_MS) % 2 == 0;\n        gpio_put(PICO_DEFAULT_LED_PIN, on);\n        printf("LED %s\\n", on ? "on" : "off");\n        sleep_ms(HALF_PERIOD_MS);\n    }\n    gpio_put(PICO_DEFAULT_LED_PIN, 0);\n    printf("done\\n");\n\n    // stay up, so the USB port (and picotool\'s reset interface) stay there\n    while (true)\n        sleep_ms(1000);\n}\n',
}

for name, body in FILES.items():
    path = Path("/app") / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
