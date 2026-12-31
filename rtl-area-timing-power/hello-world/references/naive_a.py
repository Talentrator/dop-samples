"""Shares only the low halves of the multipliers: smaller, and not small enough for the lower targets."""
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
    // shares the partial products of the low halves only, and keeps two of everything else
    wire [7:0]  m = sel ? c : a;
    wire [3:0]  n = sel ? d[3:0] : b[3:0];
    wire [11:0] low = m * n;
    wire [11:0] ab  = a * b[7:4];
    wire [11:0] cd  = c * d[7:4];

    always @(posedge clk) begin
        if (rst) out_valid <= 1'b0;
        else     out_valid <= in_valid;
        if (in_valid) y <= low + {sel ? cd : ab, 4'b0000};
    end
endmodule
''')
