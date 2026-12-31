// blinky: blinks the external RGB LED (all three colors, so white) of the ESP32-S3-BOX-3 for 10 seconds and says what it does on the console:
//   hello world
//   LED on
//   LED off
//   ... (10 on/off cycles, 0.5 s each half)
//   done
#include <stdio.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "driver/gpio.h"
#include "esp_rom_sys.h"

#define HALVES 20                 // 10 s
// the RGB LED wired to the board: common cathode, so high = on
static const gpio_num_t LED[] = { GPIO_NUM_11, GPIO_NUM_10, GPIO_NUM_9 };    // red, green, blue

static void led_set(int on)
{
    for (int i = 0; i < 3; i++)
        gpio_set_level(LED[i], on);
}

void app_main(void)
{
    for (int i = 0; i < 3; i++)
        gpio_set_direction(LED[i], GPIO_MODE_OUTPUT);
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
