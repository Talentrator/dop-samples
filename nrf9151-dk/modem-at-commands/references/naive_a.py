"""naive_a: prints only OK or ERROR, not the information line the modem sends before it."""

from pathlib import Path

FILES = {
    'modem/CMakeLists.txt': 'cmake_minimum_required(VERSION 3.20.0)\nfind_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})\nproject(modem)\ntarget_sources(app PRIVATE src/main.c)\n',
    'modem/boards/nrf9151dk_nrf9151_ns.overlay': '/* No bootloader: TF-M starts at address 0 */\n#include <samples/cellular/nrf91_no_bootloader_partitions.dtsi>\n#include <samples/cellular/nrf91_sram_partitions.dtsi>\n',
    'modem/prj.conf': 'CONFIG_TFM_PROFILE_TYPE_MINIMAL=y\nCONFIG_CONSOLE_SUBSYS=y\nCONFIG_CONSOLE_GETCHAR=y\nCONFIG_CONSOLE_GETCHAR_BUFSIZE=256\nCONFIG_NETWORKING=y\nCONFIG_NET_NATIVE=n\nCONFIG_NET_SOCKETS=y\nCONFIG_NET_SOCKETS_OFFLOAD=y\nCONFIG_NRF_MODEM_LIB=y\nCONFIG_MAIN_STACK_SIZE=3072\nCONFIG_HEAP_MEM_POOL_SIZE=16384\n',
    'modem/src/main.c': '/* modem: passes AT commands from the console to the LTE modem and prints its replies */\n#include <stdio.h>\n#include <string.h>\n#include <zephyr/console/console.h>\n#include <zephyr/kernel.h>\n#include <modem/nrf_modem_lib.h>\n#include <nrf_modem_at.h>\n\nint main(void)\n{\n\tstatic char line[128], reply[512];\n\tsize_t n = 0;\n\n\tconsole_init();\n\tif (nrf_modem_lib_init()) {\n\t\tprintk("no modem\\n");\n\t\treturn 0;\n\t}\n\tprintk("ready\\n");\n\n\tfor (;;) {\n\t\tchar c = console_getchar();\n\n\t\tif (c != \'\\n\') {\n\t\t\tif (n < sizeof(line) - 1) {\n\t\t\t\tline[n++] = c;\n\t\t\t}\n\t\t\tcontinue;\n\t\t}\n\t\tline[n] = 0;\n\t\tn = 0;\n\t\t/* below 0: the command never reached the modem. Above 0: the modem said ERROR, and reply holds it */\n\t\tstrcpy(reply, nrf_modem_at_printf("%s", line) ? "ERROR\\r\\n" : "OK\\r\\n");\n\t\tprintk("%s", reply);\n\t}\n}\n',
}

for name, body in FILES.items():
    path = Path("/app") / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
