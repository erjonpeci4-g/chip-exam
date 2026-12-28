module code_lock (
  input  clk,
  input  rst,
  input  press,
  input  [3:0] key,
  output reg open,
  output reg [1:0] fails,
  output alarm
);
  reg [1:0] place;
  reg bad;
  reg [3:0] want;
  assign alarm = &fails;
  always @*
    case (place)
      2'd0: want = 4'd3;
      2'd1: want = 4'd1;
      2'd2: want = 4'd4;
      2'd3: want = 4'd2;
    endcase
  wire wrong = (bad & |place) | key != want;
  always @(posedge clk)
    if (rst) begin
      open <= 1'b0;
      fails <= 2'd0;
      place <= 2'd0;
      bad <= 1'b0;
    end else if (press & ~alarm) begin
      place <= place + 2'd1;
      bad <= wrong;
      open <= &place & ~wrong;
      if (&place) fails <= wrong ? fails + 2'd1 : 2'd0;
    end
endmodule
