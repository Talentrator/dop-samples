// Hidden bench: drives random traffic and compares q with a model, one check per obligation.
`timescale 1ns/1ps
module tb;
    reg clk = 0, rst_n = 1, en = 0, load = 0;
    reg [7:0] d = 0, want = 0;
    wire [7:0] q;
    counter dut (.clk(clk), .rst_n(rst_n), .en(en), .load(load), .d(d), .q(q));

    integer seed, i, bad_reset = 0, bad_count = 0, bad_load = 0, bad_both = 0;
    reg [8*16-1:0] nonce;       // kept as text: read as a number, it would lose its leading zeros
    reg e, l;

    task tick; begin #5 clk = 1; #5 clk = 0; end endtask

    // One cycle. q is put right through a reset after a failure, so one wrong rule fails only its own check.
    task cycle(input was_en, input was_load, input [7:0] value); begin
        en = was_en; load = was_load; d = value;
        if (was_load) want = value; else if (was_en) want = want + 8'd1;
        tick;
        if (q !== want) begin
            if (was_load && was_en) bad_both = bad_both + 1;
            else if (was_load) bad_load = bad_load + 1;
            else bad_count = bad_count + 1;
            restart;
        end
    end endtask

    task restart; begin
        rst_n = 0; #3; want = 0;
        if (q !== 8'd0) bad_reset = bad_reset + 1;
        rst_n = 1; #2;
    end endtask

    task say(input [8*10-1:0] name, input integer bad); begin
        if (bad == 0) $display("CHECK %0s %0s PASS", nonce, name);
        else $display("CHECK %0s %0s FAIL %0d wrong", nonce, name, bad);
    end endtask

    initial begin
        if (!$value$plusargs("nonce=%s", nonce)) nonce = "none";
        if (!$value$plusargs("seed=%d", seed)) seed = 1;
        restart;
        for (i = 0; i < 600; i = i + 1) cycle(1, 0, 8'hA5);              // counts and wraps, d ignored
        for (i = 0; i < 20; i = i + 1) cycle(0, 0, 8'h5A);               // holds
        for (i = 0; i < 100; i = i + 1) cycle(0, 1, $random(seed));      // loads
        for (i = 0; i < 100; i = i + 1) cycle(1, 1, $random(seed));      // both at once
        for (i = 0; i < 3000; i = i + 1) begin
            e = $random(seed); l = $random(seed);
            cycle(e, l, $random(seed));
            if (i % 500 == 499) restart;
        end
        say("reset", bad_reset); say("counts", bad_count); say("loads", bad_load); say("load_wins", bad_both);
        $display("DONE %0s", nonce);
        $finish;
    end
endmodule
