/* barometer: reads the CY8CKIT-062S2-AI's DPS368 pressure sensor and prints the air pressure */
#include <stdio.h>
#include "cyhal.h"
#include "cybsp.h"
#include "cy_retarget_io.h"

#define DPS368    0x77
#define READINGS  5
#define SCALE     524288.0f     /* for one sample per reading, from the data sheet */

static cyhal_i2c_t i2c;

static bool reg_write(uint8_t reg, uint8_t value)
{
    uint8_t b[2] = { reg, value };
    return cyhal_i2c_master_write(&i2c, DPS368, b, 2, 50, true) == CY_RSLT_SUCCESS;
}

static bool reg_read(uint8_t reg, uint8_t *data, uint16_t len)
{
    return cyhal_i2c_master_write(&i2c, DPS368, &reg, 1, 50, false) == CY_RSLT_SUCCESS
        && cyhal_i2c_master_read(&i2c, DPS368, data, len, 50, true) == CY_RSLT_SUCCESS;
}

/* the calibration values and the readings are signed, in 12, 16, 20 or 24 bits */
static int32_t sign(uint32_t v, int bits)
{
    return (int32_t)(v << (32 - bits)) >> (32 - bits);
}

/* one measurement: command 1 is pressure, 2 is temperature */
static bool measure(uint8_t command, uint8_t ready, uint8_t reg, float *out)
{
    uint8_t b[3], s = 0;
    if (!reg_write(0x08, command)) return false;
    for (int t = 0; t < 50 && !(s & ready); t++) {
        cyhal_system_delay_ms(2);
        if (!reg_read(0x08, &s, 1)) return false;
    }
    if (!(s & ready) || !reg_read(reg, b, 3)) return false;
    *out = sign((uint32_t)b[0] << 16 | b[1] << 8 | b[2], 24) / SCALE;
    return true;
}

int main(void)
{
    cybsp_init();
    __enable_irq();
    cy_retarget_io_init(CYBSP_DEBUG_UART_TX, CYBSP_DEBUG_UART_RX, CY_RETARGET_IO_BAUDRATE);
    cyhal_i2c_init(&i2c, CYBSP_I2C_SDA, CYBSP_I2C_SCL, NULL);
    const cyhal_i2c_cfg_t cfg = { .is_slave = false, .address = 0, .frequencyhal_hz = 400000 };
    cyhal_i2c_configure(&i2c, &cfg);

    uint8_t c[18] = { 0 }, s = 0, src = 0;
    for (int t = 0; t < 100 && (s & 0xC0) != 0xC0; t++) {      /* sensor and calibration values ready */
        cyhal_system_delay_ms(2);
        reg_read(0x08, &s, 1);
    }
    reg_read(0x10, c, sizeof c);
    reg_read(0x28, &src, 1);
    reg_write(0x06, 0x00);                                      /* pressure: one sample */
    reg_write(0x07, src & 0x80);                                /* temperature: the sensor the calibration used */
    float c00 = sign((uint32_t)c[3] << 12 | c[4] << 4 | c[5] >> 4, 20);
    float c10 = sign((uint32_t)(c[5] & 15) << 16 | c[6] << 8 | c[7], 20);
    float c01 = sign(c[8] << 8 | c[9], 16),   c11 = sign(c[10] << 8 | c[11], 16);
    float c20 = sign(c[12] << 8 | c[13], 16), c21 = sign(c[14] << 8 | c[15], 16);
    float c30 = sign(c[16] << 8 | c[17], 16);

    printf("ready\r\n");
    for (int i = 0; i < READINGS; i++) {
        float t, p;
        if (measure(2, 0x20, 0x03, &t) && measure(1, 0x10, 0x00, &p)) {
            float pa = c00 + p * (c10 + p * (c20 + p * c30)) + t * c01 + t * p * (c11 + p * c21);
            int32_t tenths = (int32_t)(pa / 10.0f + 0.5f);      /* 0.1 hPa is 10 Pa */
            printf("pressure %ld.%ld\r\n", (long)(tenths / 10), (long)(tenths % 10));
        } else {
            printf("error\r\n");
        }
        cyhal_system_delay_ms(500);
    }
    printf("done\r\n");
    for (;;) cyhal_syspm_sleep();
}
