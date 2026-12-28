module oldest_of_four (
  input  clk,
  input  rst,
  input  touch,
  input  [1:0] place,
  output [1:0] oldest,
  output [1:0] newest,
  output same
);
  // the places in order of use, a is the oldest
  reg [1:0] a, b, c, d;
  assign oldest = a;
  assign newest = d;
  assign same = touch & place == d;
  wire at_a = place == a;
  wire at_b = place == b;
  always @(posedge clk)
    if (rst) {a, b, c, d} <= {2'd0, 2'd1, 2'd2, 2'd3};
    else if (touch & ~same) begin
      if (at_a) a <= b;
      if (at_a | at_b) b <= c;
      c <= d;
      d <= place;
    end
endmodule
