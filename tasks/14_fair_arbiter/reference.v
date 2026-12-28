module fair_arbiter (
  input  clk,
  input  rst,
  input  [3:0] req,
  output [3:0] grant
);
  // done marks everyone up to and including the last one granted
  reg [2:0] done;
  wire [3:0] later = req & {1'b1, ~done};
  wire [3:0] from = |(req & {1'b1, ~done}) ? later : req;
  assign grant = from & (~from + 4'd1);
  always @(posedge clk)
    if (rst) done <= 3'b000;
    else if (|req) done <= {|grant[2:0] ? {grant[2], |grant[2:1]} : 2'b00, |grant[2:0]};
endmodule
