# make        the reproduction you hand the solver, on Icarus Verilog: on the starter it shows the failure
# make check  Verilator lint, then the grader's Yosys synthesis; fails if synthesis infers a latch
TOP   = byte_fifo
RTL   = rtl/byte_fifo.v rtl/fifo_ctrl.v rtl/fifo_mem.v
SMOKE = tb_smoke.v
.PHONY: all check
all:
	@iverilog -g2012 -o /tmp/smoke.vvp $(SMOKE) $(RTL) && vvp -n /tmp/smoke.vvp
check:
	@verilator --lint-only -Wno-fatal --top-module $(TOP) $(RTL)
	@yosys -q -p "read_verilog -sv $(RTL); hierarchy -check -top $(TOP); synth -top $(TOP) -flatten -noabc; select -assert-none t:\$$_DLATCH_* t:\$$_SR_*" \
	  && echo "check: lint ran, synthesis OK, no latch"
