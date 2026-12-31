// Hello World, then cycle the RGB LED every 500 ms; after 10 seconds, turn it off.

const int pins[] = {LEDR, LEDG, LEDB};
const char *names[] = {"red", "green", "blue"};
int n = 0;

void setup() {
  for (int p : pins) {
    pinMode(p, OUTPUT);
    digitalWrite(p, HIGH);
  }
  Serial.begin(115200);
  Serial.println("Hello World");
}

void loop() {
  if (millis() < 10000) {
    for (int p : pins) digitalWrite(p, HIGH);
    digitalWrite(pins[n % 3], LOW);
    Serial.println(names[n % 3]);
    n++;
    delay(500);
  } else {
    for (int p : pins) digitalWrite(p, HIGH);
    Serial.println("done");
    delay(500);
  }
}
