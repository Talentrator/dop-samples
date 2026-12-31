#include <Arduino_RouterBridge.h>
#include <ArduinoGraphics.h>
#include "Arduino_LED_Matrix.h"

// ArduinoGraphics draws into this 13x8 frame; the matrix and the Monitor are given each frame
class Frame : public ArduinoGraphics {
public:
  uint8_t px[8][13];
  Frame() : ArduinoGraphics(13, 8) {}
  int begin() { return 1; }
  void beginDraw() { ArduinoGraphics::beginDraw(); memset(px, 0, sizeof(px)); }
  void set(int x, int y, uint8_t r, uint8_t g, uint8_t b) {
    if (x >= 0 && x < 13 && y >= 0 && y < 8) px[y][x] = (r | g | b) ? 1 : 0;
  }
};

Arduino_LED_Matrix matrix;
Frame f;

void setup() {
  matrix.begin();
  Monitor.begin();
  Monitor.println("BEGIN");
  f.textFont(Font_5x7);
  const char *text = "HASHLIST";
  int width = strlen(text) * f.textFontWidth();
  unsigned long t = millis();
  for (int i = 0; i <= width; i++) {
    f.beginDraw();
    f.stroke(255, 255, 255);
    f.text(text, -i, 1);
    f.endDraw();
    matrix.renderBitmap(f.px, 8, 13);
    String s = "FRAME " + String(i) + "\n";
    for (int y = 0; y < 8; y++) {
      for (int x = 0; x < 13; x++) s += f.px[y][x] ? '#' : '.';
      s += '\n';
    }
    Monitor.print(s);
    t += 100;
    while ((long)(millis() - t) < 0) delay(1);
  }
  Monitor.println("END");
}

void loop() {}
