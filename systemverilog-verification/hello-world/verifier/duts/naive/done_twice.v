// Wrong: done stays up for two clocks when the sum is 256 or more.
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
    reg       again;
    reg [2:0] left;         // clocks still to wait

    always @(posedge clk) begin
        done <= done && !again && sum[8];
        again <= done;
        if (rst) begin
            busy <= 1'b0;
        end else if (busy) begin
            if (left == 0) begin
                busy <= 1'b0;
                done <= 1'b1;
                sum  <= x + y;
            end else left <= left - 1'b1;
        end else if (start) begin
            busy <= 1'b1;
            left <= 3'd2;
            x    <= a;
            y    <= b;
        end
    end
endmodule
