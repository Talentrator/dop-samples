/* blinky: blinks the NUCLEO-H503RB's green LED LD2 for 10 seconds and says what it does on the
 * ST-LINK virtual COM port (USART3, 115200 8N1):
 *   hello world
 *   LED on
 *   LED off
 *   ... (10 on/off cycles, 0.5 s each half)
 *   done */
#include <stdio.h>
#include "stm32h5xx_hal.h"

#define HALF_PERIOD_MS  1000
#define BLINK_MS        20000

/* NUCLEO-H503RB: VCOM on USART3 (TX PA4, RX PA3, AF13); LD2 green on PA5, active high.
 * Runs on the reset clock, the 32 MHz HSI. */
#define LED_PORT  GPIOA
#define LED_PIN   GPIO_PIN_5
#define LED_ON    GPIO_PIN_SET
#define LED_OFF   GPIO_PIN_RESET

static UART_HandleTypeDef huart3;

/* printf -> _write (the SDK's syscalls.c) -> __io_putchar -> USART3 */
int __io_putchar(int ch)
{
  uint8_t c = (uint8_t)ch;
  HAL_UART_Transmit(&huart3, &c, 1, HAL_MAX_DELAY);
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

static void console_init(void)
{
  GPIO_InitTypeDef gpio = {0};

  __HAL_RCC_USART3_CLK_ENABLE();
  __HAL_RCC_GPIOA_CLK_ENABLE();
  gpio.Mode = GPIO_MODE_AF_PP;
  gpio.Pull = GPIO_PULLUP;
  gpio.Speed = GPIO_SPEED_FREQ_LOW;
  gpio.Pin = GPIO_PIN_4 | GPIO_PIN_3;     /* TX, RX */
  gpio.Alternate = GPIO_AF13_USART3;
  HAL_GPIO_Init(GPIOA, &gpio);

  huart3.Instance = USART3;
  huart3.Init.BaudRate = 115200;
  huart3.Init.WordLength = UART_WORDLENGTH_8B;
  huart3.Init.StopBits = UART_STOPBITS_1;
  huart3.Init.Parity = UART_PARITY_NONE;
  huart3.Init.Mode = UART_MODE_TX_RX;
  huart3.Init.HwFlowCtl = UART_HWCONTROL_NONE;
  huart3.Init.OverSampling = UART_OVERSAMPLING_16;
  if (HAL_UART_Init(&huart3) != HAL_OK) fail();
}

static void led_init(void)
{
  GPIO_InitTypeDef gpio = {0};

  __HAL_RCC_GPIOA_CLK_ENABLE();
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
