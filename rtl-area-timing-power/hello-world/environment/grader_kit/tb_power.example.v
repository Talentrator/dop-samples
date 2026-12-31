`timescale 1ns/1ps
// Power workload for fir: reset, load coefficients, then 64 samples at random gaps of 8 to 16 cycles and a 64-cycle
// idle stretch, all from SEED. Dumps the design's switching for OpenSTA.
module tb_power;
    parameter SEED = 1;
    integer seed, n, k;
    reg clk = 1'b0;
    always #5 clk = ~clk;
    reg rst = 1'b1, coef_we = 1'b0, in_valid = 1'b0;
    reg [2:0] coef_addr = 0;
    reg signed [7:0] coef_data = 0;
    reg signed [11:0] in_data = 0;
    wire out_valid;
    wire signed [22:0] out_data;
    fir dut (.clk(clk), .rst(rst), .coef_we(coef_we), .coef_addr(coef_addr), .coef_data(coef_data),
             .in_valid(in_valid), .in_data(in_data), .out_valid(out_valid), .out_data(out_data));
    integer outs = 0;
    always @(posedge clk) if (out_valid === 1'b1) outs = outs + 1;
    initial begin
        seed = SEED;
        repeat (3) @(negedge clk);
        rst = 1'b0;
        for (k = 0; k < 8; k = k + 1) begin
            @(negedge clk); coef_we = 1'b1; coef_addr = k; coef_data = $random(seed);
        end
        @(negedge clk); coef_we = 1'b0;
        repeat (12) @(negedge clk);
        $dumpfile("power.vcd");
        $dumpvars(0, tb_power.dut);
        for (n = 0; n < 64; n = n + 1) begin
            @(negedge clk); in_valid = 1'b1; in_data = $random(seed);
            @(negedge clk); in_valid = 1'b0; in_data = $random(seed);
            repeat (6 + $unsigned($random(seed)) % 9) @(negedge clk);
        end
        repeat (64) @(negedge clk);
        $dumpoff;
        $display("POWER_DONE outputs=%0d", outs);
        $finish;
    end
endmodule
