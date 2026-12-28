module gray_dial (
  input  [3:0] gray,
  output [3:0] position,
  output north
);
  assign position = {gray[3], ^gray[3:2], ^gray[3:1], ^gray};
  assign north = ~|gray[2:1] & ~(gray[3] & gray[0]);
endmodule
