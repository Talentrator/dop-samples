/* RISC-V side: waits for a number N in mail0, counts the primes up to N, answers in mail1 */
#include "mxc_device.h"
#include "sema_regs.h"

int main(void)
{
    while (1) {
        unsigned n = MXC_SEMA->mail0, count = 0;
        if (n == 0) continue;
        MXC_SEMA->mail0 = 0;
        for (unsigned i = 2; i <= n; i++) {
            unsigned d = 2;
            while (d * d <= i && i % d) d++;
            count += d * d > i;
        }
        MXC_SEMA->mail1 = count + 1;
    }
}
