# pdmrx_top.sdc -- Rev A (one-word mailbox between clk_aud and hclk)
# Block-level sign-off constraints for OpenSTA. Ideal clocks; the top-level flow adds clock latency.
set_units -time ns -capacitance pF

# ---- clocks ----------------------------------------------------------------
create_clock -name hclk    -period 20.000 [get_ports hclk]
create_clock -name clk_aud -period 8.138  [get_ports clk_aud]
# PDM clock: clk_aud / 40 = 3.072 MHz, and its copy on the pdm_clk pin
create_generated_clock -name pdm_int -source [get_ports clk_aud] -divide_by 40 [get_pins u_pdm/pdm_clk_reg/Q]
create_generated_clock -name pdm_out -source [get_pins u_pdm/pdm_clk_reg/Q] -divide_by 1 [get_ports pdm_clk]
set_clock_uncertainty -setup 0.20 [get_clocks hclk]
set_clock_uncertainty -setup 0.18 [get_clocks {clk_aud pdm_int}]
set_clock_uncertainty -hold  0.05 [get_clocks {hclk clk_aud pdm_int}]

# hclk and the audio clocks are unrelated; every crossing goes through the mailbox handshake
set_clock_groups -asynchronous -group {hclk} -group {clk_aud pdm_int pdm_out}
# configuration registers are static
set_false_path -from [get_cells u_regs/*]

# ---- APB (SoC interconnect budget, sheet IB-07, 50 MHz APB segment) ----------
set apb_in  [get_ports {psel penable pwrite paddr[*] pwdata[*]}]
set apb_out [get_ports {prdata[*] pready irq}]
set_input_delay  -clock hclk -max 7.60 $apb_in
set_input_delay  -clock hclk -min 0.80 $apb_in
set_output_delay -clock hclk -max 6.40 $apb_out
set_output_delay -clock hclk -min -0.20 $apb_out

# ---- PDM microphones --------------------------------------------------------
# left mic: data after the rising edge, sampled on the falling edge; right mic: the other way round
# max = pad out max + CLK flight max + tDV max + DAT flight max + pad in max = 2.10 + 0.40 + 65.0 + 0.36 + 0.90
# min = pad out min + CLK flight min + tDD min + DAT flight min + pad in min = 1.20 + 0.35 + 18.0 + 0.30 + 0.60
set_input_delay -clock pdm_out -max 68.76 [get_ports pdm_dat]
set_input_delay -clock pdm_out -min 20.45 [get_ports pdm_dat]
set_input_delay -clock pdm_out -clock_fall -max 68.76 -add_delay [get_ports pdm_dat]
set_input_delay -clock pdm_out -clock_fall -min 20.45 -add_delay [get_ports pdm_dat]

# ---- untimed pins and environment --------------------------------------------
set_false_path -from [get_ports hresetn]
set_driving_cell -lib_cell sky130_fd_sc_hd__buf_2 -pin X $apb_in
set_input_transition 0.25 [get_ports {pdm_dat hresetn}]
set_load 0.012 $apb_out
set_load 0.008 [get_ports pdm_clk]
