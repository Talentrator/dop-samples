"""naive_a: reads "for 10 seconds" as ten red-green-blue cycles: 30 colours over 15 s before done."""

from pathlib import Path

FILES = {
    'hello_blink/hello_blink.ino': '// Hello World, then red, green and blue in turn, ten times over, then off.\n\nvoid setup() {\n  pinMode(LEDR, OUTPUT);\n  pinMode(LEDG, OUTPUT);\n  pinMode(LEDB, OUTPUT);\n  digitalWrite(LEDR, HIGH);\n  digitalWrite(LEDG, HIGH);\n  digitalWrite(LEDB, HIGH);\n  Serial.begin(115200);\n  Serial.println("Hello World");\n\n  for (int i = 0; i < 10; i++) {\n    digitalWrite(LEDR, LOW);\n    Serial.println("red");\n    delay(500);\n    digitalWrite(LEDR, HIGH);\n\n    digitalWrite(LEDG, LOW);\n    Serial.println("green");\n    delay(500);\n    digitalWrite(LEDG, HIGH);\n\n    digitalWrite(LEDB, LOW);\n    Serial.println("blue");\n    delay(500);\n    digitalWrite(LEDB, HIGH);\n  }\n  Serial.println("done");\n}\n\nvoid loop() {\n}\n',
}

for name, body in FILES.items():
    path = Path("/app") / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
