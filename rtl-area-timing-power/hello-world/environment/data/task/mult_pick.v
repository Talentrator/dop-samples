// Multiplies one of two pairs of numbers: y = sel ? c * d : a * b, one clock after in_valid.
module mult_pick (
    input  wire        clk,
    input  wire        rst,         // synchronous, active high
    input  wire        in_valid,
    input  wire        sel,
    input  wire [7:0]  a, b, c, d,
    output reg         out_valid,
    output reg  [15:0] y
);
    wire [15:0] ab = a * b;
    wire [15:0] cd = c * d;

    always @(posedge clk) begin
        if (rst) out_valid <= 1'b0;
        else     out_valid <= in_valid;
        if (in_valid) y <= sel ? cd : ab;
    end
endmodule
