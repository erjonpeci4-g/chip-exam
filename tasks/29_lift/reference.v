module lift (
  input  clk,
  input  rst,
  input  [3:0] call,
  output reg [1:0] floor,
  output door,
  output reg up
);
  reg [3:0] wait_for;
  reg [1:0] left;
  wire [3:0] calls = wait_for | call;
  wire [3:0] here = 4'b0001 << floor;
  wire above = |(calls[3:1] & {1'b1, ~floor[1], ~|floor});
  wire below = |(calls[2:0] & {&floor, floor[1], |floor});
  wire at = |(calls & here);
  wire go_up = up ? above : ~below;
  assign door = |left;
  always @(posedge clk)
    if (rst) begin
      floor <= 2'd0;
      up <= 1'b1;
      wait_for <= 4'd0;
      left <= 2'd0;
    end else begin
      wait_for <= calls & ~(door | at ? here : 4'd0);
      if (door) left <= left - 2'd1;
      else if (at) left <= 2'd3;
      else if (above | below) begin
        up <= go_up;
        floor <= floor + {~go_up, 1'b1};
      end
    end
endmodule
