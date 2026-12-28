module secret_knock (
  input  clk,
  input  rst,
  input  valid,
  input  knock,
  output reg hit,
  output reg [3:0] hits
);
  // s: how much of 1011 has been heard so far (0 to 3)
  reg [1:0] s;
  wire found = valid & knock & &s;
  always @(posedge clk)
    if (rst) begin
      s <= 2'd0;
      hit <= 1'b0;
      hits <= 4'd0;
    end else begin
      hit <= found;
      if (found & ~&hits) hits <= hits + 4'd1;
      if (valid) s <= knock ? {s == 2'd2, 1'b1} : {s[0], 1'b0};
    end
endmodule
