module stopwatch (
  input  clk,
  input  rst,
  input  tick,
  input  button,
  input  clear,
  output reg [2:0] tens,
  output reg [3:0] ones,
  output reg running
);
  wire nine = ones[3] & ones[0];
  always @(posedge clk)
    if (rst) begin
      tens <= 3'd0;
      ones <= 4'd0;
      running <= 1'b0;
    end else begin
      running <= running ^ button;
      if (~running & clear) begin
        tens <= 3'd0;
        ones <= 4'd0;
      end else if (running & tick) begin
        ones <= nine ? 4'd0 : ones + 4'd1;
        if (nine) tens <= tens == 3'd5 ? 3'd0 : tens + 3'd1;
      end
    end
endmodule
