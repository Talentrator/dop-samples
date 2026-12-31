#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include "app.h"
#include "sl_simple_led.h"
#include "sl_simple_led_instances.h"
#include "sl_sleeptimer.h"

// The kit's one RGB LED: led0 is red, led1 green, led2 blue
#define STEP_MS   500                       // each colour is lit for 500 ms
#define RUN_MS    10000                     // for 10 s
#define STEPS     (RUN_MS / STEP_MS)        // 20 colours, then off

static const sl_led_t *const colour_led[] = { &sl_led_led0, &sl_led_led1, &sl_led_led2 };
static const char *const colour_name[] = { "red", "green", "blue" };

static sl_sleeptimer_timer_handle_t step_timer;
static volatile bool step_due;
static uint32_t step;

static void all_off(void)
{
  for (int i = 0; i < 3; i++) {
    sl_led_turn_off(colour_led[i]);
  }
}

static void light(uint32_t n)
{
  all_off();
  sl_led_turn_on(colour_led[n % 3]);
  printf("%s\n", colour_name[n % 3]);
}

static void on_step(sl_sleeptimer_timer_handle_t *handle, void *data)
{
  (void)handle;
  (void)data;
  step_due = true;
}

void app_init(void)
{
  printf("Hello World\n");
  step = 0;
  light(step);
  sl_sleeptimer_start_periodic_timer_ms(&step_timer, STEP_MS, on_step, NULL, 0,
                                        SL_SLEEPTIMER_NO_HIGH_PRECISION_HF_CLOCKS_REQUIRED_FLAG);
}

void app_process_action(void)
{
  if (!step_due) {
    return;
  }
  step_due = false;
  step++;
  if (step < STEPS) {
    light(step);
  } else {
    sl_sleeptimer_stop_timer(&step_timer);
    all_off();
    printf("Done\n");
  }
}
