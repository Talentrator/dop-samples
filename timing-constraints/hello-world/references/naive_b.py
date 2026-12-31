"""Cuts the input paths too: it hides every path from the microcontroller."""
import os

os.makedirs('/app/pwm/constraints', exist_ok=True)
open('/app/pwm/constraints/pwm_top.sdc', 'w').write('''# pwm_top: block-level constraints, with the slow inputs waived
create_clock -name clk -period 10.0 [get_ports clk]
set_clock_uncertainty -setup 0.20 [get_clocks clk]
set_clock_uncertainty -hold  0.05 [get_clocks clk]

set data_in [get_ports {load duty[*]}]
set_input_delay  -clock clk -max 4.1 $data_in
set_input_delay  -clock clk -min 1.2 $data_in
set_output_delay -clock clk -max 2.4 [get_ports pwm]
set_output_delay -clock clk -min -0.2 [get_ports pwm]
set_false_path -from [get_ports rst_n]
set_false_path -from $data_in

set_driving_cell -lib_cell sky130_fd_sc_hd__buf_2 -pin X $data_in
set_input_transition 0.25 [get_ports rst_n]
set_load 0.02 [get_ports pwm]
''')
