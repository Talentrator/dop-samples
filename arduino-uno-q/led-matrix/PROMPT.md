# Title
Scroll HASHLIST across the Arduino UNO Q's LED matrix

# Context
You are writing an Arduino sketch for the Arduino UNO Q's STM32U585 microcontroller. /app/data/README.md describes this box: how to build, the 8x13 LED matrix library, and the Monitor console.

# Prompt
Write a sketch in /app/hashlist/ (main file /app/hashlist/hashlist.ino) that scrolls the word HASHLIST, in capital letters, once across the board's 8x13 LED matrix, from right to left, then leaves the matrix blank.

- The matrix starts blank. Each step moves the whole picture one column to the left, so the text comes in at the right edge and leaves at the left edge, and the last picture is blank again.
- Show one picture every 100 ms.
- Draw each letter at least 5 rows tall, with at least one blank column between letters.
- It runs once, from reset: it does not repeat.

Report everything on the Monitor console (Arduino_RouterBridge), exactly in this form:

BEGIN
FRAME 0
<8 lines: the picture shown, top row first; 13 characters each, left to right, # for a lit LED and . for an unlit one>
FRAME 1
<8 lines>
...
END

Print BEGIN once at the start, then FRAME n (n counting from 0) and its 8 lines for every picture as it is shown, including the blank first and last ones, then END after the last picture. Print nothing else after END.

Build it with:

unoq-build /app/hashlist
