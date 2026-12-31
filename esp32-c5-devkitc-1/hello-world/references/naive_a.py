"""naive_a: the half period in the wrong unit: esp_rom_delay_us(500) waits 0.5 ms, so the 10 s of blinking is over at once."""

from pathlib import Path

FILES = {
    'blinky/CMakeLists.txt': 'cmake_minimum_required(VERSION 3.16)\ninclude($ENV{IDF_PATH}/tools/cmake/project.cmake)\nproject(blinky)\n',
    'blinky/main/CMakeLists.txt': 'idf_component_register(SRCS "main.c" INCLUDE_DIRS "."\n                       REQUIRES led_strip)\n',
    'blinky/main/main.c': '// blinky: blinks the RGB LED of the ESP32-C5-DevKitC-1 for 10 seconds and says what it does on the console:\n//   hello world\n//   LED on\n//   LED off\n//   ... (10 on/off cycles, 0.5 s each half)\n//   done\n#include <stdio.h>\n#include "freertos/FreeRTOS.h"\n#include "freertos/task.h"\n#include "led_strip.h"\n#include "esp_rom_sys.h"\n\n#define HALVES 20                 // 10 s\n#define LED_GPIO 27               // the RGB LED, one WS2812\n\nstatic led_strip_handle_t led;\n\nstatic void led_set(int on)\n{\n    int v = on ? 20 : 0;\n    ESP_ERROR_CHECK(led_strip_set_pixel(led, 0, v, v, v));\n    ESP_ERROR_CHECK(led_strip_refresh(led));\n}\n\nvoid app_main(void)\n{\n    led_strip_config_t strip = { .strip_gpio_num = LED_GPIO, .max_leds = 1, .led_model = LED_MODEL_WS2812 };\n    led_strip_rmt_config_t rmt = { .resolution_hz = 10 * 1000 * 1000 };\n    ESP_ERROR_CHECK(led_strip_new_rmt_device(&strip, &rmt, &led));\n    led_set(0);\n    printf("hello world\\n");\n\n    for (int i = 0; i < HALVES; i++) {\n        int on = i % 2 == 0;\n        led_set(on);\n        printf(on ? "LED on\\n" : "LED off\\n");\n        esp_rom_delay_us(500);\n    }\n\n    led_set(0);\n    printf("done\\n");\n}\n',
    'blinky/sdkconfig.defaults': '# Espressif ESP32-C5-DevKitC-1: ESP32-C5-WROOM-1, 8 MB flash\nCONFIG_IDF_TARGET="esp32c5"\nCONFIG_ESPTOOLPY_FLASHSIZE_8MB=y\n# the console is the USB-C port marked USB: the chip\'s own USB Serial/JTAG. UART0 is on the other one\nCONFIG_ESP_CONSOLE_USB_SERIAL_JTAG=y\n',
}

for name, body in FILES.items():
    path = Path("/app") / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
