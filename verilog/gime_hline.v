// End of the scan line and horizontal sync (1986 GIME). NOTES.md has the coordinates. Uses the counter h of gime_hcount.v; one count = 16 crystal clocks.
// The line ends itself: the gate "112 and up" goes across the chip to a flip-flop in column 3, which comes back as the counter's clear.
// The flip-flop is one count late and holds the clear over the next edge, so count 0 lasts twice: 112 + 2 = 114 counts a line.

// The gates. eol_n = column 17 NAND3 18297 (V 6701 = V 7954); eight_n = column 15 NAND4 20118 (V 9150).
module gime_hline_gates(input [6:0] h, output eol_n, eight_n);
  assign eol_n   = ~&{h[6], h[5], h[4]};             // low from 112
  assign eight_n = ~&{h[3], ~h[4], ~h[5], ~h[6]};    // low from 8 to 15
endmodule

// One clock (NOT CK/16) of the counter and of the flip-flop column 3 14725. clear low = reset or q (column 3 AND2 14560, V 21671).
module gime_hstep(input [6:0] h, input q, reset_n, output [6:0] h_next, output q_next);
  wire eol_n, eight_n;
  gime_hline_gates g(h, eol_n, eight_n);
  assign q_next = reset_n & ~eol_n;                  // through the column 4 inverter 16336
  wire clear_n_before = reset_n & ~q;                // still low at the edge itself
  wire clear_n_after  = reset_n & ~q_next;           // low as soon as the flip-flop has changed
  assign h_next = (clear_n_before & clear_n_after) ? h + 7'd1 : 7'd0;
endmodule

// The sync latch, column 14 16944 (type 206) and 17119 (type 265). sync = V 9596, high from 112 to 8, also after reset.
// ck_n = V 8612: the decodes only count while it is low. Its source is NOT READ; the sense follows from the gates.
module gime_hsync(input ck_n, eol_n, eight_n, reset_n, input sync_in, other_in, output sync, other);
  assign sync  = ~((ck_n | eol_n) & reset_n & other_in);
  assign other = ~((ck_n | eight_n) & sync_in);
endmodule
// From here sync goes through two flip-flops (column 13 11685 and 13999) to V 7823, the timer's slow clock.
// Only their clock pins and outputs are read. NOT READ: the way to the HSYNC pin (56), and the polarity there.
