#!/bin/sh
# run_sta.sh [file.sdc]: the block's sign-off STA with an SDC (default constraints/pdmrx_top.sdc).
cd "$(dirname "$0")/.." || exit 1
SDC=${1:-constraints/pdmrx_top.sdc}
[ -f "$SDC" ] || { echo "no SDC at $SDC"; exit 1; }
NETLIST=netlist/pdmrx_top.v TOP=pdmrx_top SDC="$SDC" exec openroad -no_init -no_splash -exit signoff/signoff.tcl
