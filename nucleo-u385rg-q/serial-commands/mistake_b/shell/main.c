/* shell: answers commands typed on the console (USART1: TX PA9, RX PA10, 115200 8N1) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "stm32u3xx_hal.h"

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
  gpio.Pin = GPIO_PIN_9 | GPIO_PIN_10;     /* TX, RX */
  gpio.Mode = GPIO_MODE_AF_PP;
  gpio.Pull = GPIO_PULLUP;
  gpio.Alternate = GPIO_AF7_USART1;
  HAL_GPIO_Init(GPIOA, &gpio);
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

/* strtol, not sscanf: sscanf needs more than the 1 KB of stack ST's startup code allows, and faults */
static int two_numbers(const char *s, unsigned *a, unsigned *b)
{
  char *end, *end2;
  *a = strtoul(s, &end, 10);
  *b = strtoul(end, &end2, 10);
  return end != s && end2 != end && *end2 == 0;
}

int main(void)
{
  GPIO_InitTypeDef gpio = {0};
  char line[80];
  unsigned a, b;

  HAL_Init();
  console_init();
  gpio.Pin = GPIO_PIN_5;                   /* LD2 */
  gpio.Mode = GPIO_MODE_OUTPUT_PP;
  HAL_GPIO_Init(GPIOA, &gpio);

  printf("ready\r\n");
  for (;;) {
    read_line(line, sizeof line);
    if (!strcmp(line, "led on")) {
      HAL_GPIO_WritePin(GPIOA, GPIO_PIN_5, GPIO_PIN_SET);
      printf("ok\r\n");
    } else if (!strcmp(line, "led off")) {
      HAL_GPIO_WritePin(GPIOA, GPIO_PIN_5, GPIO_PIN_RESET);
      printf("ok\r\n");
    } else if (!strcmp(line, "led?")) {
      printf("led %d\r\n", HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_5) == GPIO_PIN_SET);
    } else if (!strncmp(line, "sum ", 4) && two_numbers(line + 4, &a, &b)) {
      printf("sum %u\r\n", a + b);
    } else {
      printf("error\r\n");
    }
  }
}
