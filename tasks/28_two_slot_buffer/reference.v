module two_slot_buffer (
  input  clk,
  input  rst,
  input  in_valid,
  input  [7:0] in_data,
  output in_ready,
  output out_valid,
  output [7:0] out_data,
  input  out_ready
);
  reg [7:0] a, b;  // a is the oldest number, or 0 when empty
  reg one, two;
  assign in_ready = ~two;
  assign out_valid = one;
  assign out_data = a;
  wire put = in_valid & ~two;
  wire take = one & out_ready;
  wire left = one & (two | ~take);  // something stays in or moves to the front
  always @(posedge clk) begin
    if (~two) b <= in_data;
    if (rst) begin
      a <= 8'd0;
      one <= 1'b0;
      two <= 1'b0;
    end else begin
      one <= put | left;
      two <= two ? ~take : put & one & ~take;
      if (take | ~one) a <= two ? b : put ? in_data : 8'd0;
    end
  end
endmodule
