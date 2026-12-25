// The top ten stages of the screen address counter, A9-A18 (1986 GIME), columns 10-14, and what they load. NOTES.md has the coordinates.
// Stages A3-A8 are in gime_vaddr.v (gime_hven_clocks); the stages use the same flip-flop cell and the same load gates as gime_vaddr.
// ff9d, ff9e = the register latches. sam_f = the SAM's display offset F0-F6, seven cross-coupled gate pairs. coco3 = 1 in CoCo 3 mode.
// The select is NOT COCO on the pin beside the register latch, and that pin passes at select 1: tools/muxsim86.py.
// INFERRED: the names F0-F6 (from the bit each one replaces; their addresses agree),
//           and the flip-flop's own behaviour (from the row counter, which uses the same cell).

// What each stage loads. Seven two-way switches on A9-A15; A16-A18 come straight from FF9D bits 5-7 in every mode.
module gime_vstart_src(input coco3, input [7:0] ff9d, ff9e, input [6:0] sam_f, output [18:3] start);
  assign start[8:3]   = ff9e[5:0];                       // no switch
  assign start[15:9]  = coco3 ? {ff9d[4:0], ff9e[7:6]} : sam_f;
  assign start[18:16] = ff9d[7:5];                       // no switch
endmodule

// One step of stages A9-A18. tick = stage A8 goes from 1 to 0.
module gime_vstart_hi(input [18:9] q, input tick, reset, load, input [18:9] start, output [18:9] q_next);
  wire [18:9] clr_n = ~({10{reset}} | ({10{load}} & ~start));
  wire [18:9] set_n = ~({10{load}} & start);
  wire [19:9] t; assign t[9] = tick;
  genvar i;
  generate for (i = 9; i < 19; i = i + 1) begin : s
    assign t[i+1] = t[i] & q[i];                         // clocked by the inverse output of the stage before
    assign q_next[i] = ~clr_n[i] ? 1'b0 : ~set_n[i] ? 1'b1 : q[i] ^ t[i];
  end endgenerate
endmodule
