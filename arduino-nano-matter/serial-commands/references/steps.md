1. Collect input from Serial into a line buffer, without blocking.
2. At each line's end, split it into words and match the command.
3. Check that a command's numbers are whole numbers and that there are no more and no fewer than it takes; anything else is "error".
4. The LED lights when its pin is low, so "on" writes LOW. Read the pin back for the reply.
