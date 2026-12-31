open("/app/data/design.spice","w").write("""* Large everywhere: fast, and far over the width that is allowed.
.subckt dut vdd vss in out
xn1 n1 in vss vss sky130_fd_pr__nfet_01v8 w=6 l=0.15
xp1 n1 in vdd vdd sky130_fd_pr__pfet_01v8 w=12 l=0.15
xn2 out n1 vss vss sky130_fd_pr__nfet_01v8 w=30 l=0.15
xp2 out n1 vdd vdd sky130_fd_pr__pfet_01v8 w=60 l=0.15
.ends dut
""")
