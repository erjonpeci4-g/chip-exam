module button_edge (
  input  clk,
  input  rst,
  input  btn,
  output pressed,
  output released,
  output reg held
);
  always @(posedge clk) held <= btn & ~rst;
  assign pressed = btn & ~held;
  assign released = ~btn & held;
endmodule
