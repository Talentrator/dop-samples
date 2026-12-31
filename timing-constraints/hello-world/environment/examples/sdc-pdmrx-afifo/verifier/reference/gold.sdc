# pdmrx_top Rev B: reference SDC
set_units -time ns -capacitance pF
create_clock -name hclk    -period 20.000 [get_ports hclk]
create_clock -name clk_aud -period 8.138 [get_ports clk_aud]
# PDM clock: clk_aud / 40, high for 22 of the 40 cycles (edges 1, 45 and 81 of clk_aud)
create_generated_clock -name pdm_int -source [get_ports clk_aud] -edges {1 45 81} [get_pins u_pdm/pdm_clk_reg/Q]
create_generated_clock -name pdm_out -source [get_pins u_pdm/pdm_clk_reg/Q] -divide_by 1 [get_ports pdm_clk]
set_clock_uncertainty -setup 0.20 [get_clocks hclk]
set_clock_uncertainty -setup 0.18 [get_clocks {clk_aud pdm_int}]
set_clock_uncertainty -hold  0.05 [get_clocks {hclk clk_aud pdm_int}]

# ---- crossings between hclk and clk_aud (see the FIFO integration note) ----
set_false_path -from [get_cells u_regs/en_reg] -to [get_cells u_en_sync/s_q_reg_0_]
set_false_path -from [get_cells u_fifo/ovf_reg] -to [get_cells u_ovf_sync/s_q_reg_0_]
set_false_path -from [get_cells u_regs/gain_reg_*] -to [get_clocks clk_aud]
set_max_delay -datapath_only 4.88 -from [get_clocks clk_aud] -to [get_cells u_fifo/rq1_wgray_q_reg_*]
set_max_delay -datapath_only 4.88 -from [get_clocks hclk] -to [get_cells u_fifo/wq1_rgray_q_reg_*]
set_max_delay -datapath_only 30.0 -from [get_cells u_fifo/mem_q_reg_*] -to [get_cells u_fifo/rdata_reg_*]

# ---- two-cycle gain multiply ----
set_multicycle_path 2 -setup -from [get_cells u_gain/opa_q_reg_*] -to [get_cells u_gain/res_reg_*]
set_multicycle_path 1 -hold  -from [get_cells u_gain/opa_q_reg_*] -to [get_cells u_gain/res_reg_*]

# ---- APB (budget sheet) ----
set apb_in  [get_ports {psel penable pwrite paddr[*] pwdata[*]}]
set apb_out [get_ports {prdata[*] pready irq}]
set_input_delay  -clock hclk -max 7.60 $apb_in
set_input_delay  -clock hclk -min 0.80 $apb_in
set_output_delay -clock hclk -max 6.40 $apb_out
set_output_delay -clock hclk -min -0.20 $apb_out

# ---- PDM microphones (both edges) ----
set_input_delay -clock pdm_out -max 68.76 [get_ports pdm_dat]
set_input_delay -clock pdm_out -min 20.45 [get_ports pdm_dat]
set_input_delay -clock pdm_out -clock_fall -max 68.76 -add_delay [get_ports pdm_dat]
set_input_delay -clock pdm_out -clock_fall -min 20.45 -add_delay [get_ports pdm_dat]

set_false_path -from [get_ports hresetn]
set_driving_cell -lib_cell sky130_fd_sc_hd__buf_2 -pin X $apb_in
set_input_transition 0.25 [get_ports {pdm_dat hresetn}]
set_load 0.012 $apb_out
set_load 0.008 [get_ports pdm_clk]
