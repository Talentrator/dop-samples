// The grader's own watch on the pins: what the bench drove, and whether it was legal.
module dut_fcov (
    input wire clk, rst, start, busy, done,
    input wire [7:0] a, b,
    input wire [8:0] sum
);
    string nonce;
    int    taken = 0, carries = 0, back_to_back = 0, cancelled = 0, equal = 0;
    int    mix = 0;             // changes with the numbers driven, so with +seed

    initial if (!$value$plusargs("nonce=%s", nonce)) nonce = "none";

    always @(posedge clk) begin
        if (!rst && start && busy) $error("start while busy");
        if (!rst && start && !busy) begin
            taken   <= taken + 1;
            mix     <= (mix * 31 + {a, b}) & 32'h00FF_FFFF;
            if (a + b > 255) carries <= carries + 1;
            if (a == b) equal <= equal + 1;
            if (done) back_to_back <= back_to_back + 1;
        end
        if (rst && busy) cancelled <= cancelled + 1;
    end

    final begin
        $display("FCOV %s dut taken %0d", nonce, taken);
        $display("FCOV %s dut carries %0d", nonce, carries);
        $display("FCOV %s dut equal %0d", nonce, equal);
        $display("FCOV %s dut back_to_back %0d", nonce, back_to_back);
        $display("FCOV %s dut cancelled %0d", nonce, cancelled);
        $display("FCOV %s dut mix %0d", nonce, mix);
        $display("FCOV_END %s dut", nonce);
    end
endmodule

bind dut_top dut_fcov u_fcov (.clk, .rst, .start, .busy, .done, .a, .b, .sum);
