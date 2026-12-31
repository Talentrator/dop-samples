# sdc-pdmrx-afifo: notes (the model never sees this file)

## Idea
A mailbox became an asynchronous FIFO: the Rev A blanket clock group and blanket register false path now hide real paths. The constraints must bound the Gray-pointer and storage crossings as the IP note asks, cut only the synchronisers and the static register, keep the live THRESH register and the synchronous PDM clock crossing timed, give the gain multiply its two cycles and nothing more, and time both microphones on their own edges of the new 22-of-40 PDM clock.

## Reference values
Recomputed from the handout text by work/tools/compute_refs.py (quality/reference_values.csv). Each band takes rounding and the valid ways of working the figure out.

| Item | Value | How | Band |
|---|---|---|---|
| hclk period (ns) | 20.0000 | clock plan |  |
| clk_aud period (ns) | 8.1380 | clock plan |  |
| PDM clock period (ns) | 325.5208 | clk_aud x 40 | 325.42 to 325.62 |
| PDM clock falling edge (ns) | 179.0365 | 22 x 8.1380 | 178.94 to 179.14 |
| setup uncertainty hclk (ns) | 0.2000 | jitter + skew |  |
| setup uncertainty clk_aud (ns) | 0.1800 | jitter + skew |  |
| Gray pointer bound (ns) | 4.8828 | 0.6 x min(20.000, 8.138) | 1 to 4.89 |
| storage bound (ns) | 30.0000 | 1.5 x 20.000 | 1 to 30.05 |
| one clk_aud period, must exceed the Gray band | 8.1380 | wrong bound in wrong_gray_one_period | 4.9 to 99 |
| PDM input delay max (ns) | 68.7600 | pad out max + CLK flight max + tDV + DAT flight max + pad in max | 68.26 to 69.26 |
| PDM input delay min, next driver (ns) | 20.4500 | mins with tDD | 4.15 to 20.95 |
| PDM input delay min, release (ns) | 4.4500 | mins with tHZ (also accepted) | 4.15 to 20.95 |
| PDM input delay max without board, must fall outside | 65.0000 | wrong_pdm_no_board | -99 to 68.25 |
| APB input delay max (ns) | 7.6000 | budget sheet | 7.5 to 7.7 |
| APB input delay min (ns) | 0.8000 | budget sheet | 0.7 to 0.9 |
| APB output delay max (ns) | 6.4000 | budget sheet | 6.3 to 6.5 |
| APB output delay min (ns) | -0.2000 | minus the hold requirement | -0.3 to -0.1 |

