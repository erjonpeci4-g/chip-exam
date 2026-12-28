module moving_sum (
  input  clk,
  input  rst,
  input  valid,
  input  [7:0] x,
  output reg [9:0] sum,
  output ready
);
  reg [7:0] a, b, c, d;
  reg [2:0] n;
  assign ready = n[2];
  always @(posedge clk)
    if (rst) begin
      {a, b, c, d} <= 32'd0;
      sum <= 10'd0;
      n <= 3'd0;
    end else if (valid) begin
      {a, b, c, d} <= {x, a, b, c};
      sum <= sum + x - d;
      if (~ready) n <= n + 3'd1;
    end
endmodule
