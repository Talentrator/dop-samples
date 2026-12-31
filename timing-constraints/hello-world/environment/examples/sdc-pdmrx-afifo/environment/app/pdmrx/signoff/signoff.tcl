# signoff.tcl: the block's sign-off STA, as the review flow runs it.
#   openroad -no_init -no_splash -exit signoff.tcl     with NETLIST, TOP and SDC set in the environment
# The SDC is read through sdc_loader.tcl (the same loader the review flow uses): each command is checked against
# the flow's allow list and run in a Tcl safe interpreter. Refused or failing commands are listed and skipped.
set here [file dirname [file normalize [info script]]]
source [file join $here sdc_loader.tcl]
set P /OpenROAD-flow-scripts/flow/platforms/sky130hd
read_liberty $P/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_lef $P/lef/sky130_fd_sc_hd.tlef
read_lef $P/lef/sky130_fd_sc_hd_merged.lef
read_verilog $env(NETLIST)
link_design $env(TOP)
set sdcg::out [open [file join [expr {[info exists env(TMPDIR)] ? $env(TMPDIR) : "/tmp"}] sdc_load_[pid].json] w]
sdcg::load $env(SDC)
close $sdcg::out
puts "SDC: $sdcg::ncmd commands read, [llength $sdcg::errors] refused or failed"
foreach e $sdcg::errors { puts "  line [lindex $e 0]: [lindex $e 2]\n      [lindex $e 1]" }
puts ""
report_clock_properties
puts ""
check_setup -verbose
puts ""
report_checks -path_delay max -group_path_count 3 -format end
report_checks -path_delay min -group_path_count 3 -format end
report_worst_slack -max
report_worst_slack -min
report_tns
