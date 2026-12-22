// Part of the screen memory address counter (1986 GIME), columns 17-19: seven of its loadable ripple stages and their load gates.
// d = data bits 0-6 of an 8-bit CPU register, latches 125 126 124 114 117 118 115. Very probably FF9D or FF9E (screen start address);
// which of the two is not settled. Bit 7's stage is not found, so it is left out. NOTES.md has the coordinates.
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
