The FIFO in /app/data/rtl (`byte_fifo`, with `fifo_ctrl` and `fifo_mem`) goes wrong in use. With one word inside, a cycle that writes a word and reads one leaves `level` at 2, not 1. `make` in /app/data shows it. Find the cause and repair it in place.

What the FIFO has to do, for any `AW` from 2 to 4:

- It holds 2**AW words and hands them out in the order they came. `rd_data` shows the oldest word whenever `empty` is 0.
- A write is taken on a rising clock edge with `wr_en` 1 and `full` 0, a read with `rd_en` 1 and `empty` 0. A write asked for while `full` is 1, or a read while `empty` is 1, does nothing, whatever the other side does in that cycle.
- A write and a read can both be taken in the same cycle, in every cycle, at any level where neither is refused.
- After each edge `level` is the number of words held, `full` is 1 only at 2**AW words and `empty` only at 0.
- `rst` is synchronous and empties the FIFO.

Keep the module names, ports and parameters. The design is run on Icarus Verilog and Verilator, and then again after Yosys has synthesized it, so keep it synthesizable: no initial blocks, delays, latches or synthesis directives.
