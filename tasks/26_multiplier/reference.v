module multiplier (
  input  clk,
  input  rst,
  input  start,
  input  [7:0] a,
  input  [7:0] b,
  output reg [15:0] product,
  output reg busy,
  output reg done
);
  reg [7:0] m, hi;
  reg [7:0] lo;
  reg [2:0] n;
  wire [8:0] sum = hi + (lo[0] ? m : 8'd0);
  wire last = busy & &n;
  always @(posedge clk) begin
    done <= last & ~rst;
    busy <= ~rst & (busy ? ~last : start);
    if (rst) product <= 16'd0;
    else if (last) product <= {sum, lo[7:1]};
    if (busy) begin
      {hi, lo} <= {sum, lo[7:1]};
      n <= n + 3'd1;
    end else begin
      m <= a;
      lo <= b;
      hi <= 8'd0;
      n <= 3'd0;
    end
  end
endmodule
