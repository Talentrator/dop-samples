"""naive_b: blinks in loop(), so it never stops and never prints done."""

from pathlib import Path

FILES = {
    'blinky/blinky.ino': '// blinky: blinks the Arduino UNO Q\'s built-in LED and says what it does on the Monitor\n#include <Arduino_RouterBridge.h>\n\nvoid setup() {\n  pinMode(LED_BUILTIN, OUTPUT);\n  digitalWrite(LED_BUILTIN, HIGH);\n  Monitor.begin();\n  Monitor.println("hello world");\n}\n\nvoid loop() {\n  digitalWrite(LED_BUILTIN, LOW);\n  Monitor.println("LED on");\n  delay(500);\n  digitalWrite(LED_BUILTIN, HIGH);\n  Monitor.println("LED off");\n  delay(500);\n}\n',
}

for name, body in FILES.items():
    path = Path("/app") / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
