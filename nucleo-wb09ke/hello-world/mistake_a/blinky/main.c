/* blinky: blinks the NUCLEO-WB09KE's blue LED LD1 for 10 seconds and says what it does on the
 * ST-LINK virtual COM port (USART1, 115200 8N1):
 *   hello world
 *   LED on
 *   LED off
 *   ... (10 on/off cycles, 0.5 s each half)
 *   done */
#include <stdio.h>
#include "stm32wb0x_hal.h"

#define HALF_PERIOD_MS  1000
#define BLINK_MS        20000

/* NUCLEO-WB09KE: VCOM on USART1 (TX PA1 AF2, RX PB0 AF0); LD1 blue on PB1, active low */
#define LED_PORT  GPIOB
#define LED_PIN   GPIO_PIN_1
#define LED_ON    GPIO_PIN_RESET
#define LED_OFF   GPIO_PIN_SET

static UART_HandleTypeDef huart1;

/* printf -> _write (the SDK's syscalls.c) -> __io_putchar -> USART1 */
int __io_putchar(int ch)
{
  uint8_t c = (uint8_t)ch;
  HAL_UART_Transmit(&huart1, &c, 1, HAL_MAX_DELAY);
  return ch;
}

void SysTick_Handler(void)
{
  HAL_IncTick();
}

static void fail(void)
{
  __disable_irq();
  for (;;) {}
}

/* 64 MHz from the 32 MHz HSE, as STM32CubeMX sets the NUCLEO-WB09KE up */
static void clock_init(void)
{
  RCC_OscInitTypeDef osc = {0};
  RCC_ClkInitTypeDef clk = {0};
  RCC_PeriphCLKInitTypeDef periph = {0};

  osc.OscillatorType = RCC_OSCILLATORTYPE_HSE;
  osc.HSEState = RCC_HSE_ON;
  if (HAL_RCC_OscConfig(&osc) != HAL_OK) fail();
  clk.SYSCLKSource = RCC_SYSCLKSOURCE_RC64MPLL;
  clk.SYSCLKDivider = RCC_RC64MPLL_DIV1;
  if (HAL_RCC_ClockConfig(&clk, FLASH_WAIT_STATES_1) != HAL_OK) fail();
  periph.PeriphClockSelection = RCC_PERIPHCLK_SMPS;
  periph.SmpsDivSelection = RCC_SMPSCLK_DIV4;
  if (HAL_RCCEx_PeriphCLKConfig(&periph) != HAL_OK) fail();
}

static void console_init(void)
{
  GPIO_InitTypeDef gpio = {0};

  __HAL_RCC_USART1_CLK_ENABLE();
  __HAL_RCC_GPIOA_CLK_ENABLE();
  __HAL_RCC_GPIOB_CLK_ENABLE();
  gpio.Mode = GPIO_MODE_AF_PP;
  gpio.Pull = GPIO_PULLUP;
  gpio.Speed = GPIO_SPEED_FREQ_LOW;
  gpio.Pin = GPIO_PIN_1;                   /* TX */
  gpio.Alternate = GPIO_AF2_USART1;
  HAL_GPIO_Init(GPIOA, &gpio);
  gpio.Pin = GPIO_PIN_0;                   /* RX */
  gpio.Alternate = GPIO_AF0_USART1;
  HAL_GPIO_Init(GPIOB, &gpio);

  huart1.Instance = USART1;
  huart1.Init.BaudRate = 115200;
  huart1.Init.WordLength = UART_WORDLENGTH_8B;
  huart1.Init.StopBits = UART_STOPBITS_1;
  huart1.Init.Parity = UART_PARITY_NONE;
  huart1.Init.Mode = UART_MODE_TX_RX;
  huart1.Init.HwFlowCtl = UART_HWCONTROL_NONE;
  huart1.Init.OverSampling = UART_OVERSAMPLING_16;
  huart1.Init.OneBitSampling = UART_ONE_BIT_SAMPLE_DISABLE;
  huart1.Init.ClockPrescaler = UART_PRESCALER_DIV1;
  huart1.AdvancedInit.AdvFeatureInit = UART_ADVFEATURE_NO_INIT;
  if (HAL_UART_Init(&huart1) != HAL_OK) fail();
}

static void led_init(void)
{
  GPIO_InitTypeDef gpio = {0};

  __HAL_RCC_GPIOB_CLK_ENABLE();
  HAL_GPIO_WritePin(LED_PORT, LED_PIN, LED_OFF);
  gpio.Pin = LED_PIN;
  gpio.Mode = GPIO_MODE_OUTPUT_PP;
  gpio.Pull = GPIO_NOPULL;
  gpio.Speed = GPIO_SPEED_FREQ_LOW;
  HAL_GPIO_Init(LED_PORT, &gpio);
}

int main(void)
{
  HAL_Init();
  clock_init();
  console_init();
  led_init();

  printf("hello world\r\n");
  for (int t = 0; t < BLINK_MS; t += HALF_PERIOD_MS) {
    int on = (t / HALF_PERIOD_MS) % 2 == 0;
    HAL_GPIO_WritePin(LED_PORT, LED_PIN, on ? LED_ON : LED_OFF);
    printf("LED %s\r\n", on ? "on" : "off");
    HAL_Delay(HALF_PERIOD_MS);
  }
  HAL_GPIO_WritePin(LED_PORT, LED_PIN, LED_OFF);
  printf("done\r\n");

  for (;;) {
    HAL_Delay(1000);
  }
}
