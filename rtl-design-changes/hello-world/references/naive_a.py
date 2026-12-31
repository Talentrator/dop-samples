"""naive_a: enable wins over load, so a load is lost whenever the counter is also counting."""

from pathlib import Path

FILES = {
    'data/counter.v': "// An 8-bit up counter with an enable and a synchronous load.\nmodule counter (\n    input  wire       clk,\n    input  wire       rst_n,    // asynchronous, active low\n    input  wire       en,       // count up by one\n    input  wire       load,     // take d; wins over en\n    input  wire [7:0] d,        // the value to load\n    output reg  [7:0] q\n);\n    always @(posedge clk or negedge rst_n)\n        if (!rst_n)  q <= 8'd0;\n        else if (en) q <= q + 8'd1;\n        else if (load) q <= d;\nendmodule\n",
}

for name, body in FILES.items():
    path = Path("/app") / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
