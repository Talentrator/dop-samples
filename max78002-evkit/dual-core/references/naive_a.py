"""naive_a: counts on the Arm core, so ping gets no answer until the count is finished."""

from pathlib import Path

FILES = {
    'primes/main.c': '/* Everything on the Arm core */\n#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n#include "mxc_device.h"\n#include "mxc_sys.h"\n#include "sema_regs.h"\n#include "uart.h"\n\nint main(void)\n{\n    char line[40];\n    unsigned n = 0, asked = 0;\n\n    /* the two cores talk through the semaphore block\'s mailboxes: mail0 to the RISC-V, mail1 back */\n    MXC_SYS_ClockEnable(MXC_SYS_PERIPH_CLOCK_SMPHR);\n    MXC_SEMA->mail0 = 0;\n    MXC_SEMA->mail1 = 0;\n    printf("ready\\n");\n\n    while (1) {\n        if (asked && MXC_SEMA->mail1) {\n            printf("primes %u\\n", (unsigned)MXC_SEMA->mail1 - 1);    /* 1 more than the count, so 0 is "not yet" */\n            asked = 0;\n            MXC_SEMA->mail1 = 0;\n        }\n        if (MXC_UART_GetRXFIFOAvailable(MXC_UART0) == 0) continue;\n        char c = (char)MXC_UART_ReadCharacterRaw(MXC_UART0);\n        if (c != \'\\n\') {\n            if (n < sizeof line - 1) line[n++] = c;\n            continue;\n        }\n        line[n] = 0;\n        n = 0;\n        if (!strcmp(line, "ping")) {\n            printf("pong\\n");\n        } else if (!strncmp(line, "primes ", 7)) {\n            unsigned max = strtoul(line + 7, NULL, 10), count = 0;\n            for (unsigned i = 2; i <= max; i++) {\n                unsigned d = 2;\n                while (d * d <= i && i % d) d++;\n                count += d * d > i;\n            }\n            printf("primes %u\\n", count);\n        }\n    }\n}\n',
    'primes/riscv/main.c': '/* RISC-V side: waits for a number N in mail0, counts the primes up to N, answers in mail1 */\n#include "mxc_device.h"\n#include "sema_regs.h"\n\nint main(void)\n{\n    while (1) {\n        unsigned n = MXC_SEMA->mail0, count = 0;\n        if (n == 0) continue;\n        MXC_SEMA->mail0 = 0;\n        for (unsigned i = 2; i <= n; i++) {\n            unsigned d = 2;\n            while (d * d <= i && i % d) d++;\n            count += d * d > i;\n        }\n        MXC_SEMA->mail1 = count + 1;\n    }\n}\n',
    'primes/riscv/project.mk': '# empty: the defaults are fine\n',
}

for name, body in FILES.items():
    path = Path("/app") / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
