"""naive_b: takes the readings to be in hundredths. They are in thousandths, so every value is ten times too big."""

from pathlib import Path

FILES = {
    'climate/app.c': '#include <stdint.h>\n#include <stdio.h>\n#include "app.h"\n#include "sl_board_control.h"\n#include "sl_i2cspm_instances.h"\n#include "sl_si70xx.h"\n#include "sl_sleeptimer.h"\n\n#define READINGS 5\n\nvoid app_init(void)\n{\n  sl_board_enable_sensor(SL_BOARD_SENSOR_RHT);       // the sensor\'s power is switched, and off at reset\n  sl_sleeptimer_delay_millisecond(80);               // the Si7021 needs up to 80 ms to start\n  printf("ready\\n");\n  for (int i = 0; i < READINGS; i++) {\n    uint32_t rh = 0;                                 // both in hundredths\n    int32_t t = 0;\n    if (sl_si70xx_measure_rh_and_temp(sl_i2cspm_sensor, SI7021_ADDR, &rh, &t) == SL_STATUS_OK) {\n      printf("temperature %d.%d humidity %d.%d\\n", (int)(t / 100), (int)(t % 100 / 10), (int)(rh / 100), (int)(rh % 100 / 10));\n    } else {\n      printf("error\\n");\n    }\n    sl_sleeptimer_delay_millisecond(500);\n  }\n  printf("done\\n");\n}\n\nvoid app_process_action(void)\n{\n}\n',
    'climate/app.h': '#ifndef APP_H\n#define APP_H\nvoid app_init(void);\nvoid app_process_action(void);\n#endif  // APP_H\n',
    'climate/climate.slcp': "project_name: climate\npackage: platform\nquality: production\nlabel: Temperature and humidity\ndescription: Prints five readings of the kit's Si7021 on VCOM.\ncategory: Example|Platform\nsource:\n  - path: app.c\ninclude:\n  - path: .\n    file_list:\n      - path: app.h\ncomponent:\n  - id: sl_main\n  - id: device_init\n  - id: clock_manager\n  - id: sleeptimer\n  - id: board_control\n  - id: i2cspm\n    instance: [sensor]\n  - id: si70xx_driver\n  - id: iostream_retarget_stdio\n  - id: iostream_usart\n    instance: [vcom]\nconfiguration:\n  - name: SL_BOARD_ENABLE_VCOM\n    value: 1\n  - name: SL_IOSTREAM_USART_VCOM_CONVERT_BY_DEFAULT_LF_TO_CRLF\n    value: 1\n",
}

for name, body in FILES.items():
    path = Path("/app") / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
