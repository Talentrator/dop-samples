Write the timing constraints (SDC) of the block `pwm_top` for block-level sign-off, and save them as /app/pwm/constraints/pwm_top.sdc.

Everything the constraints need is in /app/pwm/docs/signoff_guide.txt: the clock, the parts on either side of the block, the board, the reset, and the commands the SDC reader takes. The netlist is /app/pwm/netlist/pwm_top.v. It is correct and meets its timing. Don't change it.

From /app/pwm, `/opt/sdc-signoff/run_sta.sh netlist/pwm_top.v pwm_top constraints/pwm_top.sdc` loads your file through the same reader the review uses. It prints what the reader refused, the clocks, `check_setup` and the worst paths.

The review looks at what the constraints do: that every register is clocked and every port has its delays, that each number follows from the guide, that nothing is cut but the reset, and that the netlist shows no violation. A file the reader refuses in any part scores 0.
