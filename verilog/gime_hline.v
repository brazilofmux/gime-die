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
// ck_n = V 9832 = V 5537, the line counter's own clock (NOT CK/16): the decodes only count while it is low.
// Both ends of the pulse are gated by the same clock, so the gating cannot change its length.
module gime_hsync(input ck_n, eol_n, eight_n, reset_n, input sync_in, other_in, output sync, other);
  assign sync  = ~((ck_n | eol_n) & reset_n & other_in);
  assign other = ~((ck_n | eight_n) & sync_in);
endmodule
// From here sync goes through two flip-flops (column 13 11685 and 13999) to one wire, hs (V 9883 = V 7823 = V 12676 = V 17284).
// hs is the timer's slow clock AND the source of the HSYNC pin. Only the flip-flops' clock pins and outputs are read; they are taken as delays.
// Their clock is the dot clock (V 11441, gime_dotclock.v), so the pin comes two dots late and moves with the video mode: tools/syncphase.py.
// The horizontal border goes through flip-flops on the same clock (column 12 10232).

// The sync outputs. hs = the wire above, vs = the field sync latch V 17633 (gime_vcount.v), both high during sync.
// csync = column 8 14978-15198 (type 132, the only copy on the chip), read transistor by transistor.
module gime_syncout(input hs, vs, output hsync_n, vsync_n, csync);
  wire both_n = ~(hs & vs);
  wire same   = ~((hs | vs) & both_n);
  assign csync = ~same;                              // = hs XOR vs. V 16064, on to a NOR and an inverter in column 11 (8124, 8229)
  wire hs_drv = ~~hs;                                // column 7 20809 (type 167): two inverting stages
  wire vs_drv = ~~vs;                                // column 5 16451, the same type
  assign hsync_n = ~hs_drv;                          // pad 38, pin 56. The pad cell inverts: one wire feeds its pull-up and its pull-down. The pins are low during sync
  assign vsync_n = ~vs_drv;                          // pad 39, pin 55. Same pad cell
endmodule

// The colour burst window, column 14 16583 (type 209, the sync latch's cell upside down) and 16804 (type 265). win = V 9929 = V 9933,
// to gime_composite.v's burst_win. Same ck_n and reset (V 8515) as the sync latch.
// open_n = V 7896, the count-10 gate. b_idle = V 6186 = horizontal blanking, 1 until count 16 (gime_hcount.v).
// close_n = column 15 NAND4 17607, V 8333. It looks only at the low four bits.
module gime_burst_gates(input [6:0] h, input b_idle, output open_n, close_n);
  assign open_n  = ~&{~h[6], ~h[2], h[3], ~h[0], h[1], b_idle};
  assign close_n = ~&h[3:0];                         // low at every count that ends in 15
endmodule
module gime_burst(input ck_n, open_n, close_n, reset_n, input shut_in, win_in, output shut, win);
  assign shut = ~((ck_n | close_n) & reset_n & win_in);
  assign win  = ~((ck_n | open_n) & shut_in);
endmodule
