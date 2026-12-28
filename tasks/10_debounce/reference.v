module debounce (
  input  clk,
  input  rst,
  input  noisy,
  output reg clean,
  output waiting
);
  reg [1:0] n;
  assign waiting = |n;
  always @(posedge clk)
    if (rst) begin
      n <= 2'd0;
      clean <= 1'b0;
    end else if (noisy == clean) n <= 2'd0;
    else begin
      n <= n + 2'd1;
      if (n == 2'd3) clean <= noisy;
    end
endmodule
