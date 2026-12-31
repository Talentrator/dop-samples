"""naive_a: ArduinoGraphics text drawn from x = 0, so the text is already on the matrix in FRAME 0 and only scrolls off: the first frame is not blank."""

from pathlib import Path

FILES = {
    'hashlist/hashlist.ino': '#include <Arduino_RouterBridge.h>\n#include <ArduinoGraphics.h>\n#include "Arduino_LED_Matrix.h"\n\n// ArduinoGraphics draws into this 13x8 frame; the matrix and the Monitor are given each frame\nclass Frame : public ArduinoGraphics {\npublic:\n  uint8_t px[8][13];\n  Frame() : ArduinoGraphics(13, 8) {}\n  int begin() { return 1; }\n  void beginDraw() { ArduinoGraphics::beginDraw(); memset(px, 0, sizeof(px)); }\n  void set(int x, int y, uint8_t r, uint8_t g, uint8_t b) {\n    if (x >= 0 && x < 13 && y >= 0 && y < 8) px[y][x] = (r | g | b) ? 1 : 0;\n  }\n};\n\nArduino_LED_Matrix matrix;\nFrame f;\n\nvoid setup() {\n  matrix.begin();\n  Monitor.begin();\n  Monitor.println("BEGIN");\n  f.textFont(Font_5x7);\n  const char *text = "HASHLIST";\n  int width = strlen(text) * f.textFontWidth();\n  unsigned long t = millis();\n  for (int i = 0; i <= width; i++) {\n    f.beginDraw();\n    f.stroke(255, 255, 255);\n    f.text(text, -i, 1);\n    f.endDraw();\n    matrix.renderBitmap(f.px, 8, 13);\n    String s = "FRAME " + String(i) + "\\n";\n    for (int y = 0; y < 8; y++) {\n      for (int x = 0; x < 13; x++) s += f.px[y][x] ? \'#\' : \'.\';\n      s += \'\\n\';\n    }\n    Monitor.print(s);\n    t += 100;\n    while ((long)(millis() - t) < 0) delay(1);\n  }\n  Monitor.println("END");\n}\n\nvoid loop() {}\n',
}

for name, body in FILES.items():
    path = Path("/app") / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
