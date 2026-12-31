// Two products, one from each pair.
`timescale 1ns/1ps
module tb_smoke;
    reg clk = 0, rst = 1, in_valid = 0, sel = 0;
    reg [7:0] a = 6, b = 7, c = 200, d = 201;
    wire out_valid;
    wire [15:0] y;
    mult_pick dut (.clk(clk), .rst(rst), .in_valid(in_valid), .sel(sel), .a(a), .b(b), .c(c), .d(d), .out_valid(out_valid), .y(y));
    always #5 clk = ~clk;
    initial begin
        repeat (2) @(negedge clk);
        rst = 0; in_valid = 1;
        @(negedge clk);
        if (out_valid !== 1 || y !== 42) $display("smoke: FAILED, 6 * 7 gave %0d", y);
        sel = 1;
        @(negedge clk);
        if (out_valid !== 1 || y !== 40200) $display("smoke: FAILED, 200 * 201 gave %0d", y);
        else $display("smoke: ok");
        $finish;
    end
endmodule
