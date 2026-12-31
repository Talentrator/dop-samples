// Hello World, then red, green and blue in turn, ten times over, then off.

void setup() {
  pinMode(LEDR, OUTPUT);
  pinMode(LEDG, OUTPUT);
  pinMode(LEDB, OUTPUT);
  digitalWrite(LEDR, HIGH);
  digitalWrite(LEDG, HIGH);
  digitalWrite(LEDB, HIGH);
  Serial.begin(115200);
  Serial.println("Hello World");

  for (int i = 0; i < 10; i++) {
    digitalWrite(LEDR, LOW);
    Serial.println("red");
    delay(500);
    digitalWrite(LEDR, HIGH);

    digitalWrite(LEDG, LOW);
    Serial.println("green");
    delay(500);
    digitalWrite(LEDG, HIGH);

    digitalWrite(LEDB, LOW);
    Serial.println("blue");
    delay(500);
    digitalWrite(LEDB, HIGH);
  }
  Serial.println("done");
}

void loop() {
}
