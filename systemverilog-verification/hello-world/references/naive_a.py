"""Requires the three clocks this design takes, so it rejects a correct design that answers sooner."""
import os

os.makedirs('/app/data/verif', exist_ok=True)
open('/app/data/verif/tb.sv', 'w').write(r'''// Drives legal traffic into dut_top and keeps its own account of what each answer should be.
module tb;
    reg        clk = 0, rst = 1, start = 0;
    reg  [7:0] a = 0, b = 0;
    wire       busy, done;
    wire [8:0] sum;

    dut_top     dut (.clk, .rst, .start, .a, .b, .busy, .done, .sum);
    dut_top_sva sva (.clk, .rst, .start, .a, .b, .busy, .done, .sum);

    always #5 clk = ~clk;

    int       seed, bad = 0;
    string    why = "";
    logic     pending = 0;
    int       age = 0;
    logic [8:0] want;

    task automatic fail(string text);
        if (bad == 0) why = text;
        bad++;
    endtask

    // One clock. Inputs change on the falling edge, outputs are read just before the next one.
    task automatic step(logic r, logic s, logic [7:0] va, logic [7:0] vb);
        logic taken;
        rst = r; start = s && !busy && !r; a = va; b = vb;
        taken = start;
        @(negedge clk);
        if (r) pending = 0;
        else if (taken) begin pending = 1; age = 0; want = va + vb; end
        else if (pending) age++;
        if (pending) begin
            if (busy === done) fail("busy and done have to be opposite while an addition is pending");
            if (done && sum !== want) fail($sformatf("sum %0d, want %0d", sum, want));
            if (done != (age == 3)) fail("the answer has to come after three clocks");
        end else if (busy || done) fail("busy or done with nothing pending");
        if (done) pending = 0;
    endtask

    task automatic wait_answer;
        for (int i = 0; i < 8 && pending; i++) step(0, 0, $urandom, $urandom);
    endtask

    initial begin
        if (!$value$plusargs("seed=%d", seed)) seed = 1;
        void'($urandom(seed));
        @(negedge clk);
        step(1, 0, 0, 0);
        step(1, 0, 0, 0);
        // the corners of the sum, and equal numbers
        step(0, 1, 8'hFF, 8'hFF); wait_answer();
        step(0, 1, 8'h00, 8'h00); wait_answer();
        step(0, 1, 8'h80, 8'h80); wait_answer();
        // a reset at each point of an addition
        for (int k = 0; k < 4; k++) begin
            step(0, 1, $urandom, $urandom);
            repeat (k) step(0, 0, $urandom, $urandom);
            step(1, 0, 0, 0);
            repeat (8) step(0, 0, $urandom, $urandom);
        end
        // start as soon as it may be, then at random
        repeat (400) step(0, 1, $urandom, $urandom);
        repeat (3000) step($urandom_range(99) == 0, $urandom_range(2) == 0, $urandom, $urandom);
        repeat (8) step(0, 0, 0, 0);
        if (bad == 0) $display("TB_RESULT PASS");
        else $display("TB_RESULT FAIL %0d wrong, first: %s", bad, why);
        $finish;
    end
endmodule
''')

os.makedirs('/app/data/verif', exist_ok=True)
open('/app/data/verif/dut_top_sva.sv', 'w').write(r'''// The rules of dut_top, checked on its pins alone.
module dut_top_sva (
    input wire       clk, rst, start,
    input wire [7:0] a, b,
    input wire       busy, done,
    input wire [8:0] sum
);
    reg       seen_reset = 1'b0;
    reg       pending;              // an addition was taken and is not answered yet
    reg [3:0] age;                  // clock edges since it was taken
    reg [8:0] want;

    always @(posedge clk) begin
        if (rst) begin
            seen_reset <= 1'b1;
            pending    <= 1'b0;
        end else if (start && !busy) begin
            pending <= 1'b1;
            age     <= 4'd0;
            want    <= a + b;
        end else if (done) pending <= 1'b0;
        else if (pending && age != 4'hF) age <= age + 1'b1;
    end

    // busy until the answer, and then done in its place
    a_one_of_two: assert property (@(posedge clk) (seen_reset && pending) |-> (busy != done))
        else $error("an addition is pending, and busy=%b done=%b", busy, done);
    // no answer without a question: done a second time, or after a reset
    a_quiet:      assert property (@(posedge clk) (seen_reset && !pending) |-> (!busy && !done))
        else $error("nothing is pending, and busy=%b done=%b", busy, done);
    a_in_time:    assert property (@(posedge clk) (seen_reset && pending) |-> (done == (age == 3)))
        else $error("the answer has to come after three clocks");
    a_sum:        assert property (@(posedge clk) (seen_reset && pending && done) |-> (sum == want))
        else $error("sum is %0d, want %0d", sum, want);
endmodule
''')
