// blinky: blinks the Arduino UNO Q's built-in LED for 10 seconds and says what it does on the Monitor
#include <Arduino_RouterBridge.h>

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  digitalWrite(LED_BUILTIN, HIGH);         // off: the LED lights when its pin is low
  Monitor.begin();
  Monitor.println("hello world");
  for (int i = 0; i < 10; i++) {
    digitalWrite(LED_BUILTIN, LOW);
    Monitor.println("LED on");
    delay(1000);
    digitalWrite(LED_BUILTIN, HIGH);
    Monitor.println("LED off");
    delay(1000);
  }
  Monitor.println("done");
}

void loop() {}
