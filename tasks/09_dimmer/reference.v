module dimmer (
  input  clk,
  input  rst,
  input  [3:0] level,
  output lamp,
  output round
);
  reg [3:0] n;
  assign round = n == 4'd14;
  assign lamp = n < level;
  always @(posedge clk) n <= rst | round ? 4'd0 : n + 4'd1;
endmodule
