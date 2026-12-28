module crossing (
  input  clk,
  input  rst,
  input  button,
  output reg [1:0] car,
  output walk,
  output reg wait_light
);
  reg [2:0] n;
  wire want = wait_light | button;
  wire next = car == 2'd0 ? (n == 3'd7 & want) : car == 2'd1 ? n == 3'd1 : n == 3'd4;
  assign walk = car[1];
  always @(posedge clk)
    if (rst) begin
      car <= 2'd0;
      wait_light <= 1'b0;
      n <= 3'd0;
    end else begin
      wait_light <= want & ~(car[0] & next);
      if (next) begin
        n <= 3'd0;
        car <= {car[0], ~|car};
      end else if (n != 3'd7) n <= n + 3'd1;
    end
endmodule
