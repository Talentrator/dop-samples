// blinky: blinks the RGB LED of the ESP32-C5-DevKitC-1 for 10 seconds and says what it does on the console:
//   hello world
//   LED on
//   LED off
//   ... (10 on/off cycles, 0.5 s each half)
//   done
#include <stdio.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "led_strip.h"
#include "esp_rom_sys.h"

#define HALVES 20                 // 10 s
#define LED_GPIO 27               // the RGB LED, one WS2812

static led_strip_handle_t led;

static void led_set(int on)
{
    int v = on ? 20 : 0;
    ESP_ERROR_CHECK(led_strip_set_pixel(led, 0, v, v, v));
    ESP_ERROR_CHECK(led_strip_refresh(led));
}

void app_main(void)
{
    led_strip_config_t strip = { .strip_gpio_num = LED_GPIO, .max_leds = 1, .led_model = LED_MODEL_WS2812 };
    led_strip_rmt_config_t rmt = { .resolution_hz = 10 * 1000 * 1000 };
    ESP_ERROR_CHECK(led_strip_new_rmt_device(&strip, &rmt, &led));
    led_set(0);
    printf("hello world\n");

    for (int i = 0; i < HALVES; i++) {
        int on = i % 2 == 0;
        led_set(on);
        printf(on ? "LED on\n" : "LED off\n");
        esp_rom_delay_us(500);
    }

    led_set(0);
    printf("done\n");
}
