open("/app/data/design.spice","w").write("""* Only the output stage is larger, and the first stage now has to drive it.
.subckt dut vdd vss in out
xn1 n1 in vss vss sky130_fd_pr__nfet_01v8 w=0.42 l=0.15
xp1 n1 in vdd vdd sky130_fd_pr__pfet_01v8 w=0.84 l=0.15
xn2 out n1 vss vss sky130_fd_pr__nfet_01v8 w=8 l=0.15
xp2 out n1 vdd vdd sky130_fd_pr__pfet_01v8 w=16 l=0.15
.ends dut
""")
