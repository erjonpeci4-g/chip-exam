module fifo4 (
  input  clk,
  input  rst,
  input  push,
  input  pop,
  input  [7:0] din,
  output [7:0] front,
  output reg [2:0] count,
  output full,
  output empty
);
  reg [7:0] store [0:3];
  reg [1:0] rp;
  wire [1:0] wp = rp + count[1:0];
  assign full = count[2];
  assign empty = count == 3'd0;
  assign front = empty ? 8'd0 : store[rp];
  wire put = push & ~full;
  wire take = pop & ~empty;
  always @(posedge clk) begin
    if (put) store[wp] <= din;
    if (rst) begin
      rp <= 2'd0;
      count <= 3'd0;
    end else begin
      if (take) rp <= rp + 2'd1;
      count <= count + put - take;
    end
  end
endmodule
