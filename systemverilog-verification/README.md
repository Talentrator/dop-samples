# SystemVerilog verification

| Sample | Shows | Answer |
|---|---|---|
| [`hello-world`](#hello-world) | A testbench, graded by the bugs it catches | `/app/data/verif/` |

## hello-world

**Write a testbench and assertions for a small adder**

The answer is a testbench and an assertion module for a small adder. The grader runs them on correct designs, which they must accept, and on broken ones, which they must catch. The specification leaves the delay open, so one correct design answers after one clock and another after six.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | Requires the three clocks this design takes, so it rejects a correct design that answers sooner | 0.00 |
| `naive_b.py` | Small numbers, one addition at a time and no reset, so several broken designs are never exposed | 0.77 |

[Prompt](hello-world/agent/PROMPT.md) · [steps](hello-world/references/steps.md) · [checks](hello-world/verifier)
