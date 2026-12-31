"""Refuses the read when a word is written: the count is right, and the FIFO no longer passes a word every cycle."""
import os

os.makedirs('/app/data/rtl', exist_ok=True)
open('/app/data/rtl/byte_fifo.v', 'w').write(r'''// A small first-word-fall-through FIFO: 2**AW words of W bits.
module byte_fifo #(parameter W = 8, parameter AW = 2) (
    input  wire         clk,
    input  wire         rst,        // synchronous, active high
    input  wire         wr_en,
    input  wire [W-1:0] wr_data,
    input  wire         rd_en,
    output wire [W-1:0] rd_data,    // the oldest word, valid while empty is 0
    output wire         full,
    output wire         empty,
    output wire [AW:0]  level       // words held
);
    wire          push = wr_en && !full;
    wire          pop  = rd_en && !empty && !push;
    wire [AW-1:0] wptr, rptr;

    fifo_ctrl #(.AW(AW)) u_ctrl (
        .clk(clk), .rst(rst), .push(push), .pop(pop),
        .wptr(wptr), .rptr(rptr), .full(full), .empty(empty), .level(level));

    fifo_mem #(.W(W), .AW(AW)) u_mem (
        .clk(clk), .we(push), .waddr(wptr), .wdata(wr_data), .raddr(rptr), .rdata(rd_data));
endmodule
''')
