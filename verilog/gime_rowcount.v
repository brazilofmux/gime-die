// How the row counter restarts, 1986 GIME (columns 15-19, y 8000-10160). NOTES: "HOW A ROW STARTS IS READ".
// row_end (gime_rowdecode) is taken over by the flip-flop column 16 9515-9920; its output is `step` (V 6463), which also
// moves the screen address on by one row. Then:
//   CoCo 3 mode:   the counter is cleared, so the next row starts at 0. FF9C only sets the first row.
//   CoCo 1/2 mode: the counter is loaded from FF9C, so EVERY row starts there. BASIC writes 15.
// vborder = above or below the picture (V 4618, the wire that also loads the screen start address): loads from FF9C.
module gime_rowload (input coco, step, vborder, reset_n, output load, clear);
    wire a = ~(coco & step);              // column 16 NAND2, output 9250 -> V 6811 -> 9740 over column 17 -> column 18 9737
    wire b = ~vborder;                    // column 18 inverter, 9595 -> 9633, V 4763
    assign load = ~(a & b);               // column 18 NAND2, output 9702 -> V 4664
    wire coco3 = ~coco;                   // V 6723
    wire c = ~(coco3 & step);             // column 16 NAND2, output 9355 -> V 7248 -> 10021 over column 16
    assign clear = ~(c & reset_n);        // column 15 NAND2, output 10057 -> V 7886 -> 10160 -> V 6776 -> 9985 -> V 5232 -> 9877 -> V 4796
endmodule
// One line forward. INFERRED from the measured heights and Luc Dion's photos: the counter steps first, then the flip-flop takes
// row_end, and the load or clear acts before the new line shows. So the end count itself never shows. READ since (2026-12-24): bit 0 counts when
// horizontal sync ENDS (clock 10086 = V 5345 = inverter column 18 11050 on V 5497), the flip-flop takes row_end at the picture start, sync clears it.
module gime_rowstep (input coco, vborder, input [2:0] code, input [3:0] ff9c, row, output [3:0] row_next, output step);
    wire [3:0] up = row + 4'd1;
    gime_rowdecode d (.lpr(code), .row(up), .row_end(step), .count11_n(), .underline());
    wire load, clear;
    gime_rowload r (.coco(coco), .step(step), .vborder(vborder), .reset_n(1'b1), .load(load), .clear(clear));
    wire [3:0] set_n = ~({4{load}} & ff9c);                          // NAND2 per bit, bit 0: column 18 output 8655
    wire [3:0] clr_n = ~(({4{load}} & ~ff9c) | {4{clear}});          // AND-OR-invert per bit, bit 0: column 18 output 9911
    assign row_next = (up | ~set_n) & clr_n;
endmodule
