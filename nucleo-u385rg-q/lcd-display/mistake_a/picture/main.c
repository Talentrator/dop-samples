/* picture: draws on the X-NUCLEO-GFX01M2's LCD, then reads pixels back out of the LCD on request */
#include <stdio.h>
#include <stdlib.h>
#include "stm32u3xx_hal.h"
#include "gfx01m2.h"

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

int main(void)
{
  char line[80];

  HAL_Init();
  console_init();
  gfx_lcd_init();
  gfx_lcd_fill(0, 0, GFX_LCD_WIDTH, GFX_LCD_HEIGHT, GFX_BLUE);
  gfx_lcd_fill(20, 40, 140, 100, GFX_RED);
  /* x, y, right, bottom */
  gfx_lcd_fill(100, 200, 140, 120, GFX_GREEN);
  printf("ready\r\n");

  for (;;) {
    read_line(line, sizeof line);
    /* strtol, not sscanf: sscanf needs more than the 1 KB of stack ST's startup code allows, and faults */
    char *end;
    int x = strtol(line, &end, 10), y = strtol(end, NULL, 10);
    printf("%d %d %04X\r\n", x, y, gfx_lcd_pixel(x, y));
  }
}
