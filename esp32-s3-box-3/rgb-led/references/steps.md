1. Set up three LEDC PWM channels at 10 bits on the LED's pins. The common wire is ground, so high lights the LED.
2. Turn each percentage into a 10-bit duty.
3. Enable the pins' inputs too, and sample each one many times over whole PWM periods.
4. Print the share of samples that were high, as a percentage.
