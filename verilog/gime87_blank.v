// Blanking on the 1987 GIME. NOTES.md: "THE THIRD WIRE IS BLANKING". Two latches and one OR, gate for gate.
// h = line position (gime87 counter, 0-113), line = line of the frame, sb_n = the per-count strobe (V 15712, low = act),
// g = the once-per-line strobe (V 7790 = V 6105), fifty = the 50 Hz mode bit (row 16570).
// Row 16570 = the 50 Hz bit and V 5853 = line[8]: inferred at first, READ since (NOTES "THE 1987 END OF FRAME"). INFERRED:
// and the inputs of the 50 Hz gate, of which four are followed. BY USE: what the six border cells do with blank.
module gime87_hblank (input [6:0] h, input sb_n, reset_n, on_in, off_in, output on, off);
    wire open_n  = ~&{~h[6], ~h[5], h[4]};                // NAND3 column 8 6510, out 6528 = V 15389: counts 16-31
    wire close_n = ~&{h[6], h[5], h[3], h[2], h[0]};      // NAND5 column 9 5334, out 5516 = V 16543: count 109 (and 111)
    assign on  = ~((open_n | sb_n) & off_in);             // OAI21 column 7 5674, out 5762, also the data of E's flip-flop
    assign off = ~((close_n | sb_n) & reset_n & on_in);   // OAI211 column 8 6648, out 6737 = V 15279 = V 16602: 1 = blanked
endmodule
module gime87_vblank (input [8:0] line, input fifty, g, rst, q_in, vb_in, output q, vb);
    wire s60_n = ~&{line[8], line[2], ~fifty};            // NAND3 column 17 16746 (16815, 16850, 16885), out 16920: from line 260
    wire s50_n = ~&{line[8], line[5], line[4], line[2], line[1], line[0], fifty};  // column 19 15742, out 15767: from line 311
    wire start = ~&{s60_n, s50_n};                        // NAND2 column 18 16720, out 16779
    wire stop  = ~|{line[8], ~line[0], ~line[2]};         // NOR3 column 21 16582 (16673, 16638, 16708), out 16603: line 5
    assign q  = ~(rst | vb_in | (g & start));             // AOI211 column 21 17002, out 17057
    assign vb = ~(q_in | (g & stop));                     // AOI21 column 21 16720, out 16743 = V 8155 = V 14831
endmodule
module gime87_blank (input hblank, vblank, output blank); // OR2 column 7 10420, out 10543 = V 14861 = V 13447
    assign blank = hblank | vblank;
endmodule
