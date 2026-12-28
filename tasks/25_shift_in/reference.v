module shift_in (
  input  clk,
  input  rst,
  input  sclk,
  input  cs_n,
  input  mosi,
  output reg [7:0] data,
  output reg ready,
  output reg [2:0] bits
);
  reg [6:0] s;
  reg old;
  wire read = sclk & ~old & ~cs_n;
  wire last = read & &bits;
  always @(posedge clk) begin
    old <= sclk & ~rst;
    ready <= last & ~rst;
    if (read) s <= {s[5:0], mosi};
    if (rst) data <= 8'd0;
    else if (last) data <= {s, mosi};
    if (rst | cs_n) bits <= 3'd0;
    else if (read) bits <= bits + 3'd1;
  end
endmodule
