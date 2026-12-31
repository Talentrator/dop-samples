# 100 MHz, 2 ns outside the block on either side
create_clock -name clk -period 10.0 [get_ports clk]
set_input_delay  2.0 -clock clk [get_ports {rst in_valid sel a[*] b[*] c[*] d[*]}]
set_output_delay 2.0 -clock clk [all_outputs]
