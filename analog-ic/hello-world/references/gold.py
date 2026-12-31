open("/app/data/design.spice","w").write("""* Each stage about four times the one before it, so none of them waits long for the next.
.subckt dut vdd vss in out
xn1 n1 in vss vss sky130_fd_pr__nfet_01v8 w=1.6 l=0.15
xp1 n1 in vdd vdd sky130_fd_pr__pfet_01v8 w=3.2 l=0.15
xn2 out n1 vss vss sky130_fd_pr__nfet_01v8 w=8 l=0.15
xp2 out n1 vdd vdd sky130_fd_pr__pfet_01v8 w=16 l=0.15
.ends dut
""")
