1. Receive a line of up to the length the prompt allows, and drop its line ending.
2. Feed it to the HASH peripheral in SHA-256 mode through the HAL.
3. Print the 32 bytes of the digest as lower case hexadecimal.
