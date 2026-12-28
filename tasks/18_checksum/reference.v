module checksum (
  input  clk,
  input  rst,
  input  start,
  input  valid,
  input  [7:0] data,
  output reg [7:0] crc,
  output ok
);
  reg [7:0] c;
  integer i;
  assign ok = ~|crc;
  always @* begin
    c = start ? 8'hFF : crc;
    if (valid) begin
      c = c ^ data;
      for (i = 0; i < 8; i = i + 1) c = {c[6:0], 1'b0} ^ (c[7] ? 8'h07 : 8'h00);
    end
  end
  always @(posedge clk) crc <= rst ? 8'hFF : c;
endmodule
