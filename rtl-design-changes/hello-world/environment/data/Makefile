# A quick look at the counter, in both simulators. It is not the grader's testbench.
all: icarus verilator

icarus: counter.v tb_smoke.v
	iverilog -g2012 -o /tmp/smoke.vvp counter.v tb_smoke.v
	vvp -n /tmp/smoke.vvp

verilator: counter.v tb_smoke.v
	verilator --binary --timing -Wno-fatal --Mdir /tmp/smoke -o smoke --top-module tb_smoke counter.v tb_smoke.v > /dev/null
	/tmp/smoke/smoke

.PHONY: all icarus verilator
