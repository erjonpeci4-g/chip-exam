module room_counter (
  input  clk,
  input  rst,
  input  enter,
  input  leave,
  output reg [6:0] people,
  output full,
  output empty
);
  assign full = people == 7'd100;
  assign empty = people == 7'd0;
  always @(posedge clk)
    if (rst) people <= 7'd0;
    else if (enter & ~leave & ~full) people <= people + 7'd1;
    else if (leave & ~enter & ~empty) people <= people - 7'd1;
endmodule
