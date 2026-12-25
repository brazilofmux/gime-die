// Test only. A free running divider, any use of the RESET pin at any moment.
module check_reset86 (input ck, rst_n, test_pin);
  reg [4:0] div = 0; always @(negedge ck) div <= div + 5'd1;
  wire line_n, div_n; reg ck_d = 0;
  gime_reset_line l (.rst_n(rst_n), .ck16(div[3]), .ck32(div[4]), .line_n(line_n));
  gime_reset_div d (.rst_n(rst_n), .test_pin(test_pin), .div_n(div_n));
  reg was = 0, up = 0; reg [4:0] div_was = 0; always @($global_clock) begin was <= line_n; div_was <= div; up <= 1; end
  always @* begin
    if (up && was != line_n) assert (div == 5'd8 && div_was == 5'd7);  // the line logic is let go (and stopped) only here: CK/16 rises, CK/32 low
    assert (div_n == (rst_n | test_pin));                              // TEST high: RESET does not reach the divider
  end
endmodule
