Write a self-checking SystemVerilog testbench and a set of assertions for the small adder `dut_top` in /app/data/design.v. They will be run on other versions of `dut_top` that you don't see. Some follow this specification and have to be accepted, others break one sentence of it and have to be caught.

**The specification**

- `clk` is the clock, and everything happens on its rising edge. `rst` is synchronous and active high. After an edge with `rst` 1, `busy` and `done` are 0, and an addition under way is dropped and never answered. Before the first reset the outputs may be anything.
- At an edge with `start` 1, `busy` 0 and `rst` 0, the adder takes `a` and `b` as they are at that edge. That includes the clock in which `done` is 1. After that edge `busy` is 1, or stays 1 until the answer.
- The answer comes at any edge from the first to the sixth after the one that took the numbers. Which one is left open, and it may differ from one design to the next. After that edge `done` is 1 for one clock, `busy` is 0, and `sum` is `a + b`, all nine bits.
- `done` is 0 at all other times. While `done` is 0, `sum` may be anything.
- With `rst` 1, `start` is ignored.

**What the inputs may do**

`start` may only be 1 while `busy` is 0. What a design does otherwise is not specified, so your testbench must never do it. `a` and `b` may be anything at any time.

**What to hand in**, in /app/data/verif/:

- `tb.sv`, top module `tb`. It reads its seed from `+seed=%d`, drives different traffic for each seed, and prints `TB_RESULT PASS` if the design follows the specification or `TB_RESULT FAIL <why>` if not. It prints that line once and ends with `$finish`.
- `dut_top_sva.sv`, module `dut_top_sva`, whose ports are the ports of `dut_top`, all as inputs. It holds the concurrent assertions, and must work on its own: it is also run without your testbench, in a harness that drives legal traffic. The testbench instantiates it beside the design.

The box has Verilator, which has two states only, so there is no X or Z to check. `make grade-local` in /app/data builds both files and runs them on design.v with three seeds. The testbench has to build in 120 seconds and run in 10. Look at the design's pins only: no hierarchical names into it, and no `define, `include, bind, force, DPI or file access.

The score is 0 if a correct design is rejected, if an assertion fires on one, or if the testbench breaks the input rule or ignores its seed. Otherwise it is 0.4 for the share of wrong designs caught, 0.4 for the share of small mutations of the design caught, and 0.2 for what the assertions catch on their own.
