// blinky: blinks LED1 of the nRF52840 DK (led0) for 10 seconds and says what it does on the console:
//   hello world
//   LED on
//   LED off
//   ... (10 on/off cycles, 0.5 s each half)
//   done
#include <zephyr/kernel.h>
#include <zephyr/drivers/gpio.h>

#define HALVES 20               // 10 s

static const struct gpio_dt_spec led = GPIO_DT_SPEC_GET(DT_ALIAS(led0), gpios);

int main(void)
{
	gpio_pin_configure_dt(&led, GPIO_OUTPUT_INACTIVE);
	printk("hello world\n");

	for (int i = 0; i < HALVES; i++) {
		int on = i % 2 == 0;

		gpio_pin_set_dt(&led, on);
		printk(on ? "LED on\n" : "LED off\n");
		k_msleep(1000);
	}

	gpio_pin_set_dt(&led, 0);
	printk("done\n");
	return 0;               // the kernel's idle thread keeps running
}
