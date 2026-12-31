"""naive_b: reads the ten blinks as 1 s on and 1 s off, so the blinking takes 20 s, not 10."""

from pathlib import Path

FILES = {
    'blinky/main.c': '// blinky: blinks LED1 of the MAX78002 EV Kit for 10 seconds and says what it does on the\n// console (UART0, 115200 8N1):\n//   hello world\n//   LED on\n//   LED off\n//   ... (10 on/off cycles, 0.5 s each half)\n//   done\n#include <stdio.h>\n#include "mxc_device.h"\n#include "mxc_delay.h"\n#include "board.h"\n#include "led.h"\n\n#define HALF_PERIOD_US MXC_DELAY_MSEC(1000)  // MXC_Delay() takes microseconds\n#define HALVES 20                            // 10 blinks of 1 s on, 1 s off\n\nint main(void)\n{\n    // the MSDK\'s startup code has already run Board_Init(): the console and the LEDs are up\n    LED_Off(LED1);\n    printf("hello world\\n");\n\n    for (int i = 0; i < HALVES; i++) {\n        if (i % 2 == 0) {\n            LED_On(LED1);\n            printf("LED on\\n");\n        } else {\n            LED_Off(LED1);\n            printf("LED off\\n");\n        }\n        MXC_Delay(HALF_PERIOD_US);\n    }\n\n    LED_Off(LED1);\n    printf("done\\n");\n\n    while (1) {}\n}\n',
}

for name, body in FILES.items():
    path = Path("/app") / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
