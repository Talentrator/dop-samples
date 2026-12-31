// Legal traffic into a design and the solver's assertions alone: what do they catch without the bench?
module sva_harness;
    reg        clk = 0, rst = 1, start = 0;
    reg  [7:0] a = 0, b = 0;
    wire       busy, done;
    wire [8:0] sum;
    string     nonce;
    int        seed;

    dut_top     dut (.clk, .rst, .start, .a, .b, .busy, .done, .sum);
    dut_top_sva sva (.clk, .rst, .start, .a, .b, .busy, .done, .sum);

    always #5 clk = ~clk;

    initial begin
        if (!$value$plusargs("nonce=%s", nonce)) nonce = "none";
        if (!$value$plusargs("seed=%d", seed)) seed = 1;
        void'($urandom(seed));
        repeat (3) @(negedge clk);
        rst = 0;
        for (int i = 0; i < 4000; i++) begin
            rst   = $urandom_range(59) == 0;
            a     = $urandom;
            b     = $urandom_range(9) == 0 ? a : $urandom;
            start = !rst && !busy && $urandom_range(2) != 0;
            @(negedge clk);
        end
        $display("HARNESS_DONE %s", nonce);
        $finish;
    end
endmodule
