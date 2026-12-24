// 1986 GIME (TCC1014 / VC2645QC): which 16-clock slots fetch a new word of screen memory, transcribed from the die photos. See NOTES.md.
// A strobe comes once per 16 crystal clocks (column 1 NAND5, output 15578: N1 and four taps of the start-up ring).
// These gates pick the slots. Each slot brings two bytes: gime_fetch takes the first at the strobe, gime_fetch2 (below) the second
// at pulse p, 4 crystal clocks later. check_fetch87.py proves both sets equal to the 1987's.
module gime_fetch (
    input  wire c32, c64, c128, // crystal / 32, / 64, / 128. c64 is the INVERSE output (V 23258 from 16261), c128 the true one (15499)
    input  wire [2:1] hres,
    input  wire       attr,     // CRES0 = V 24455, inverse V 24571 and V 23740
    input  wire       gfx, txt,
    output wire       slot1,    // to the first RAM-data register (latches 3 20 19 2 4 12 11 10), clock line V 23321
    output wire       slot3     // to the third one, the screen byte (30 33 29 26 28 34 21 25), clock line V 23293
);
    wire g16  = ~(gfx & ~hres[2] & ~hres[1] & ~c32 & c64 & c128);   // column 0 NAND6, output 16580
    wire g32  = ~(gfx & ~hres[2] &  hres[1] & ~c32 & c64);          // column 0 NAND5, output 16824
    wire g64  = ~(gfx &  hres[2] & ~hres[1] & ~c32);                // column 0 NAND4, output 17069
    assign slot1 = ~(g16 & g32 & g64);                              // column 0 NAND3, output 16405

    wire g128 = ~(gfx &  hres[2] &  hres[1]);                       // column 0 NAND3, output 18117: every slot
    wire t32  = ~(txt & ~hres[2] & ~attr & ~c32 & c64);             // column 1 NAND5, output 18469
    wire t32a = ~(txt & ~hres[2] &  attr & ~c32);                   // column 0 NAND4, output 17664
    wire t64  = ~(txt &  hres[2] & ~attr & ~c32);                   // column 0 NAND4, output 17388
    wire t64a = ~(txt &  hres[2] &  attr);                          // column 3 NAND3, output 17032: every slot
    assign slot3 = ~(g128 & t32 & t32a & t64 & t64a);               // column 0 NAND5, output 17453
endmodule

// The second byte of each slot. Clock gates: column 0 AND-OR-INVERT 16231-16372 (p 16231, this 16265, strobe 16300, first 16370) and
// 15755-15895 (p 15755, this 15790, strobe 15825, first 15895).
// p = NOT N1 AND first ring tap (V 23204) AND NOT that tap after the two latches (13442) = column 2 NAND3 13195-13305, inverted at column 0.
module gime_fetch2 (
    input  wire c32, c64, c128, // same wires and senses as above
    input  wire [2:1] hres,
    input  wire       attr, gfx, txt,
    output wire       slot1b,   // to the first RAM-data register
    output wire       slot3b    // to the third one
);
    wire g16b  = ~(gfx & ~hres[2] & ~hres[1] & c32 & c64 & ~c128);  // column 2 NAND6, output 17240 -> bend x 23712 -> 17172
    wire g32b  = ~(gfx & ~hres[2] &  hres[1] & c32 & ~c64);         // column 1 NAND5, output 17417 -> V 24151 -> 17348
    wire g64   = ~(gfx &  hres[2] & ~hres[1] & ~c32);               // column 0 NAND4 17069 again -> V 24306 -> 17279
    wire g128b = ~(gfx &  hres[2] &  hres[1]);                      // column 1 NAND3, output 19095 -> V 24111 -> 17313
    wire t32c  = ~(txt & ~hres[2] &  attr & c32);                   // column 1 NAND4, output 17071 -> V 24120 -> 17208
    wire t64c  = ~(txt &  hres[2] &  attr);                         // column 0 NAND3, output 15613 -> V 24282 -> 17243
    assign slot1b = ~(g16b & g32b & g64 & g128b & t32c & t64c);     // column 1 NAND6, output 17137 -> V 24208 -> 16265

    wire t32b  = ~(txt & ~hres[2] & ~attr & c32 & ~c64);            // column 1 NAND5, output 16335 -> V 24121 -> 16267
    wire t64b  = ~(txt &  hres[2] & ~attr & ~c32);                  // column 2 NAND4, output 16090 -> V 23264 -> 16195
    assign slot3b = ~(t32b & t64b);                                 // column 1 NAND2, output 16230 -> V 24405 -> 15790
endmodule

// Which register feeds the graphics pixel register: eight buffered two-way switches with one shared select.
module gime_bytesel (
    input  wire       n1,       // crystal / 16; the gate sees it inverted (V 23560)
    input  wire [2:1] hres,
    input  wire       gfx,
    input  wire [7:0] first,    // latches 10 11 12 4 2 19 20 3 (bit 7 .. bit 0)
    input  wire [7:0] third,    // latches 25 21 34 28 26 29 33 30
    output wire       sel,      // 1 = first register, 0 = third
    output wire [7:0] d         // to gime_gfxnext
);
    assign sel = ~(gfx & hres[2] & hres[1] & ~n1);  // column 3 NAND4, output 17203 -> V 21873 -> 18216 -> V 20481 -> 17550 -> V 19524 -> V 18577
    // outputs, bit 0 .. bit 7: column 5 17375, 4 18040, 7 17825, 6 16188, 7 17093, 7 18033, 6 16676, 6 16431
    assign d = sel ? first : third;
endmodule
