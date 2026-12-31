// Resets the counter, lets it count to 5, and stops. It says nothing about loading.
`timescale 1ns/1ps
module tb_smoke;
    reg        clk = 0, rst_n = 0, en = 0, load = 0;
    reg  [7:0] d = 0;
    wire [7:0] q;
    counter dut (.clk(clk), .rst_n(rst_n), .en(en), .load(load), .d(d), .q(q));
    always #5 clk = ~clk;
    initial begin
        repeat (2) @(negedge clk);
        rst_n = 1; en = 1;
        repeat (5) @(negedge clk);
        if (q == 8'd5) $display("smoke: ok, q = %0d", q);
        else           $display("smoke: FAILED, q = %0d, want 5", q);
        $finish;
    end
endmodule
