module serial_receive (
  input  clk,
  input  rst,
  input  line,
  output reg [7:0] data,
  output reg good,
  output reg bad
);
  reg [5:0] n;  // 0 while waiting, else the number of the next edge
  reg [7:0] s;
  wire stop = n == 6'd37;
  wire read = n[1:0] == 2'd1;
  always @(posedge clk) begin
    if (read) s <= {line, s[7:1]};
    good <= ~rst & stop & line;
    bad <= ~rst & stop & ~line;
    if (rst) begin
      n <= 6'd0;
      data <= 8'd0;
    end else begin
      if (stop & line) data <= s;
      if (stop | (line & n < 6'd2)) n <= 6'd0;
      else n <= n + 6'd1;
    end
  end
endmodule
