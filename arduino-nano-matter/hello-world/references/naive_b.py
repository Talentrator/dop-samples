"""naive_b: does the cycling in loop() against millis(), and never stops after 10 s: done is printed again every 500 ms forever."""

from pathlib import Path

FILES = {
    'hello_blink/hello_blink.ino': '// Hello World, then cycle the RGB LED every 500 ms; after 10 seconds, turn it off.\n\nconst int pins[] = {LEDR, LEDG, LEDB};\nconst char *names[] = {"red", "green", "blue"};\nint n = 0;\n\nvoid setup() {\n  for (int p : pins) {\n    pinMode(p, OUTPUT);\n    digitalWrite(p, HIGH);\n  }\n  Serial.begin(115200);\n  Serial.println("Hello World");\n}\n\nvoid loop() {\n  if (millis() < 10000) {\n    for (int p : pins) digitalWrite(p, HIGH);\n    digitalWrite(pins[n % 3], LOW);\n    Serial.println(names[n % 3]);\n    n++;\n    delay(500);\n  } else {\n    for (int p : pins) digitalWrite(p, HIGH);\n    Serial.println("done");\n    delay(500);\n  }\n}\n',
}

for name, body in FILES.items():
    path = Path("/app") / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
