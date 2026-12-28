module clock_hour (
  input  clk,
  input  rst,
  input  tick,
  output reg [3:0] hour,
  output reg pm
);
  always @(posedge clk)
    if (rst) begin
      hour <= 4'd12;
      pm <= 1'b0;
    end else if (tick) begin
      hour <= hour == 4'd12 ? 4'd1 : hour + 4'd1;
      if (hour == 4'd11) pm <= ~pm;
    end
endmodule
