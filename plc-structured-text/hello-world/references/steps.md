1. Read IO.st and the rules. The motor has to remember that it was started, so it needs a latch.
2. The stop button is normally closed: `Stop_OK` is 0 when it is pressed, so test for `NOT Stop_OK`.
3. Rule 3 asks for a new press. Look for the change of `Start_PB` from 0 to 1, not for its level: a button that is held must not restart the belt.
4. At power-up all variables start afresh. Take the button as already held in the first scan, or a Start held through a power failure restarts the belt.
5. Write the stop conditions last, so that they win over a press in the same scan.
6. The lamp has a latch of its own: set by the jam, cleared by a press once the belt is free.
7. Run `plcsim runall`, then write a scenario with Start held through a stop and look at the trace.