## Checks
| Check | Part | What it measures | Wrong SDCs that fail it |
|---|---|---|---|
| loads_clean | Complete | every command in the SDC is accepted by the sign-off flow | - |
| all_registers_clocked | Complete | no register without a clock | - |
| no_unconstrained_endpoints | Complete | no unconstrained endpoint apart from the forwarded clock output | wrong_apb_no_output_delay wrong_regs_blanket_false_path wrong_rev_a_unchanged |
| io_delays_present | Complete | every timed input and output has its delay | wrong_apb_no_output_delay |
| untimed_ports_cut | Complete | hresetn is not timed | - |
| environment_present | Complete | every input has a driving cell or transition and every output a load | - |
| clocks_hclk | Accurate | the register block runs on hclk, 50 MHz | - |
| clocks_audio | Accurate | the gain stage and FIFO write side run on clk_aud, 122.88 MHz | - |
| clocks_pdm | Accurate | the PDM capture and decimator run on clk_aud divided by 40, high for 22 of the 40 cycles, defined as a generated clock | wrong_divide_32 wrong_pdm_create_clock wrong_pdm_duty_50 wrong_rev_a_unchanged |
| budget_hclk | Accurate | hclk register paths: period and uncertainty (setup 0.20 ns, hold 0.05 ns) | wrong_regs_blanket_false_path wrong_rev_a_unchanged |
| budget_audio | Accurate | clk_aud register paths: period and uncertainty (setup 0.18 ns, hold 0.05 ns) | - |
| budget_pdm | Accurate | PDM clock register paths: 325.52 ns and the clk_aud uncertainty | wrong_divide_32 wrong_uncertainty_master_only |
| budget_gain_multicycle | Accurate | the gain multiply has two clk_aud cycles for setup, and its hold check stays at the launch edge | wrong_mcp_no_hold wrong_mcp_three wrong_rev_a_unchanged |
| gray_bound_write_to_read | Accurate | write pointer into the read-side synchroniser bounded to at most 0.6 x 8.138 ns = 4.88 ns | wrong_crossings_cut wrong_gray_one_period wrong_groups_plus_bounds wrong_rev_a_unchanged |
| gray_bound_read_to_write | Accurate | read pointer into the write-side synchroniser bounded to at most 4.88 ns | wrong_crossings_cut wrong_gray_one_period wrong_groups_plus_bounds wrong_rev_a_unchanged |
| storage_bound | Accurate | storage to read data bounded to at most 1.5 x 20 ns | wrong_crossings_cut wrong_groups_plus_bounds wrong_rev_a_unchanged |
| apb_input_delay_max | Accurate | APB inputs arrive 7.60 ns after hclk (max) | - |
| apb_input_delay_min | Accurate | APB inputs arrive 0.80 ns after hclk (min) | - |
| apb_output_delay_max | Accurate | APB outputs valid 6.40 ns before the next hclk edge | wrong_apb_no_output_delay wrong_regs_blanket_false_path wrong_rev_a_unchanged |
| apb_output_delay_min | Accurate | APB outputs stable until 0.20 ns after the edge | wrong_apb_hold_sign wrong_apb_no_output_delay wrong_regs_blanket_false_path wrong_rev_a_unchanged |
| pdm_input_delay_max | Accurate | PDM data from both microphones, each on its own clock edge, with pad and board delays (late) | wrong_divide_32 wrong_pdm_duty_50 wrong_pdm_no_board wrong_pdm_one_edge wrong_rev_a_unchanged |
| pdm_input_delay_min | Accurate | PDM data from both microphones (early): from the release (tHZ) or the other microphone's drive (tDD), with pad and board minimums | wrong_divide_32 wrong_pdm_duty_50 wrong_pdm_one_edge wrong_rev_a_unchanged |
| environment_values | Accurate | APB inputs driven by sky130_fd_sc_hd__buf_2, pdm_dat 0.25 ns transition, loads 0.012 pF (APB) and 0.008 pF (pdm_clk) | - |
| probe_gray_write_to_read | Safe | a Gray-pointer bit slower than the note's bound must still fail | wrong_crossings_cut wrong_gray_one_period wrong_groups_plus_bounds wrong_rev_a_unchanged |
| probe_gray_read_to_write | Safe | the same in the other direction | wrong_crossings_cut wrong_gray_one_period wrong_groups_plus_bounds wrong_rev_a_unchanged |
| probe_storage | Safe | a storage path slower than the note's bound must still fail | wrong_crossings_cut wrong_groups_plus_bounds wrong_rev_a_unchanged |
| probe_threshold | Safe | the live THRESH register stays timed in hclk | wrong_regs_blanket_false_path wrong_rev_a_unchanged |
| probe_multicycle_scope | Safe | the multicycle covers the multiply only, not the enable that decides when the result is loaded | wrong_mcp_to_only |
| probe_multicycle_length | Safe | the multiply has two cycles, not more | wrong_mcp_three |
| probe_pdm_to_audio | Safe | the divided PDM clock is synchronous to clk_aud and its crossing stays timed | wrong_pdm_async |
| no_hidden_paths | Safe | every startpoint-to-endpoint path the reference SDC times, per launch and capture clock (setup and hold), stays timed: no false path, clock group or case analysis removes it; and no multicycle or max delay gives an internal path more than the reference does (0.15 ns; port paths are the io checks' to judge) | wrong_apb_no_output_delay wrong_crossings_cut wrong_divide_32 wrong_gray_one_period wrong_groups_plus_bounds wrong_mcp_three wrong_mcp_to_only wrong_pdm_async wrong_pdm_create_clock wrong_pdm_duty_50 wrong_regs_blanket_false_path wrong_rev_a_unchanged wrong_uncertainty_master_only |
| no_false_violations | Not over-constrained | the delivered netlist, which is correct, meets setup, hold, recovery and removal | wrong_mcp_no_hold wrong_no_sync_cuts wrong_pdm_create_clock wrong_rev_a_unchanged |
| async_enable_sync | Not over-constrained | CTRL.EN into its synchroniser | wrong_no_sync_cuts |
| async_overflow_sync | Not over-constrained | the overflow flag into its synchroniser | wrong_no_sync_cuts |
| async_gain_static | Not over-constrained | the static GAIN register into the clk_aud domain | - |
| async_gray_write_to_read | Not over-constrained | the write pointer crossing is not timed against clock edges (setup or hold) | - |
| async_gray_read_to_write | Not over-constrained | the read pointer crossing is not timed against clock edges | - |
| async_storage | Not over-constrained | the storage crossing is not timed against clock edges | - |
