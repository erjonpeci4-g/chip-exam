module speed_limit (
  input  clk,
  input  rst,
  input  ask,
  output allow,
  output reg [3:0] tokens
);
  reg [1:0] timer;
  wire add = &timer;
  assign allow = ask & |tokens;
  always @(posedge clk)
    if (rst) begin
      timer <= 2'd0;
      tokens <= 4'd8;
    end else begin
      timer <= timer + 2'd1;
      if (allow & ~add) tokens <= tokens - 4'd1;
      else if (add & ~allow & ~tokens[3]) tokens <= tokens + 4'd1;
    end
endmodule
