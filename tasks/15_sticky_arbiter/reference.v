module sticky_arbiter (
  input  clk,
  input  rst,
  input  [3:0] req,
  output reg [3:0] grant,
  output busy
);
  assign busy = |grant;
  always @(posedge clk)
    if (rst) grant <= 4'd0;
    else if (~|(grant & req)) grant <= req & (~req + 4'd1);
endmodule
