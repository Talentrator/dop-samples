1. In the clocked block, keep the asynchronous reset first.
2. After it, test load: when it is high, q takes d.
3. Only then test en, so that load wins when both are high.
4. Leave the rest as it is: with neither high, q holds.
