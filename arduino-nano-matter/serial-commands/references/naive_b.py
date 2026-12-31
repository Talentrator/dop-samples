"""naive_b: does not check the numbers after "sum", so a bad command gets a sum instead of "error"."""

from pathlib import Path

FILES = {
    'shell/shell.ino': '// shell: answers commands typed on the Arduino Nano Matter\'s USB serial port\nString line;\n\nvoid setup() {\n  digitalWrite(LEDR, LED_BUILTIN_INACTIVE);\n  pinMode(LEDR, OUTPUT);\n  digitalWrite(LEDR, LED_BUILTIN_INACTIVE);\n  Serial.begin(115200);\n  Serial.println("ready");\n}\n\n// two whole numbers and nothing else\nstatic bool twoNumbers(const char *s, long &a, long &b) {\n  char *end, *end2;\n  a = strtol(s, &end, 10);\n  b = strtol(end, &end2, 10);\n  return true;\n}\n\nstatic void answer(const String &cmd) {\n  long a, b;\n  if (cmd == "led on") {\n    digitalWrite(LEDR, LED_BUILTIN_ACTIVE);        // lights when the pin is low\n    Serial.println("ok");\n  } else if (cmd == "led off") {\n    digitalWrite(LEDR, LED_BUILTIN_INACTIVE);\n    Serial.println("ok");\n  } else if (cmd == "pin?") {\n    Serial.println(digitalRead(LEDR) == HIGH ? "pin 1" : "pin 0");\n  } else if (cmd.startsWith("sum ") && twoNumbers(cmd.c_str() + 4, a, b)) {\n    Serial.print("sum ");\n    Serial.println(a + b);\n  } else {\n    Serial.println("error");\n  }\n}\n\nvoid loop() {\n  while (Serial.available()) {\n    char c = Serial.read();\n    if (c == \'\\n\') {\n      answer(line);\n      line = "";\n    } else {\n      line += c;\n    }\n  }\n}\n',
}

for name, body in FILES.items():
    path = Path("/app") / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
