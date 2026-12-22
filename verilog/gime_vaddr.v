// Two parts of the screen address logic (1986 GIME), columns 17-19. NOTES.md has the coordinates.
// 1. The horizontal offset counter: seven loadable ripple stages and their load gates.
//    d = data bits 0-6 of FF9F, latches 125 126 124 114 117 118 115. The register's bit 7, latch 121, is HVEN and has no stage.
// 2. gime_hven_clocks, at the end: how HVEN changes the clocks of the FF9E counter (screen start address, low byte).
// INFERRED: the flip-flop's own set, clear and toggle behaviour is taken from the row counter, which uses the same cell.

// load gates: AND-OR-INVERT for clear, NAND for set. Both outputs are active low.
module gime_vaddr_load(input reset, load, input [6:0] d, output [6:0] clr_n, set_n);
  wire [6:0] dn = ~d;                                    // the latches' inverse outputs, which is what the clear gates take
  assign clr_n = ~({7{reset}} | ({7{load}} & dn));
  assign set_n = ~({7{load}} & ~dn);
endmodule

// one step of the counter: q before, q_next after. tick = the clock of stage 0 fires.
module gime_vaddr(input [6:0] q, input tick, reset, load, input [6:0] d, output [6:0] q_next);
  wire [6:0] clr_n, set_n;
  gime_vaddr_load g(reset, load, d, clr_n, set_n);
  wire [7:0] t; assign t[0] = tick;
  genvar i;
  generate for (i = 0; i < 7; i = i + 1) begin : s
    assign t[i+1] = t[i] & q[i];                         // each stage is clocked by the inverse output of the one before: it turns over on 1 -> 0
    assign q_next[i] = ~clr_n[i] ? 1'b0 : ~set_n[i] ? 1'b1 : q[i] ^ t[i];
  end endgenerate
endmodule

// Clock gates of stages 0-5 of the FF9E counter (data bits 0-5 = address bits A3-A8; latches 123 127 122, column 16 12940, 120 119).
// src0-src4 and carry5 are the normal ripple clocks, which come through further mode logic that is NOT read yet.
// hold_n (V 4527) reaches stages 1-4; stage 0 has another gate output in that place (V 4716). Neither is named.
module gime_hven_clocks(input hven, input [4:0] src, input hold0_n, hold_n, input carry5, row_pulse, output [5:0] ck);
  wire run = ~hven;                                      // column 18 inverter 14479-14526: latch 121 -> V 4554, five NAND3 inputs
  assign ck[0] = ~&{src[0], run, hold0_n};               // column 18 13617-13732
  assign ck[1] = ~&{src[1], run, hold_n};                // column 18 12628-12741
  assign ck[2] = ~&{src[2], run, hold_n};                // column 19 13182-13302
  assign ck[3] = ~&{src[3], run, hold_n};                // column 19 13022-13138
  assign ck[4] = ~&{src[4], run, hold_n};                // column 19 9773-9913
  assign ck[5] = ~&{carry5, ~row_pulse};                 // column 18 NAND2 11661-11743; row_pulse = V 6463
endmodule
