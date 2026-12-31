# RTL area, timing and power (Verilog)

| Sample | Shows | Answer |
|---|---|---|
| [`hello-world`](#hello-world) | An area target, measured by synthesis | `/app/data/mult_pick.v` |

## hello-world

**Shrink a block that has two multipliers**

The block multiplies one of two pairs of numbers and has a multiplier for each. The grader first checks that the products are still right and on time, then synthesizes the block and pays for each area target it meets.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | Shares only the low halves of the multipliers: smaller, but not small enough for the lower targets | 0.33 |
| `naive_b.py` | One multiplier, with its numbers registered first. Small, but the product comes a clock late, and a wrong design earns nothing for its area | 0.00 |

[Prompt](hello-world/agent/PROMPT.md) · [steps](hello-world/references/steps.md) · [checks](hello-world/verifier)
