# Add a synchronous load to an 8-bit counter

**Shows:** a testbench on two simulators. The grader checks each rule of the change, on random traffic in Icarus Verilog and Verilator.

After a wrong output, the testbench resets the design. One broken rule then fails its own check and no other. "must" in rtl.json lists what the starting design already does right, so handing it in unchanged scores 0.

Keep the grader's nonce as text (`%s`). Read as a number, it loses its leading zeros, and one run in sixteen fails for no reason.

| Script | What it is | Score |
|---|---|---|
| [`gold.py`](references/gold.py) | The correct answer | 1.00 |
| [`naive_a.py`](references/naive_a.py) | Enable wins over load | 0.50 |
| [`naive_b.py`](references/naive_b.py) | Loads d + 1 when both are high | 0.50 |

In the builder, set the correct answer to `/app/data/counter.v`. `task/counter.v` is the design the solver starts from; `solution/` and `mistake_*/` hold the same files as the scripts.

The prompt is in [`PROMPT.md`](PROMPT.md).
