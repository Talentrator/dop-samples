// An 8-bit up counter with an enable.
module counter (
    input  wire       clk,
    input  wire       rst_n,    // asynchronous, active low
    input  wire       en,       // count up by one
    input  wire       load,     // not used yet
    input  wire [7:0] d,        // not used yet
    output reg  [7:0] q
);
    always @(posedge clk or negedge rst_n)
        if (!rst_n)  q <= 8'd0;
        else if (en) q <= q + 8'd1;
endmodule
