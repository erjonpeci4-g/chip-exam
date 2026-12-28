module bar_meter (
  input  [3:0] level,
  input  dot,
  output [7:0] led
);
  wire [7:0] bar = {level > 7, level > 6, level > 5, level > 4, level > 3, level > 2, level > 1, level > 0};
  assign led = dot ? bar & ~(bar >> 1) : bar;
endmodule
