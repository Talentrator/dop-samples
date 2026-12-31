// The failure, as it was seen: one word in the FIFO, and in one cycle it is read while the next is written.
`timescale 1ns/1ps
module tb_smoke;
    reg clk = 0, rst = 1, wr_en = 0, rd_en = 0;
    reg [7:0] wr_data = 0;
    wire [7:0] rd_data;
    wire full, empty;
    wire [2:0] level;
    byte_fifo dut (.clk(clk), .rst(rst), .wr_en(wr_en), .wr_data(wr_data), .rd_en(rd_en),
                   .rd_data(rd_data), .full(full), .empty(empty), .level(level));
    always #5 clk = ~clk;
    initial begin
        repeat (2) @(negedge clk);
        rst = 0; wr_en = 1; wr_data = 8'h11;
        @(negedge clk);
        wr_data = 8'h22; rd_en = 1;
        @(negedge clk);
        wr_en = 0; rd_en = 0;
        if (level == 1 && rd_data == 8'h22) $display("smoke: ok");
        else $display("smoke: FAILED, one word written and one read, and level went from 1 to %0d", level);
        $finish;
    end
endmodule
