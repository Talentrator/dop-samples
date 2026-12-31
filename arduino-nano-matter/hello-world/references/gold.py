"""The correct answer."""

from pathlib import Path

FILES = {
    'hello_blink/hello_blink.ino': '// Arduino Nano Matter: prints "Hello World" on the Serial console, then switches\n// its RGB LED between red, green and blue every 500 ms for 10 seconds, printing\n// each colour as it lights it, and finally turns the LED off and prints "done".\n//\n// The Nano Matter\'s RGB LED is three LEDs in one package (LEDR, LEDG, LEDB),\n// lit when their pin is LOW (LED_BUILTIN_ACTIVE). Serial goes through the\n// board\'s USB controller to the computer\'s serial port.\n\nconst unsigned long RUN_MS = 10000;\nconst unsigned long STEP_MS = 500;\n\nstruct Led { pin_size_t pin; const char *name; };\nconst Led LEDS[] = {{LEDR, "red"}, {LEDG, "green"}, {LEDB, "blue"}};\nconst int N_LEDS = sizeof(LEDS) / sizeof(LEDS[0]);\n\nvoid allOff() {\n  for (const Led &l : LEDS) digitalWrite(l.pin, LED_BUILTIN_INACTIVE);\n}\n\nvoid setup() {\n  for (const Led &l : LEDS) pinMode(l.pin, OUTPUT);\n  allOff();\n  Serial.begin(115200);\n\n  Serial.println("Hello World");\n\n  const int steps = RUN_MS / STEP_MS;      // 20 steps of 500 ms = 10 s\n  unsigned long next = millis();\n  for (int i = 0; i < steps; i++) {\n    const Led &l = LEDS[i % N_LEDS];\n    allOff();\n    digitalWrite(l.pin, LED_BUILTIN_ACTIVE);\n    Serial.println(l.name);\n    next += STEP_MS;\n    while ((long)(millis() - next) < 0) delay(1);\n  }\n\n  allOff();\n  Serial.println("done");\n}\n\nvoid loop() {\n}\n',
}

for name, body in FILES.items():
    path = Path("/app") / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
