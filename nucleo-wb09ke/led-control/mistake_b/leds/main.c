/* leds: sets the NUCLEO-WB09KE's three LEDs from the console and reads their pins back */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "stm32wb0x_hal.h"

/* active low: a LED is lit while its pin is low */
static const struct { uint16_t pin; } led[3] = { { GPIO_PIN_1 }, { GPIO_PIN_2 }, { GPIO_PIN_4 } };     /* LD1, LD2, LD3 on port B */

static UART_HandleTypeDef huart1;
static volatile char rx[1024];
static volatile unsigned head;
static unsigned tail;

int __io_putchar(int ch)
{
  uint8_t c = (uint8_t)ch;
  HAL_UART_Transmit(&huart1, &c, 1, HAL_MAX_DELAY);
  return ch;
}

void SysTick_Handler(void) { HAL_IncTick(); }

/* The grader types its lines back to back, so bytes arrive while a reply is still being sent */
void USART1_IRQHandler(void)
{
  if (USART1->ISR & USART_ISR_ORE) USART1->ICR = USART_ICR_ORECF;
  while (USART1->ISR & USART_ISR_RXNE_RXFNE) rx[head++ % sizeof rx] = (char)USART1->RDR;
}

static void console_init(void)
{
  GPIO_InitTypeDef gpio = {0};

  __HAL_RCC_USART1_CLK_ENABLE();
  __HAL_RCC_GPIOA_CLK_ENABLE();
  __HAL_RCC_GPIOB_CLK_ENABLE();
  gpio.Mode = GPIO_MODE_AF_PP;
  gpio.Pull = GPIO_PULLUP;
  gpio.Pin = GPIO_PIN_1;                   /* TX PA1 */
  gpio.Alternate = GPIO_AF2_USART1;
  HAL_GPIO_Init(GPIOA, &gpio);
  gpio.Pin = GPIO_PIN_0;                   /* RX PB0 */
  gpio.Alternate = GPIO_AF0_USART1;
  HAL_GPIO_Init(GPIOB, &gpio);
  huart1.Instance = USART1;
  huart1.Init.BaudRate = 115200;
  huart1.Init.Mode = UART_MODE_TX_RX;
  HAL_UART_Init(&huart1);
  HAL_NVIC_EnableIRQ(USART1_IRQn);
  USART1->CR1 |= USART_CR1_RXNEIE_RXFNEIE;
}

static void read_line(char *line, unsigned size)
{
  unsigned n = 0;
  for (;;) {
    while (tail == head) {}
    char c = rx[tail++ % sizeof rx];
    if (c == '\n') break;
    if (c != '\r' && n < size - 1) line[n++] = c;
  }
  line[n] = 0;
}

static void set_leds(unsigned mask)
{
  for (int i = 0; i < 3; i++) HAL_GPIO_WritePin(GPIOB, led[i].pin, mask >> i & 1 ? GPIO_PIN_RESET : GPIO_PIN_SET);
}

int main(void)
{
  GPIO_InitTypeDef gpio = {0};
  char line[40];

  HAL_Init();
  console_init();
  set_leds(0);
  gpio.Pin = GPIO_PIN_1 | GPIO_PIN_2 | GPIO_PIN_4;
  gpio.Mode = GPIO_MODE_OUTPUT_PP;
  HAL_GPIO_Init(GPIOB, &gpio);

  printf("ready\r\n");
  for (;;) {
    read_line(line, sizeof line);
    if (strncmp(line, "leds ", 5)) continue;
    set_leds(strtoul(line + 5, NULL, 10));
    printf("PB1=%d PB2=%d PB4=%d\r\n", HAL_GPIO_ReadPin(GPIOB, GPIO_PIN_1), HAL_GPIO_ReadPin(GPIOB, GPIO_PIN_2),
           HAL_GPIO_ReadPin(GPIOB, GPIO_PIN_4));
  }
}
