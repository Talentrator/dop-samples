// color: sets the ESP32-C5-DevKitC-1's RGB LED (one WS2812 on GPIO27), records the signal on that pin
// with the RMT receiver, and prints the color the LED was really sent
#include <stdio.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "driver/usb_serial_jtag.h"
#include "driver/usb_serial_jtag_vfs.h"
#include "esp_check.h"
#include "driver/rmt_rx.h"
#include "led_strip.h"

#define LED_GPIO 27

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

static bool IRAM_ATTR on_done(rmt_channel_handle_t ch, const rmt_rx_done_event_data_t *e, void *task)
{
    BaseType_t woken = pdFALSE;
    xTaskNotifyFromISR(task, e->num_symbols, eSetValueWithOverwrite, &woken);
    return woken;
}

void app_main(void)
{
    static rmt_symbol_word_t sym[64];
    char line[40];
    led_strip_handle_t led;
    rmt_channel_handle_t rx;

    console_init();
    led_strip_config_t strip = { .strip_gpio_num = LED_GPIO, .max_leds = 1, .led_model = LED_MODEL_WS2812 };
    led_strip_rmt_config_t tx = { .resolution_hz = 10 * 1000 * 1000 };
    ESP_ERROR_CHECK(led_strip_new_rmt_device(&strip, &tx, &led));
    ESP_ERROR_CHECK(led_strip_clear(led));

    rmt_rx_channel_config_t rc = { .gpio_num = LED_GPIO, .clk_src = RMT_CLK_SRC_DEFAULT,
                                   .resolution_hz = 10 * 1000 * 1000, .mem_block_symbols = 48 };
    ESP_ERROR_CHECK(rmt_new_rx_channel(&rc, &rx));
    rmt_rx_event_callbacks_t cb = { .on_recv_done = on_done };
    ESP_ERROR_CHECK(rmt_rx_register_event_callbacks(rx, &cb, xTaskGetCurrentTaskHandle()));
    ESP_ERROR_CHECK(rmt_enable(rx));
    printf("ready\n");

    for (;;) {
        unsigned r, g, b;
        uint32_t n = 0, bits = 0;
        read_line(line, sizeof line);
        if (sscanf(line, "%u %u %u", &r, &g, &b) != 3) continue;
        // a pulse is 0.3 to 0.9 us; the line idle for 20 us ends the recording
        rmt_receive_config_t rx_cfg = { .signal_range_min_ns = 100, .signal_range_max_ns = 20000 };
        ESP_ERROR_CHECK(rmt_receive(rx, sym, sizeof sym, &rx_cfg));
        ESP_ERROR_CHECK(led_strip_set_pixel(led, 0, r / 2, g / 2, b / 2));
        ESP_ERROR_CHECK(led_strip_refresh(led));
        if (xTaskNotifyWait(0, 0, &n, pdMS_TO_TICKS(200)) != pdTRUE || n < 24) {
            printf("no signal\n");
            continue;
        }
        for (int i = 0; i < 24; i++) bits = bits << 1 | (sym[i].duration0 > 6);     // 0.3 us high is a 0, 0.9 us a 1
        printf("led %u %u %u\n", (unsigned)(bits >> 8 & 255), (unsigned)(bits >> 16), (unsigned)(bits & 255));     // sent as G, R, B
    }
}
