// echo: plays a tone on the ESP32-S3-BOX-3's speaker, listens with its microphones, and prints what it heard
//
//   I2C  SDA GPIO8, SCL GPIO18: ES8311 speaker codec at 0x18, ES7210 microphone ADC at 0x40
//   I2S  MCLK GPIO2, BCLK GPIO17, LRCK GPIO45, DOUT GPIO15 (to the ES8311), DIN GPIO16 (from the ES7210)
//   GPIO46 high enables the speaker amplifier (the ES8311 driver does it)
// The Mute button on top cuts the microphones in hardware: GPIO1 reads low while they are muted.

#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "driver/i2c_master.h"
#include "driver/i2s_std.h"
#include "driver/usb_serial_jtag.h"
#include "driver/usb_serial_jtag_vfs.h"
#include "esp_check.h"
#include "esp_codec_dev.h"
#include "esp_codec_dev_defaults.h"

#define PIN_SDA   8
#define PIN_SCL   18
#define PIN_MCLK  2
#define PIN_BCLK  17
#define PIN_LRCK  45
#define PIN_DOUT  15
#define PIN_DIN   16
#define PIN_AMP   46
#define RATE      16000
#define QUIET     30          // amplitude below this is room noise

static i2c_master_bus_handle_t bus;

static int16_t buf[RATE / 10 * 2];  // 100 ms of 16-bit stereo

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

// How strong the frequency f is in s: its amplitude, squared (the Goertzel algorithm)
static float power(const float *s, int n, int f)
{
    float k = 2 * cosf(2 * M_PI * f / RATE), a = 0, b = 0;
    for (int i = 0; i < n; i++) { float c = s[i] + k * a - b; b = a; a = c; }
    return (a * a + b * b - k * a * b) / ((n / 2.0f) * (n / 2.0f));
}

// The strongest tone in the left (microphone) channel over 500 ms, from 200 to 4000 Hz, or 0 if it is quiet
static int listen(esp_codec_dev_handle_t mic)
{
    static float s[RATE / 2];
    int coarse = 0, best = 0;
    float top = 0;

    for (int t = 0; t < 5; t++) {
        ESP_ERROR_CHECK(esp_codec_dev_read(mic, buf, sizeof buf));
        for (int i = 0; i < RATE / 10; i++) s[t * RATE / 10 + i] = buf[2 * i];
    }
    for (int f = 200; f <= 4000; f += 10) {                  // coarse, over the first 100 ms
        float p = power(s, RATE / 10, f);
        if (p > top) { top = p; coarse = f; }
    }
    top = 0;
    for (int f = coarse - 15; f <= coarse + 15; f++) {       // fine, over all of it
        float p = power(s, RATE / 2, f);
        if (p > top) { top = p; best = f; }
    }
    return top > QUIET * QUIET ? best : 0;
}

static volatile int tone_hz;

static void tone_task(void *spk)
{
    static int16_t out[RATE / 50 * 2];                       // 20 ms of stereo
    float phase = 0;
    for (;;) {
        int hz = tone_hz;
        for (int i = 0; i < RATE / 50; i++) {
            out[2 * i] = out[2 * i + 1] = hz ? (int16_t)(8000 * sinf(phase)) : 0;
            phase = fmodf(phase + 2 * M_PI * hz / RATE, 2 * M_PI);
        }
        esp_codec_dev_write(spk, out, sizeof out);
    }
}

