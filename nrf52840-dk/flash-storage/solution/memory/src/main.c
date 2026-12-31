/* memory: keeps a boot count and a word in flash, so that they survive a reset */
#include <stdio.h>
#include <string.h>
#include <zephyr/console/console.h>
#include <zephyr/kernel.h>
#include <zephyr/settings/settings.h>

static uint32_t boots;
static char word[32] = "none";

static int on_load(const char *key, size_t len, settings_read_cb read, void *arg)
{
	if (!strcmp(key, "boots")) {
		read(arg, &boots, sizeof(boots));
	} else if (!strcmp(key, "word")) {
		ssize_t n = read(arg, word, sizeof(word) - 1);

		word[n > 0 ? n : 0] = 0;
	}
	return 0;
}

SETTINGS_STATIC_HANDLER_DEFINE(app, "app", NULL, on_load, NULL, NULL);

int main(void)
{
	char line[48];
	size_t n = 0;

	console_init();
	settings_subsys_init();
	settings_load();
	boots++;
	settings_save_one("app/boots", &boots, sizeof(boots));
	printk("boots %u\nword %s\n", boots, word);

	for (;;) {
		char c = console_getchar();

		if (c != '\n') {
			if (n < sizeof(line) - 1) {
				line[n++] = c;
			}
			continue;
		}
		line[n] = 0;
		n = 0;
		if (!strncmp(line, "save ", 5)) {
			strncpy(word, line + 5, sizeof(word) - 1);
			settings_save_one("app/word", word, strlen(word));
			printk("saved\n");
		}
	}
}
