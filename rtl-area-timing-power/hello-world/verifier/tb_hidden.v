// Hidden bench: the product, its clock, and what holds between products. Pins only.
`timescale 1ns/1ps
module tb;
    reg clk = 0, rst = 1, in_valid = 0, sel = 0;
    reg [7:0] a = 0, b = 0, c = 0, d = 0;
    wire out_valid;
    wire [15:0] y;
    mult_pick dut (.clk(clk), .rst(rst), .in_valid(in_valid), .sel(sel), .a(a), .b(b), .c(c), .d(d), .out_valid(out_valid), .y(y));
    integer seed, i, bad_y = 0, bad_v = 0, bad_hold = 0, bad_rst = 0;
    reg [15:0] want;
    reg [8*16-1:0] nonce;       // kept as text: read as a number, it would lose its leading zeros
    reg v, known;

    task tick; begin #4 clk = 1; #5 clk = 0; #1; end endtask
    task one(input go); begin
        in_valid = go; sel = $random(seed);
        a = $random(seed); b = $random(seed); c = $random(seed); d = $random(seed);
        if (i % 16 == 0) begin a = 8'hFF; b = 8'hFF; c = 8'hFF; d = 8'hFF; end
        if (go) begin want = sel ? c * d : a * b; known = 1; end
        tick;
        if (out_valid !== go) bad_v = bad_v + 1;
        if (go && y !== want) bad_y = bad_y + 1;
        if (!go && known && y !== want) bad_hold = bad_hold + 1;
    end endtask
    task say(input [8*16-1:0] name, input integer bad); begin
        if (bad == 0) $display("CHECK %0s %0s PASS", nonce, name);
        else $display("CHECK %0s %0s FAIL %0d wrong", nonce, name, bad);
    end endtask

    initial begin
        if (!$value$plusargs("nonce=%s", nonce)) nonce = "none";
        if (!$value$plusargs("seed=%d", seed)) seed = 1;
        known = 0;
        in_valid = 1; tick; tick;
        if (out_valid !== 1'b0) bad_rst = bad_rst + 1;
        rst = 0;
        for (i = 0; i < 2000; i = i + 1) one(1);                                // a product every clock
        for (i = 0; i < 2000; i = i + 1) begin v = $random(seed); one(v); end   // and with gaps
        in_valid = 1; rst = 1; tick;
        if (out_valid !== 1'b0) bad_rst = bad_rst + 1;
        say("product", bad_y); say("one_clock", bad_v); say("holds", bad_hold); say("reset", bad_rst);
        $display("DONE %0s", nonce);
        $finish;
    end
endmodule