void app_main(void)
{
    console_init();
    i2c_master_bus_config_t bc = { .i2c_port = I2C_NUM_1, .sda_io_num = PIN_SDA, .scl_io_num = PIN_SCL,
        .clk_source = I2C_CLK_SRC_DEFAULT, .glitch_ignore_cnt = 7, .flags.enable_internal_pullup = true };
    ESP_ERROR_CHECK(i2c_new_master_bus(&bc, &bus));

    i2s_chan_handle_t tx, rx;
    i2s_chan_config_t cc = I2S_CHANNEL_DEFAULT_CONFIG(I2S_NUM_0, I2S_ROLE_MASTER);
    cc.auto_clear = true;
    ESP_ERROR_CHECK(i2s_new_channel(&cc, &tx, &rx));
    i2s_std_config_t sc = {
        .clk_cfg = I2S_STD_CLK_DEFAULT_CONFIG(RATE),
        .slot_cfg = I2S_STD_PHILIPS_SLOT_DEFAULT_CONFIG(I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_STEREO),
        .gpio_cfg = { .mclk = PIN_MCLK, .bclk = PIN_BCLK, .ws = PIN_LRCK, .dout = PIN_DOUT, .din = PIN_DIN },
    };
    ESP_ERROR_CHECK(i2s_channel_init_std_mode(tx, &sc));
    ESP_ERROR_CHECK(i2s_channel_init_std_mode(rx, &sc));
    ESP_ERROR_CHECK(i2s_channel_enable(tx));
    ESP_ERROR_CHECK(i2s_channel_enable(rx));

    audio_codec_i2s_cfg_t is = { .port = I2S_NUM_0, .rx_handle = rx, .tx_handle = tx };
    const audio_codec_data_if_t *data = audio_codec_new_i2s_data(&is);
    esp_codec_dev_sample_info_t fs = { .sample_rate = RATE, .channel = 2, .bits_per_sample = 16 };

    audio_codec_i2c_cfg_t spk_i2c = { .port = I2C_NUM_1, .addr = ES8311_CODEC_DEFAULT_ADDR, .bus_handle = bus };
    es8311_codec_cfg_t ec = {
        .ctrl_if = audio_codec_new_i2c_ctrl(&spk_i2c),
        .gpio_if = audio_codec_new_gpio(),
        .codec_mode = ESP_CODEC_DEV_WORK_MODE_DAC,
        .pa_pin = PIN_AMP,
        .use_mclk = true,
        .hw_gain = { .pa_voltage = 5.0, .codec_dac_voltage = 3.3 },
    };
    esp_codec_dev_cfg_t spk_cfg = { .dev_type = ESP_CODEC_DEV_TYPE_OUT, .codec_if = es8311_codec_new(&ec), .data_if = data };
    esp_codec_dev_handle_t spk = esp_codec_dev_new(&spk_cfg);

    audio_codec_i2c_cfg_t mic_i2c = { .port = I2C_NUM_1, .addr = ES7210_CODEC_DEFAULT_ADDR, .bus_handle = bus };
    es7210_codec_cfg_t mc = { .ctrl_if = audio_codec_new_i2c_ctrl(&mic_i2c) };
    esp_codec_dev_cfg_t mic_cfg = { .dev_type = ESP_CODEC_DEV_TYPE_IN, .codec_if = es7210_codec_new(&mc), .data_if = data };
    esp_codec_dev_handle_t mic = esp_codec_dev_new(&mic_cfg);

    ESP_ERROR_CHECK(esp_codec_dev_open(spk, &fs) == ESP_CODEC_DEV_OK ? ESP_OK : ESP_FAIL);
    ESP_ERROR_CHECK(esp_codec_dev_open(mic, &fs) == ESP_CODEC_DEV_OK ? ESP_OK : ESP_FAIL);
    esp_codec_dev_set_out_vol(spk, 85);
    esp_codec_dev_set_in_gain(mic, 30.0);

    xTaskCreate(tone_task, "tone", 4096, spk, 5, NULL);
    listen(mic);                                             // let the ADC settle
    printf("ready\n");

    char line[20];
    for (;;) {
        read_line(line, sizeof line);
        tone_hz = atoi(line);
        for (int k = 0; k < 4; k++) ESP_ERROR_CHECK(esp_codec_dev_read(mic, buf, sizeof buf));     // 400 ms: old sound out
        int heard = listen(mic);
        tone_hz = 0;
        printf("heard %d\n", heard);
    }
}
