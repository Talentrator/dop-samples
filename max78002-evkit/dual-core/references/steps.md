1. Write the counting loop for the RISC-V core, with a mailbox in shared memory.
2. Start that core with MXC_SYS_RISCVRun(); it does not start by itself.
3. On the Arm core, read commands. On a count request, put the number in the mailbox and carry on.
4. Answer "ping" with "pong" at once, also while the other core is counting.
5. When the mailbox says the count is finished, print "primes C".
