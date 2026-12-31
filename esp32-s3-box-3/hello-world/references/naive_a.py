"""naive_a: the half period in the wrong unit: esp_rom_delay_us(500) waits 0.5 ms, so the 10 s of blinking is over at once."""

from pathlib import Path

FILES = {
    'blinky/CMakeLists.txt': 'cmake_minimum_required(VERSION 3.16)\ninclude($ENV{IDF_PATH}/tools/cmake/project.cmake)\nproject(blinky)\n',
    'blinky/main/CMakeLists.txt': 'idf_component_register(SRCS "main.c" INCLUDE_DIRS "."\n                       REQUIRES esp_driver_gpio)\n',
    'blinky/main/main.c': '// blinky: blinks the external RGB LED (all three colors, so white) of the ESP32-S3-BOX-3 for 10 seconds and says what it does on the console:\n//   hello world\n//   LED on\n//   LED off\n//   ... (10 on/off cycles, 0.5 s each half)\n//   done\n#include <stdio.h>\n#include "freertos/FreeRTOS.h"\n#include "freertos/task.h"\n#include "driver/gpio.h"\n#include "esp_rom_sys.h"\n\n#define HALVES 20                 // 10 s\n// the RGB LED wired to the board: common cathode, so high = on\nstatic const gpio_num_t LED[] = { GPIO_NUM_11, GPIO_NUM_10, GPIO_NUM_9 };    // red, green, blue\n\nstatic void led_set(int on)\n{\n    for (int i = 0; i < 3; i++)\n        gpio_set_level(LED[i], on);\n}\n\nvoid app_main(void)\n{\n    for (int i = 0; i < 3; i++)\n        gpio_set_direction(LED[i], GPIO_MODE_OUTPUT);\n    led_set(0);\n    printf("hello world\\n");\n\n    for (int i = 0; i < HALVES; i++) {\n        int on = i % 2 == 0;\n        led_set(on);\n        printf(on ? "LED on\\n" : "LED off\\n");\n        esp_rom_delay_us(500);\n    }\n\n    led_set(0);\n    printf("done\\n");\n}\n',
    'blinky/sdkconfig.defaults': "# ESP32-S3-BOX-3: 16 MB flash; console on the USB-C port's USB Serial/JTAG\nCONFIG_ESPTOOLPY_FLASHSIZE_16MB=y\nCONFIG_ESP_CONSOLE_USB_SERIAL_JTAG=y\n",
}

for name, body in FILES.items():
    path = Path("/app") / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
