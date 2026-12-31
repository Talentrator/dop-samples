// blinky: blinks LED1 of the MAX78002 EV Kit for 10 seconds and says what it does on the
// console (UART0, 115200 8N1):
//   hello world
//   LED on
//   LED off
//   ... (10 on/off cycles, 0.5 s each half)
//   done
#include <stdio.h>
#include "mxc_device.h"
#include "mxc_delay.h"
#include "board.h"
#include "led.h"

#define HALF_PERIOD_US MXC_DELAY_MSEC(1000)  // MXC_Delay() takes microseconds
#define HALVES 20                            // 10 blinks of 1 s on, 1 s off

int main(void)
{
    // the MSDK's startup code has already run Board_Init(): the console and the LEDs are up
    LED_Off(LED1);
    printf("hello world\n");

    for (int i = 0; i < HALVES; i++) {
        if (i % 2 == 0) {
            LED_On(LED1);
            printf("LED on\n");
        } else {
            LED_Off(LED1);
            printf("LED off\n");
        }
        MXC_Delay(HALF_PERIOD_US);
    }

    LED_Off(LED1);
    printf("done\n");

    while (1) {}
}
