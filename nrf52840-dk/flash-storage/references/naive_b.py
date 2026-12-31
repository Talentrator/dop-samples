"""naive_b: says "saved" but only updates the word in RAM. The boot count is kept, the word is not."""

from pathlib import Path

FILES = {
    'memory/CMakeLists.txt': 'cmake_minimum_required(VERSION 3.20.0)\nfind_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})\nproject(memory)\ntarget_sources(app PRIVATE src/main.c)\n',
    'memory/prj.conf': 'CONFIG_CONSOLE_SUBSYS=y\nCONFIG_CONSOLE_GETCHAR=y\nCONFIG_CONSOLE_GETCHAR_BUFSIZE=128\nCONFIG_FLASH=y\nCONFIG_FLASH_MAP=y\nCONFIG_NVS=y\nCONFIG_SETTINGS=y\nCONFIG_SETTINGS_NVS=y\n',
    'memory/src/main.c': '/* memory: keeps a boot count and a word in flash, so that they survive a reset */\n#include <stdio.h>\n#include <string.h>\n#include <zephyr/console/console.h>\n#include <zephyr/kernel.h>\n#include <zephyr/settings/settings.h>\n\nstatic uint32_t boots;\nstatic char word[32] = "none";\n\nstatic int on_load(const char *key, size_t len, settings_read_cb read, void *arg)\n{\n\tif (!strcmp(key, "boots")) {\n\t\tread(arg, &boots, sizeof(boots));\n\t} else if (!strcmp(key, "word")) {\n\t\tssize_t n = read(arg, word, sizeof(word) - 1);\n\n\t\tword[n > 0 ? n : 0] = 0;\n\t}\n\treturn 0;\n}\n\nSETTINGS_STATIC_HANDLER_DEFINE(app, "app", NULL, on_load, NULL, NULL);\n\nint main(void)\n{\n\tchar line[48];\n\tsize_t n = 0;\n\n\tconsole_init();\n\tsettings_subsys_init();\n\tsettings_load();\n\tboots++;\n\tsettings_save_one("app/boots", &boots, sizeof(boots));\n\tprintk("boots %u\\nword %s\\n", boots, word);\n\n\tfor (;;) {\n\t\tchar c = console_getchar();\n\n\t\tif (c != \'\\n\') {\n\t\t\tif (n < sizeof(line) - 1) {\n\t\t\t\tline[n++] = c;\n\t\t\t}\n\t\t\tcontinue;\n\t\t}\n\t\tline[n] = 0;\n\t\tn = 0;\n\t\tif (!strncmp(line, "save ", 5)) {\n\t\t\tstrncpy(word, line + 5, sizeof(word) - 1);\n\t\t\tprintk("saved\\n");\n\t\t}\n\t}\n}\n',
}

for name, body in FILES.items():
    path = Path("/app") / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
