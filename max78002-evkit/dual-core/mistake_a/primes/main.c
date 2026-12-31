/* Everything on the Arm core */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "mxc_device.h"
#include "mxc_sys.h"
#include "sema_regs.h"
#include "uart.h"

int main(void)
{
    char line[40];
    unsigned n = 0, asked = 0;

    /* the two cores talk through the semaphore block's mailboxes: mail0 to the RISC-V, mail1 back */
    MXC_SYS_ClockEnable(MXC_SYS_PERIPH_CLOCK_SMPHR);
    MXC_SEMA->mail0 = 0;
    MXC_SEMA->mail1 = 0;
    printf("ready\n");

    while (1) {
        if (asked && MXC_SEMA->mail1) {
            printf("primes %u\n", (unsigned)MXC_SEMA->mail1 - 1);    /* 1 more than the count, so 0 is "not yet" */
            asked = 0;
            MXC_SEMA->mail1 = 0;
        }
        if (MXC_UART_GetRXFIFOAvailable(MXC_UART0) == 0) continue;
        char c = (char)MXC_UART_ReadCharacterRaw(MXC_UART0);
        if (c != '\n') {
            if (n < sizeof line - 1) line[n++] = c;
            continue;
        }
        line[n] = 0;
        n = 0;
        if (!strcmp(line, "ping")) {
            printf("pong\n");
        } else if (!strncmp(line, "primes ", 7)) {
            unsigned max = strtoul(line + 7, NULL, 10), count = 0;
            for (unsigned i = 2; i <= max; i++) {
                unsigned d = 2;
                while (d * d <= i && i % d) d++;
                count += d * d > i;
            }
            printf("primes %u\n", count);
        }
    }
}
