# RTL debug (Verilog)

| Sample | Shows | Answer |
|---|---|---|
| [`hello-world`](#hello-world) | A bug report, reproduced | `/app/data/rtl/fifo_ctrl.v`, `/app/data/rtl/byte_fifo.v`, `/app/data/rtl/fifo_mem.v` |

## hello-world

**Fix the FIFO that miscounts**

The design is a FIFO that loses count when a word is written and another read in the same cycle. The solver gets the report and a testbench that shows it. The grader runs its own traffic at two FIFO depths in Icarus Verilog and Verilator, and first checks what the broken design already does right, so handing it in unchanged scores 0.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | Repairs only the reported case, one word held. The count is still wrong at every other level | 0.00 |
| `naive_b.py` | Refuses the read when a word is written. The count is right, but the FIFO no longer passes a word every cycle | 0.00 |

[Prompt](hello-world/agent/PROMPT.md) · [steps](hello-world/references/steps.md) · [checks](hello-world/verifier)
