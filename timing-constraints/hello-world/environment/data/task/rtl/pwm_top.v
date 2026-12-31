// An 8-bit PWM: pwm is high for `duty` of every 256 clocks.
module pwm_top (
    input  wire       clk,
    input  wire       rst_n,     // asynchronous, active low
    input  wire       load,
    input  wire [7:0] duty,
    output reg        pwm
);
    reg [7:0] cnt_q, duty_q;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            cnt_q  <= 8'd0;
            duty_q <= 8'd0;
            pwm    <= 1'b0;
        end else begin
            cnt_q <= cnt_q + 8'd1;
            if (load) duty_q <= duty;
            pwm <= (cnt_q < duty_q);
        end
    end
endmodule
