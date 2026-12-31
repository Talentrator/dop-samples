"""naive_a: 1 s in each half instead of 0.5 s, so the blinking takes 20 s."""

from pathlib import Path

FILES = {
    'blinky/blinky.ino': '// blinky: blinks the Arduino UNO Q\'s built-in LED for 10 seconds and says what it does on the Monitor\n#include <Arduino_RouterBridge.h>\n\nvoid setup() {\n  pinMode(LED_BUILTIN, OUTPUT);\n  digitalWrite(LED_BUILTIN, HIGH);         // off: the LED lights when its pin is low\n  Monitor.begin();\n  Monitor.println("hello world");\n  for (int i = 0; i < 10; i++) {\n    digitalWrite(LED_BUILTIN, LOW);\n    Monitor.println("LED on");\n    delay(1000);\n    digitalWrite(LED_BUILTIN, HIGH);\n    Monitor.println("LED off");\n    delay(1000);\n  }\n  Monitor.println("done");\n}\n\nvoid loop() {}\n',
}

for name, body in FILES.items():
    path = Path("/app") / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
