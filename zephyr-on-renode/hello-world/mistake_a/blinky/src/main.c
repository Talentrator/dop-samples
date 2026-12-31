/* blinky: blinks the nRF52840 DK's LED1 for 10 seconds and says hello */
#include <zephyr/kernel.h>
#include <zephyr/drivers/gpio.h>

static const struct gpio_dt_spec led = GPIO_DT_SPEC_GET(DT_ALIAS(led0), gpios);

int main(void)
{
	gpio_pin_configure_dt(&led, GPIO_OUTPUT_INACTIVE);
	printk("hello world\n");
	for (int i = 0; i < 10; i++) {
		gpio_pin_set_dt(&led, 1);
		k_msleep(1000);
		gpio_pin_set_dt(&led, 0);
		k_msleep(1000);
	}
	printk("done\n");
	return 0;
}
