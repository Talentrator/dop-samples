// Hidden bench: a model of the FIFO beside the design, one check per situation. Pins only.
`timescale 1ns/1ps
module tb;
    parameter AW = 2;
    localparam DEPTH = 1 << AW;
    reg clk = 0, rst = 1, wr_en = 0, rd_en = 0;
    reg [7:0] wr_data = 0;
    wire [7:0] rd_data;
    wire full, empty;
    wire [AW:0] level;
    byte_fifo #(.AW(AW)) dut (.clk(clk), .rst(rst), .wr_en(wr_en), .wr_data(wr_data), .rd_en(rd_en),
                              .rd_data(rd_data), .full(full), .empty(empty), .level(level));

    integer seed, i, k, n, bad, reads;
    reg [7:0] model [0:DEPTH-1];
    reg [8*16-1:0] nonce;       // kept as text: read as a number, it would lose its leading zeros
    reg w, r;

    task look; begin
        #1;
        if (level !== n || full !== (n == DEPTH) || empty !== (n == 0)) bad = bad + 1;
        if (n > 0 && rd_data !== model[0]) bad = bad + 1;
    end endtask

    // One cycle: ask for a write, a read or both, move the model the same way, compare every pin.
    task cycle(input want_w, input want_r); begin
        wr_en = want_w; rd_en = want_r; wr_data = $random(seed);
        w = want_w && n < DEPTH; r = want_r && n > 0;
        #4 clk = 1; #1;
        if (r) begin for (k = 1; k < n; k = k + 1) model[k-1] = model[k]; n = n - 1; reads = reads + 1; end
        if (w) begin model[n] = wr_data; n = n + 1; end
        #4 clk = 0;
        wr_en = 0; rd_en = 0;
        look;
    end endtask

    task fresh; begin
        rst = 1; wr_en = 0; rd_en = 0;
        #5 clk = 1; #5 clk = 0;
        rst = 0; n = 0; bad = 0; reads = 0;
        look;
    end endtask

    task fill(input integer words); for (i = 0; i < words; i = i + 1) cycle(1, 0); endtask
    task drain; while (n > 0) cycle(0, 1); endtask

    task say(input [8*24-1:0] name, input integer wrong); begin
        if (wrong == 0) $display("CHECK %0s %0s PASS", nonce, name);
        else $display("CHECK %0s %0s FAIL %0d wrong", nonce, name, wrong);
    end endtask

    initial begin
        if (!$value$plusargs("nonce=%s", nonce)) nonce = "none";
        if (!$value$plusargs("seed=%d", seed)) seed = 1;

        fresh; fill(DEPTH + 2); drain; cycle(0, 1); fill(2); drain;
        say("fill_and_drain", bad);

        fresh; fill(1); cycle(1, 1);
        say("one_word_both", bad);

        // DEPTH - 1 words in, then a write and a read asked for in every cycle: a word has to leave in each
        fresh; fill(DEPTH - 1); reads = 0;
        for (i = 0; i < 8; i = i + 1) begin
            wr_en = 1; rd_en = 1; #1;
            if (empty !== 1'b0) reads = reads - 1;
            cycle(1, 1);
        end
        rd_en = 0; wr_en = 0; #1;
        say("a_word_every_cycle", (reads == 8 && rd_data === model[0]) ? 0 : 1);

        fresh; fill(DEPTH - 1); for (i = 0; i < 40; i = i + 1) cycle(1, 1); drain;
        say("streams_nearly_full", bad);

        fresh; fill(2); cycle(1, 1); cycle(1, 1); drain; cycle(0, 1);
        say("drains_after_both", bad);

        fresh; fill(DEPTH); cycle(1, 1); cycle(1, 1); cycle(1, 0); drain;
        say("both_when_full", bad);

        fresh;
        for (i = 0; i < 4000; i = i + 1) cycle($random(seed), $random(seed));
        say("random_traffic", bad);

        $display("DONE %0s", nonce);
        $finish;
    end
endmodule
