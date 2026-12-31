1. Start the speaker and microphone codecs at one sample rate.
2. On a tone command, play a sine at that frequency. For 0, play nothing.
3. Record while it plays. The recording is stereo: keep one channel.
4. Search for the strongest frequency with Goertzel filters, coarse steps first and fine ones around the best.
5. If it does not stand out from the noise, print "heard 0".
