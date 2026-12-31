# Builds your bench with Verilator as the grader does and runs it on design.v at three random seeds,
# each with a random power-up state. The grader asks more: the same of every design it holds back,
# and assertions that never fire on a correct one. This only says whether design.v is accepted.
#
#   make grade-local     build verif/ against design.v and run it three times
BUILD ?= /tmp/verif-build
SVA = verif/dut_top_sva.sv
PKG = $(wildcard verif/pkg.sv)
VFLAGS = --binary --timing --assert --build-jobs 4 -Wno-fatal -Wno-lint -Wno-style \
         --x-initial unique --x-assign unique --timescale 1ns/1ps --top-module tb

all: grade-local

grade-local:
	@! grep -nE '`[[:space:]]*(define|include|undef|line|pragma)' $(PKG) $(SVA) verif/tb.sv || { echo 'no `define or `include: the grader refuses them'; exit 1; }
	@mkdir -p $(BUILD)
	@verilator $(VFLAGS) -Mdir $(BUILD) -o sim $(PKG) design.v $(SVA) verif/tb.sv > $(BUILD)/build.log 2>&1 || { tail -20 $(BUILD)/build.log; exit 1; }
	@for i in 1 2 3; do \
	  seed=$$(od -An -N4 -tu4 /dev/urandom | tr -d ' '); power=$$(od -An -N2 -tu2 /dev/urandom | tr -d ' '); \
	  $(BUILD)/sim +seed=$$seed +verilator+rand+reset+2 +verilator+seed+$$((power + 1)) > $(BUILD)/run$$i.log 2>&1; rc=$$?; \
	  if [ $$rc -eq 0 ] && grep -qx 'TB_RESULT PASS' $(BUILD)/run$$i.log && ! grep -vx 'TB_RESULT PASS' $(BUILD)/run$$i.log | grep -q '^TB_RESULT' \
	     && ! grep -q '%Error' $(BUILD)/run$$i.log; then echo "+seed=$$seed: accepted"; \
	  else echo "+seed=$$seed: REJECTED (exit $$rc)"; grep -m5 -E 'TB_|%Error' $(BUILD)/run$$i.log; exit 1; fi; \
	done

clean:
	rm -rf $(BUILD)

.PHONY: all grade-local clean
