module lead_zeros (
  input  [7:0] x,
  output [3:0] count,
  output none
);
  wire hi = |x[7:4];
  wire [3:0] n = hi ? x[7:4] : x[3:0];
  assign none = ~|x;
  assign count = none ? 4'd8 : {1'b0, ~hi, ~|n[3:2], ~n[3] & (n[2] | ~n[1])};
endmodule
