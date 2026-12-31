// shell: answers commands typed on the Arduino Nano Matter's USB serial port
String line;

void setup() {
  digitalWrite(LEDR, LED_BUILTIN_INACTIVE);
  pinMode(LEDR, OUTPUT);
  digitalWrite(LEDR, LED_BUILTIN_INACTIVE);
  Serial.begin(115200);
  Serial.println("ready");
}

// two whole numbers and nothing else
static bool twoNumbers(const char *s, long &a, long &b) {
  char *end, *end2;
  a = strtol(s, &end, 10);
  b = strtol(end, &end2, 10);
  return end != s && end2 != end && *end2 == 0;
}

static void answer(const String &cmd) {
  long a, b;
  if (cmd == "led on") {
    digitalWrite(LEDR, LED_BUILTIN_ACTIVE);        // lights when the pin is low
    Serial.println("ok");
  } else if (cmd == "led off") {
    digitalWrite(LEDR, LED_BUILTIN_INACTIVE);
    Serial.println("ok");
  } else if (cmd == "pin?") {
    Serial.println(digitalRead(LEDR) == HIGH ? "pin 1" : "pin 0");
  } else if (cmd.startsWith("sum ") && twoNumbers(cmd.c_str() + 4, a, b)) {
    Serial.print("sum ");
    Serial.println(a + b);
  } else {
    Serial.println("error");
  }
}

void loop() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n') {
      answer(line);
      line = "";
    } else {
      line += c;
    }
  }
}
