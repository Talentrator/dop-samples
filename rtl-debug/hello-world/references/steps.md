1. `make` in /app/data shows `level` going from 1 to 2 when a word is written and another read in the same cycle.
2. `level` is only written in `fifo_ctrl`. Its `if (push) … else if (pop)` counts the write and forgets the read when both happen.
3. Count up only when there is a write and no read, and down only when there is a read and no write. With both, the count stays.
4. Changing only the case in the report (one word held) leaves the same mistake at every other level, and refusing the read in such a cycle loses the promised throughput.
5. Run `make` and `make check` again.
