"""Chooses the numbers first, so one multiplier does the work of two."""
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
    // one multiplier: choose the numbers first, then multiply
    wire [7:0]  m = sel ? c : a;
    wire [7:0]  n = sel ? d : b;
    wire [15:0] p = m * n;

    always @(posedge clk) begin
        if (rst) out_valid <= 1'b0;
        else     out_valid <= in_valid;
        if (in_valid) y <= p;
    end
endmodule
''')
