/* modem: passes AT commands from the console to the LTE modem and prints its replies */
#include <stdio.h>
#include <string.h>
#include <zephyr/console/console.h>
#include <zephyr/kernel.h>
#include <modem/nrf_modem_lib.h>
#include <nrf_modem_at.h>

int main(void)
{
	static char line[128], reply[512];
	size_t n = 0;

	console_init();
	if (nrf_modem_lib_init()) {
		printk("no modem\n");
		return 0;
	}
	printk("ready\n");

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
		/* below 0: the command never reached the modem. Above 0: the modem said ERROR, and reply holds it */
		if (nrf_modem_at_cmd(reply, sizeof(reply), "%s", line) < 0) {
			strcpy(reply, "ERROR\r\n");
		}
		printk("%s", reply);
	}
}
