1. Mount Zephyr's non-volatile storage on the storage partition.
2. At start, read the boot count, add one, write it back, and print "boots N".
3. Read the stored word and print "word W", or "word none" if none was ever saved.
4. On "save W", write the word to flash first and only then print "saved".
