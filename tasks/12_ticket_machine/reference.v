module ticket_machine (
  input  clk,
  input  rst,
  input  [1:0] coin,
  input  cancel,
  output reg ticket,
  output [5:0] change,
  output [5:0] credit
);
  // every amount is a multiple of 5, so count in fives
  reg [3:0] back;
  reg [2:0] have;
  wire [3:0] total = have + (coin == 2'd3 ? 3'd4 : {1'b0, coin});
  wire enough = total >= 4'd6;
  assign change = {back, 2'b00} + back;
  assign credit = {have, 2'b00} + have;
  always @(posedge clk) begin
    ticket <= ~rst & ~cancel & enough;
    back <= rst ? 4'd0 : cancel ? total : enough ? total - 4'd6 : 4'd0;
    have <= rst | cancel | enough ? 3'd0 : total[2:0];
  end
endmodule
