#!/bin/bash
# synth.sh <rtl dir> <top> <out netlist> [abc delay target ps]: Yosys synthesis of our RTL to sky130hd, hierarchy kept,
# then readable instance names (rename_netlist.py). Runs inside the ORFS image.
set -euo pipefail
RTL=$1 TOP=$2 OUT=$3 D=${4:-4000}
LIB=/OpenROAD-flow-scripts/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
T=$(mktemp -d)
cat > $T/s.ys <<YS
read_liberty -lib -ignore_miss_func $LIB
read_verilog -sv $(ls $RTL/*.v | tr '\n' ' ')
hierarchy -check -top $TOP
synth -top $TOP
dfflibmap -dont_use *lpflow* -liberty $LIB
abc -D $D -dont_use *lpflow* -dont_use *probe* -dont_use sky130_fd_sc_hd__clk* -dont_use sky130_fd_sc_hd__dly* -liberty $LIB
opt_clean -purge
hilomap -hicell sky130_fd_sc_hd__conb_1 HI -locell sky130_fd_sc_hd__conb_1 LO
setundef -zero

insbuf -buf sky130_fd_sc_hd__buf_2 A X
autoname
check
stat -top $TOP -liberty $LIB
write_verilog -noattr -noexpr -nodec $T/net.v
YS
/OpenROAD-flow-scripts/tools/install/yosys/bin/yosys -q -l $T/synth.log $T/s.ys >/dev/null
python3 $(dirname $0)/rename_netlist.py $T/net.v $OUT
cp $T/synth.log ${OUT%.v}.synth.log
grep -A3 "Chip area" $T/synth.log | head -3
