# make       a short smoke test on Icarus Verilog
# make ppa   area, timing and (if ppa.json asks) power after synthesis to sky130hd, as the grader measures them
DESIGN = mult_pick.v
SMOKE  = tb_smoke.v
.PHONY: all ppa
all:
	@iverilog -g2012 -o /tmp/smoke.vvp $(SMOKE) $(DESIGN) && vvp -n /tmp/smoke.vvp
ppa:
	@python3 ppa/ppa_flow.py ppa/ppa.json /tmp/ppa $(DESIGN)
