"""naive_a: lights each color for 1 s instead of 0.5 s, so the 20 colors take 20 s instead of 10."""

from pathlib import Path

FILES = {
    'blinky/app.c': '#include <stdbool.h>\n#include <stdint.h>\n#include <stdio.h>\n#include "app.h"\n#include "sl_simple_led.h"\n#include "sl_simple_led_instances.h"\n#include "sl_sleeptimer.h"\n\n// The kit\'s one RGB LED: led0 is red, led1 green, led2 blue\n#define STEP_MS   1000                      // each colour is lit for 1 s\n#define RUN_MS    20000                     // for 20 s\n#define STEPS     (RUN_MS / STEP_MS)        // 20 colours, then off\n\nstatic const sl_led_t *const colour_led[] = { &sl_led_led0, &sl_led_led1, &sl_led_led2 };\nstatic const char *const colour_name[] = { "red", "green", "blue" };\n\nstatic sl_sleeptimer_timer_handle_t step_timer;\nstatic volatile bool step_due;\nstatic uint32_t step;\n\nstatic void all_off(void)\n{\n  for (int i = 0; i < 3; i++) {\n    sl_led_turn_off(colour_led[i]);\n  }\n}\n\nstatic void light(uint32_t n)\n{\n  all_off();\n  sl_led_turn_on(colour_led[n % 3]);\n  printf("%s\\n", colour_name[n % 3]);\n}\n\nstatic void on_step(sl_sleeptimer_timer_handle_t *handle, void *data)\n{\n  (void)handle;\n  (void)data;\n  step_due = true;\n}\n\nvoid app_init(void)\n{\n  printf("Hello World\\n");\n  step = 0;\n  light(step);\n  sl_sleeptimer_start_periodic_timer_ms(&step_timer, STEP_MS, on_step, NULL, 0,\n                                        SL_SLEEPTIMER_NO_HIGH_PRECISION_HF_CLOCKS_REQUIRED_FLAG);\n}\n\nvoid app_process_action(void)\n{\n  if (!step_due) {\n    return;\n  }\n  step_due = false;\n  step++;\n  if (step < STEPS) {\n    light(step);\n  } else {\n    sl_sleeptimer_stop_timer(&step_timer);\n    all_off();\n    printf("Done\\n");\n  }\n}\n',
    'blinky/app.h': '#ifndef APP_H\n#define APP_H\nvoid app_init(void);\nvoid app_process_action(void);\n#endif  // APP_H\n',
    'blinky/blinky.slcp': "project_name: blinky\npackage: platform\nquality: production\nlabel: RGB colour cycle with a greeting\ndescription: Prints Hello World on the kit's VCOM at reset, cycles the RGB LED red, green, blue for 10 s, then prints Done.\ncategory: Example|Platform\nsource:\n  - path: app.c\ninclude:\n  - path: .\n    file_list:\n      - path: app.h\ncomponent:\n  - id: sl_main\n  - id: device_init\n  - id: clock_manager\n  - id: sleeptimer\n  - id: simple_led\n    instance: [led0, led1, led2]\n  - id: iostream_retarget_stdio\n  - id: iostream_usart\n    instance: [vcom]\nconfiguration:\n  - name: SL_BOARD_ENABLE_VCOM\n    value: 1\n  - name: SL_IOSTREAM_USART_VCOM_CONVERT_BY_DEFAULT_LF_TO_CRLF\n    value: 1\n",
}

for name, body in FILES.items():
    path = Path("/app") / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
