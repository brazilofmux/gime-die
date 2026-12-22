// 1986 GIME (TCC1014 / VC2645QC): how the chip picks its dot rate, transcribed from the die photos. See NOTES.md.
// Positions are metal-photo column and row. HRES and CRES are FF99's documented fields. HRES2's wire runs to latch 49, which
// was labelled FF99 D4 for other reasons; the other four names come from the one assignment that fits the documented modes.

// FF99 -> one of four dot rates. All three outputs low means the slowest rate.
module gime_dotrate (
    input  wire [2:1] hres,     // [2] V 24602, inverse V 24232; [1] V 24488, inverse V 24427. HRES0 is not used here.
    input  wire [1:0] cres,     // [0] V 24455, inverse V 24571; [1] V 23370, inverse V 24665
    input  wire       gfx,      // V 24391. High in CoCo 3 graphics, by its use; its source is not traced
    input  wire       txt,      // V 23623 / V 24638. High in text, by its use; its source is not traced
    output wire       sel14,    // column 0 NAND3, output 18886: 512 and 640 pixels, 80-column text
    output wire       sel7,     // column 0 NAND4, output 19412: 256 and 320 pixels, 40-column text
    output wire       sel3      // column 1 NAND3, output 20389: 128 and 160 pixels
);
    wire a1 = ~(gfx &  hres[2] &  hres[1] & ~cres[1] &  cres[0]);   // column 0 NAND5, output 18713
    wire a2 = ~(gfx &  hres[2] & ~hres[1] & ~cres[1] & ~cres[0]);   // column 0 NAND5, output 19935
    wire a3 = ~(txt &  hres[2]);                                    // column 0 NAND2, output 18957
    assign sel14 = ~(a1 & a2 & a3);

    wire b1 = ~(gfx & ~hres[2] &  hres[1] & ~cres[1] & ~cres[0]);   // column 0 NAND5, output 19238
    wire b2 = ~(gfx &  hres[2] & ~hres[1] & ~cres[1] &  cres[0]);   // column 0 NAND5, output 20147
    wire b3 = ~(gfx &  hres[2] &  hres[1] &  cres[1]);              // column 2 NAND4, output 20278
    wire b4 = ~(txt & ~hres[2]);                                    // column 1 NAND2, output 19869
    assign sel7 = ~(b1 & b2 & b3 & b4);

    wire c1 = ~(gfx & ~hres[2] &  hres[1] & ~cres[1] &  cres[0]);   // column 0 NAND5, output 19866
    wire c2 = ~(gfx & ~hres[2] & ~hres[1] & ~cres[1] & ~cres[0]);   // column 0 NAND5, output 19656
    wire c3 = ~(gfx &  hres[2] & ~hres[1] &  cres[1]);              // column 1 NAND4, output 20354
    assign sel3 = ~(c1 & c2 & c3);
endmodule

// The clock divider's outputs and the selected rate -> the dot clock.
module gime_dotclock (
    input  wire f2,             // crystal / 2, 14.3 MHz: toggle flip-flop, column 1 13122-13620
    input  wire f1,             // crystal / 4: toggles when f2 = 1; column 1 12222-12779
    input  wire t,              // crystal / 8: toggles when f2 = f1 = 1; column 0 13584-14141
    input  wire n1,             // crystal / 16: toggles when f2 = f1 = t = 1; column 0 14495-15057
    input  wire sel14, sel7, sel3,
    output wire dot             // column 6, inverter output 14131
);
    wire none = ~(sel14 | sel7 | sel3);                             // column 1 NOR3, output 19936
    wire g14 = ~sel14;                                              // column 1 inverter, output 19760
    wire g7  = ~(sel7 & f1);                                        // column 1 NAND2, output 19583
    wire g3  = ~(sel3 & f1 & t);                                    // column 1 NAND3, output 19408
    wire g1  = ~(none & f1 & t & ~n1);                              // column 1 NAND4, output 19233
    wire gate = ~(g14 & g7 & g3 & g1);                              // column 2 NAND4, output 19061
    assign dot = f2 & gate;                                         // column 6 NAND2 (14689) and the inverter after it
endmodule
