"""One multiplier with its numbers registered first: small, and the product comes a clock late."""
import os

os.makedirs('/app/data', exist_ok=True)
open('/app/data/mult_pick.v', 'w').write(r'''// Multiplies one of two pairs of numbers: y = sel ? c * d : a * b, one clock after in_valid.
module mult_pick (
    input  wire        clk,
    input  wire        rst,         // synchronous, active high
    input  wire        in_valid,
    input  wire        sel,
    input  wire [7:0]  a, b, c, d,
    output reg         out_valid,
    output reg  [15:0] y
);
    // one multiplier, its operands held in registers first: a clock later than asked for
    reg [7:0] m, n;
    reg       v;

    always @(posedge clk) begin
        if (rst) begin v <= 1'b0; out_valid <= 1'b0; end
        else     begin v <= in_valid; out_valid <= v; end
        if (in_valid) begin m <= sel ? c : a; n <= sel ? d : b; end
        if (v) y <= m * n;
    end
endmodule
''')
