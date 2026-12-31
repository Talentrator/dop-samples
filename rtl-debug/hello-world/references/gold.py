"""Counts a write and a read in the same cycle as no change."""
import os

os.makedirs('/app/data/rtl', exist_ok=True)
open('/app/data/rtl/fifo_ctrl.v', 'w').write(r'''// The FIFO's pointers and word count.
module fifo_ctrl #(parameter AW = 2) (
    input  wire          clk,
    input  wire          rst,
    input  wire          push,
    input  wire          pop,
    output reg  [AW-1:0] wptr,
    output reg  [AW-1:0] rptr,
    output wire          full,
    output wire          empty,
    output reg  [AW:0]   level
);
    assign full  = level[AW];
    assign empty = (level == 0);

    always @(posedge clk) begin
        if (rst) begin
            wptr  <= 0;
            rptr  <= 0;
            level <= 0;
        end else begin
            if (push) wptr <= wptr + 1'b1;
            if (pop)  rptr <= rptr + 1'b1;
            if (push && !pop) level <= level + 1'b1;
            else if (pop && !push) level <= level - 1'b1;
        end
    end
endmodule
''')
