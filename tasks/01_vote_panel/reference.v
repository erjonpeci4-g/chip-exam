module vote_panel (
  input  [4:0] yes,
  input  veto,
  output [2:0] count,
  output passed,
  output unanimous
);
  assign count = yes[0] + yes[1] + yes[2] + yes[3] + yes[4];
  assign passed = (count >= 3) & ~veto;
  assign unanimous = (count == 5) & ~veto;
endmodule
