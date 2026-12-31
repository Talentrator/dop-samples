// Scrolls "HASHLIST" once across the UNO Q's 8x13 LED matrix, right to left,
// one column every 100 ms, and reports every frame it shows on the Monitor.

#include <Arduino_RouterBridge.h>
#include "Arduino_LED_Matrix.h"

const int ROWS = 8;
const int COLS = 13;
const unsigned long STEP_MS = 100;
const char TEXT[] = "HASHLIST";

// 4x7 glyphs, top row first; bit 3 is the leftmost column
struct Glyph { char c; uint8_t rows[7]; };
const Glyph FONT[] = {
  {'A', {0b0110, 0b1001, 0b1001, 0b1111, 0b1001, 0b1001, 0b1001}},
  {'H', {0b1001, 0b1001, 0b1001, 0b1111, 0b1001, 0b1001, 0b1001}},
  {'I', {0b1110, 0b0100, 0b0100, 0b0100, 0b0100, 0b0100, 0b1110}},
  {'L', {0b1000, 0b1000, 0b1000, 0b1000, 0b1000, 0b1000, 0b1111}},
  {'S', {0b0111, 0b1000, 0b1000, 0b0110, 0b0001, 0b0001, 0b1110}},
  {'T', {0b1110, 0b0100, 0b0100, 0b0100, 0b0100, 0b0100, 0b0100}},
};

const int GLYPH_W = 4;
const int ADVANCE = GLYPH_W + 1;                 // one blank column after each letter
const int TEXT_LEN = sizeof(TEXT) - 1;
const int BAND_W = TEXT_LEN * ADVANCE;           // the text as one strip of columns

Arduino_LED_Matrix matrix;
uint8_t frame[ROWS][COLS];

const Glyph *glyph(char c) {
  for (const Glyph &g : FONT) {
    if (g.c == c) return &g;
  }
  return nullptr;
}

// is pixel (row, col) of the text strip lit? The strip is 8 rows: a blank top row, then the glyphs
bool lit(int row, int col) {
  if (row < 1 || col < 0 || col >= BAND_W) return false;
  int x = col % ADVANCE;
  if (x >= GLYPH_W) return false;
  const Glyph *g = glyph(TEXT[col / ADVANCE]);
  return g && (g->rows[row - 1] >> (GLYPH_W - 1 - x)) & 1;
}

// frame n: the strip's column (c - COLS + n) under matrix column c, so frame 0 is blank,
// each frame moves the text one column left, and the last frame is blank again
void show(int n) {
  String out = "FRAME " + String(n) + "\n";
  for (int r = 0; r < ROWS; r++) {
    for (int c = 0; c < COLS; c++) {
      frame[r][c] = lit(r, c - COLS + n) ? 1 : 0;
      out += frame[r][c] ? '#' : '.';
    }
    out += '\n';
  }
  matrix.renderBitmap(frame, ROWS, COLS);
  Monitor.print(out);
}

void setup() {
  matrix.begin();
  matrix.clear();
  Monitor.begin();
  Monitor.print("BEGIN\n");

  const int frames = BAND_W + COLS + 1;
  unsigned long next = millis();
  for (int n = 0; n < frames; n++) {
    show(n);
    next += STEP_MS;
    while ((long)(millis() - next) < 0) {
      delay(1);
    }
  }
  matrix.clear();
  Monitor.print("END\n");
}

void loop() {
}
