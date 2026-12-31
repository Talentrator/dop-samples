// Arduino Nano Matter: prints "Hello World" on the Serial console, then switches
// its RGB LED between red, green and blue every 500 ms for 10 seconds, printing
// each colour as it lights it, and finally turns the LED off and prints "done".
//
// The Nano Matter's RGB LED is three LEDs in one package (LEDR, LEDG, LEDB),
// lit when their pin is LOW (LED_BUILTIN_ACTIVE). Serial goes through the
// board's USB controller to the computer's serial port.

const unsigned long RUN_MS = 10000;
const unsigned long STEP_MS = 500;

struct Led { pin_size_t pin; const char *name; };
const Led LEDS[] = {{LEDR, "red"}, {LEDG, "green"}, {LEDB, "blue"}};
const int N_LEDS = sizeof(LEDS) / sizeof(LEDS[0]);

void allOff() {
  for (const Led &l : LEDS) digitalWrite(l.pin, LED_BUILTIN_INACTIVE);
}

void setup() {
  for (const Led &l : LEDS) pinMode(l.pin, OUTPUT);
  allOff();
  Serial.begin(115200);

  Serial.println("Hello World");

  const int steps = RUN_MS / STEP_MS;      // 20 steps of 500 ms = 10 s
  unsigned long next = millis();
  for (int i = 0; i < steps; i++) {
    const Led &l = LEDS[i % N_LEDS];
    allOff();
    digitalWrite(l.pin, LED_BUILTIN_ACTIVE);
    Serial.println(l.name);
    next += STEP_MS;
    while ((long)(millis() - next) < 0) delay(1);
  }

  allOff();
  Serial.println("done");
}

void loop() {
}
