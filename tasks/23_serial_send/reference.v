module serial_send (
  input  clk,
  input  rst,
  input  send,
  input  [7:0] data,
  output line,
  output reg busy
);
  reg [9:0] bits;
  reg [5:0] n;
  assign line = ~busy | bits[0];
  always @(posedge clk)
    if (rst) busy <= 1'b0;
    else if (~busy) begin
      busy <= send;
      bits <= {^data, data, 1'b0};
      n <= 6'd0;
    end else begin
      n <= n + 6'd1;
      if (&n[1:0]) bits <= {1'b1, bits[9:1]};
      if (n == 6'd43) busy <= 1'b0;
    end
endmodule
