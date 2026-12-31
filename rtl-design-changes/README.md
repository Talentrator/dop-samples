# RTL design changes (Verilog)

| Sample | Shows | Answer |
|---|---|---|
| [`hello-world`](#hello-world) | A testbench on two simulators | `/app/data/counter.v` |

## hello-world

**Add a synchronous load to an 8-bit counter**

The grader checks each rule of the change, on random traffic in Icarus Verilog and Verilator.

After a wrong output, the testbench resets the design. One broken rule then fails its own check and no other. "must" in rtl.json lists what the starting design already does right, so handing it in unchanged scores 0.

Keep the grader's nonce as text (`%s`). Read as a number, it loses its leading zeros, and one run in sixteen fails for no reason.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | Enable wins over load | 0.50 |
| `naive_b.py` | Loads d + 1 when both are high | 0.50 |

[Prompt](hello-world/agent/PROMPT.md) · [steps](hello-world/references/steps.md) · [checks](hello-world/verifier)
