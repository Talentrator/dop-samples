// blinky: blinks the Arduino UNO Q's built-in LED and says what it does on the Monitor
#include <Arduino_RouterBridge.h>

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  digitalWrite(LED_BUILTIN, HIGH);
  Monitor.begin();
  Monitor.println("hello world");
}

void loop() {
  digitalWrite(LED_BUILTIN, LOW);
  Monitor.println("LED on");
  delay(500);
  digitalWrite(LED_BUILTIN, HIGH);
  Monitor.println("LED off");
  delay(500);
}
