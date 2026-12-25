// When the 1987 GIME moves on by one row, and when it takes a new screen start address. Column 34 16078-16822 and the address
// flip-flops (795 px cell, 16 copies in columns 26-37). NOTES: "THE 1987 TAKES THE START ADDRESS DURING VERTICAL SYNC".
// border = the picture/border latch, taken over once per line by 36 15578. row_end = gime_rowdecode. All read, senses
// too (NOTES: "WHAT THE 1987's BORDER SELECT SWITCHES"): one clock edge per line, when signal E goes high at the start of the visible line
// (count 16), and HSYNC clears step again before the next line. The reset clears the address flip-flops; it is left out here.
module gime87_step (input border, vsync, row_end, output step);
    assign step = border ? vsync : row_end;                 // switch 34 16660, in front of the flip-flop 34 16078
endmodule
// The address flip-flop has a switch at its data input and is clocked by step. So a load needs a step, unlike the 1986,
// where the load acts by itself for as long as the border lasts (gime_vstart.v).
// Clock and select are followed to these two wires at all 16 stages.
module gime87_start (input border, step, input [18:3] start, moved, q, output [18:3] q_next);
    assign q_next = ~step ? q : border ? start : moved;     // select 18100 (A6), 16179 (A4), 17891 (A3), 18762 (A7), 17960 (A8)
endmodule
