# Title
Add a synchronous load to an 8-bit counter

# Context
You are an RTL engineer. /app/data/counter.v is a working 8-bit up counter. Its load and d inputs are already in the port list, but nothing uses them yet.

# Prompt
Change /app/data/counter.v so that the counter can be loaded:

- when load is high at a rising clock edge, q takes the value of d at that edge;
- load wins over en: when both are high, q becomes d, not d + 1;
- when load is low, the counter works as it does today: it counts up by one when en is high, holds when en is low, and wraps from 255 to 0;
- the asynchronous reset is unchanged and wins over everything.

Keep the module's name and ports. Write synthesizable Verilog, with no initial blocks, delays, system tasks, hierarchical names or macros.

The grader simulates your design with Icarus Verilog and Verilator, on random traffic.
