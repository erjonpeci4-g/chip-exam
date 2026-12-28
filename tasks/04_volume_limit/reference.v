module volume_limit (
  input  [7:0] x,
  input  [6:0] limit,
  output [7:0] y,
  output clipped
);
  wire signed [7:0] s = x;
  wire signed [7:0] top = {1'b0, limit};
  wire signed [7:0] low = -top;
  wire over = s > top;
  wire under = s < low;
  assign y = over ? top : under ? low : x;
  assign clipped = over | under;
endmodule
