// 1986 GIME (TCC1014 / VC2645QC): which 16-clock slots fetch a new word of screen memory, transcribed from the die photos. See NOTES.md.
// PARTLY READ. A strobe comes once per 16 crystal clocks (column 1 NAND5, output 15578: N1 and four taps of the start-up ring).
// These gates pick the slots. Two bytes per slot is inferred from the rates. A second set of terms (column 1 NAND6 17137 and NAND2
// 16230), taken at another ring phase, clocks the same two registers again; it is not modelled here.
module gime_fetch (
    input  wire c32, c64, c128, // crystal / 32, / 64, / 128. True or inverse sense of c64 and c128 not checked: it moves the slot only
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
