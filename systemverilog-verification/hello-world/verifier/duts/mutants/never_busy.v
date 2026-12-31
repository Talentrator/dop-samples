// Mutant: busy is dropped a clock too soon.
module dut_top (
    input  wire       clk,
    input  wire       rst,
    input  wire       start,
    input  wire [7:0] a,
    input  wire [7:0] b,
    output reg        busy,
    output reg        done,
    output reg  [8:0] sum
);
    reg [7:0] x, y;
    reg [2:0] left;         // clocks still to wait

    always @(posedge clk) begin
        done <= 1'b0;
        if (rst) begin
            busy <= 1'b0;
        end else if (busy) begin
            if (left == 0) begin
                busy <= 1'b0;
                done <= 1'b1;
                sum  <= x + y;
            end else begin left <= left - 1'b1; if (left == 1) busy <= 1'b0; end
        end else if (start) begin
            busy <= 1'b1;
            left <= 3'd2;
            x    <= a;
            y    <= b;
        end
    end
endmodule
