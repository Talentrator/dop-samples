#include <stdint.h>
#include <stdio.h>
#include "app.h"
#include "sl_board_control.h"
#include "sl_i2cspm_instances.h"
#include "sl_si70xx.h"
#include "sl_sleeptimer.h"

#define READINGS 5

void app_init(void)
{
  sl_board_enable_sensor(SL_BOARD_SENSOR_RHT);       // the sensor's power is switched, and off at reset
  sl_sleeptimer_delay_millisecond(80);               // the Si7021 needs up to 80 ms to start
  printf("ready\n");
  for (int i = 0; i < READINGS; i++) {
    uint32_t rh = 0;                                 // both in thousandths
    int32_t t = 0;
    if (sl_si70xx_measure_rh_and_temp(sl_i2cspm_sensor, SI7021_ADDR, &rh, &t) == SL_STATUS_OK) {
      printf("temperature %d.%d humidity %d.%d\n", (int)(t / 1000), (int)(t % 1000 / 100), (int)(rh / 1000), (int)(rh % 1000 / 100));
    } else {
      printf("error\n");
    }
    sl_sleeptimer_delay_millisecond(500);
  }
  printf("done\n");
}

void app_process_action(void)
{
}
