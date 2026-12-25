// The last two pieces of the 1987 GIME that had been taken from the 1986. NOTES.md has the coordinates. Both are the 1986's gates.
// Opening and closing count of the colour burst window (the latch behind them is 8 7138 + 6928, gime_burst).
module gime87_burst_gates(input [6:0] h, input b_idle, output open_n, close_n);
  assign open_n  = ~&{~h[6], h[3], ~h[2], h[1], ~h[0], b_idle};          // NAND6 9 7208: 7436, 7332, 7295, 7401, 7366, 7262. Count 10, in blanking
  assign close_n = ~&h[3:0];                                             // NAND4 10 7628: 7644, 7680, 7749, 7715. Every count that ends in 15
endmodule
// Clear of the seven cells of the text shift register, active low: no letter dots on rows 8 to 15 of a text line.
module gime87_dotclear(input row3, reset_n, output clr_n);
  wire reset = ~reset_n;                                                 // inverter 1 10673
  assign clr_n = ~(row3 | reset);                                        // NOR2 0 10806
endmodule
