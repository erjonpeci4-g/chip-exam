module stack4 (
  input  clk,
  input  rst,
  input  push,
  input  pop,
  input  [3:0] din,
  output [3:0] top,
  output reg [2:0] depth,
  output reg error
);
  reg [3:0] a, b, c, d;  // a is always the top; empty places hold 0
  wire none = depth == 3'd0;
  wire down = push & ~depth[2] & (~pop | none);
  wire swap = push & pop & ~none;
  wire up = pop & ~push & ~none;
  assign top = a;
  always @(posedge clk)
    if (rst) begin
      {a, b, c, d} <= 16'd0;
      depth <= 3'd0;
      error <= 1'b0;
    end else begin
      if (down) {a, b, c, d} <= {din, a, b, c};
      else if (up) {a, b, c, d} <= {b, c, d, 4'd0};
      else if (swap) a <= din;
      depth <= depth + down - up;
      if ((push & ~pop & depth[2]) | (pop & ~push & none)) error <= 1'b1;
    end
endmodule
