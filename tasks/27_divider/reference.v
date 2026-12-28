module divider (
  input  clk,
  input  rst,
  input  start,
  input  [7:0] n,
  input  [7:0] d,
  output reg [7:0] quotient,
  output reg [7:0] rest,
  output reg busy,
  output reg done
);
  reg [7:0] r, q, by;
  reg [2:0] i;
  wire [8:0] up = {r, q[7]};
  wire [9:0] less = up - {1'b0, by};
  wire fits = ~less[9];
  wire [7:0] r2 = fits ? less[7:0] : up[7:0];
  wire last = busy & &i;
  always @(posedge clk) begin
    done <= last & ~rst;
    busy <= ~rst & (busy ? ~last : start);
    if (rst) {quotient, rest} <= 16'd0;
    else if (last) {quotient, rest} <= {q[6:0], fits, r2};
    if (busy) begin
      r <= r2;
      q <= {q[6:0], fits};
      i <= i + 3'd1;
    end else begin
      r <= 8'd0;
      q <= n;
      by <= d;
      i <= 3'd0;
    end
  end
endmodule
