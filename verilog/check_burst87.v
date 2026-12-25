// The 1987's burst counts and text clear against the 1986's gates, for every input.
module check_burst87(input [6:0] h, input idle, row3, reset_n, output ok);
  wire o6, c6, o7, c7, clr;
  gime_burst_gates   u6(h, idle, o6, c6);
  gime87_burst_gates u7(h, idle, o7, c7);
  gime87_dotclear    d7(row3, reset_n, clr);
  wire in_line = h < 7'd16;                                              // b_idle is 1 only outside the visible part; from 0 to 15 the window is counts 10 to 14
  assign ok = o6 == o7 && c6 == c7 && clr == ~(row3 | ~reset_n) && (!(in_line && idle) || (~o7 == (h == 7'd10) && ~c7 == (h == 7'd15)));
endmodule
