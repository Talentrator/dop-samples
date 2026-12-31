# Title
Play a tone on the ESP32-S3-BOX-3 and hear it back

# Context
You are writing ESP-IDF v5.5.6 firmware for the Espressif ESP32-S3-BOX-3. /app/data/README.md describes this box: how to build, the speaker and microphone codecs and their pins, the templates, and where the console goes.

# Prompt
Write an ESP-IDF project in /app/echo/ that plays tones on the board's speaker and measures them with its own microphones.

Within 4 seconds of the start, print "ready" on the console, the USB Serial/JTAG port. Then read lines from the console, each a frequency in Hz ending with a newline (\n): a whole number from 600 to 3000, or 0 for silence. For each line, within 3 seconds:

- play a sine tone of that frequency on the speaker, loud enough for the microphones to pick up; for 0, play nothing;
- record the microphones while it plays, and work out the frequency of the strongest tone in the recording;
- print "heard F", where F is that frequency in Hz as a whole number, or "heard 0" if there was no tone;
- stop the tone.

F must come from the recording, not from the number you were asked for, and be within 2% of the tone played. Lines can arrive back to back: answer every one, in order. ESP-IDF's own log lines ("I (123) main_task: ...") are fine; print nothing else.

Build it with:

box3-build /app/echo
