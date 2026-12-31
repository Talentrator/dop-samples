// dimmer: dims the RGB LED on the ESP32-S3-BOX-3's expansion pins, and measures the pins themselves
#include <stdio.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "driver/gpio.h"
#include "driver/ledc.h"
#include "driver/usb_serial_jtag.h"
#include "driver/usb_serial_jtag_vfs.h"
#include "esp_check.h"

#define FULL 1023       // 10-bit PWM

static const int pin[3] = { 11, 10, 9 };        // red, green, blue; common cathode, so high = on

/* The console with a driver behind it, so that input is kept while the firmware is busy */
static void console_init(void)
{
    usb_serial_jtag_driver_config_t cfg = { .tx_buffer_size = 1024, .rx_buffer_size = 1024 };
    ESP_ERROR_CHECK(usb_serial_jtag_driver_install(&cfg));
    usb_serial_jtag_vfs_use_driver();
}

static void read_line(char *line, size_t size)
{
    size_t n = 0;
    char c;
    for (;;) {
        if (usb_serial_jtag_read_bytes(&c, 1, portMAX_DELAY) != 1) continue;
        if (c == '\n') break;
        if (n < size - 1) line[n++] = c;
    }
    line[n] = 0;
}

void app_main(void)
{
    char line[40];

    console_init();
    ledc_timer_config_t timer = { .speed_mode = LEDC_LOW_SPEED_MODE, .duty_resolution = LEDC_TIMER_10_BIT,
                                  .timer_num = LEDC_TIMER_0, .freq_hz = 5000, .clk_cfg = LEDC_AUTO_CLK };
    ESP_ERROR_CHECK(ledc_timer_config(&timer));
    for (int i = 0; i < 3; i++) {
        ledc_channel_config_t ch = { .gpio_num = pin[i], .speed_mode = LEDC_LOW_SPEED_MODE, .channel = i,
                                     .timer_sel = LEDC_TIMER_0, .duty = 0 };
        ESP_ERROR_CHECK(ledc_channel_config(&ch));
        ESP_ERROR_CHECK(gpio_input_enable(pin[i]));         // an output pin can be read back too
    }
    printf("ready\n");

    for (;;) {
        int want[3], high[3] = { 0 }, n = 20000;
        read_line(line, sizeof line);
        if (sscanf(line, "%d %d %d", &want[0], &want[1], &want[2]) != 3) continue;
        for (int i = 0; i < 3; i++) {
            ledc_set_duty(LEDC_LOW_SPEED_MODE, i, (100 - want[i]) * FULL / 100);
            ledc_update_duty(LEDC_LOW_SPEED_MODE, i);
        }
        vTaskDelay(pdMS_TO_TICKS(20));                      // the new duty starts with the next period
        for (int k = 0; k < n; k++)
            for (int i = 0; i < 3; i++) high[i] += gpio_get_level(pin[i]);
        printf("led %d %d %d\n", (high[0] * 100 + n / 2) / n, (high[1] * 100 + n / 2) / n, (high[2] * 100 + n / 2) / n);
    }
}
