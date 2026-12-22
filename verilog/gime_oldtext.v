// 1986 GIME (TCC1014 / VC2645QC): the CoCo 1/2 colours of ordinary letters, from the die photos. See NOTES.md.
// These are only the letter terms of the four `old` gates of gime_textcolor. The semigraphics terms are in gime_oldsemi.v.
// The old graphics terms are in gime_oldgfx.v.
// Every bit comes from a pair of gates, one with "bit 7 is 0" and one with "not old text mode". Together a pair says
// NOT (bit 7 AND old text mode) = "not a semigraphics block".
module gime_oldtext (
    input  wire coco3,      // from gime_mode
    input  wire text,       // from gime_mode
    input  wire attr_en,    // from gime_mode
    input  wire ag,         // latch 99, FF22 bit 7
    input  wire css,        // latch 98, FF22 bit 3
    input  wire r7,         // latch 43: bit 7 of the screen byte (1 = semigraphics)
    input  wire pix,        // foreground pixel, column 7 rows 15873 and 16397, column 6 row 16120
    output wire [3:0] letter   // 1 = this term turns the colour bit on
);
    wire old    = ~coco3;                                // V 18235 and V 15872
    wire oldtxt = ~ag;                                   // latch 99's inverse output, V 9765 ... V 17057 ("P" in the notes)
    wire n_oldtxt = ~oldtxt;                             // column 7 inverter, output 19950
    wire not7   = ~r7;                                   // column 6 inverter, output 21521 ("U" in the notes)
    wire attr_n = ~attr_en;                              // column 6 inverter, output 15908

    // bit 0: the pixel
    wire a0 = ~(attr_n & text & not7     & pix);         // column 7 NAND4, output 16256
    wire a1 = ~(attr_n & text & n_oldtxt & pix);         // column 6 NAND4, output 15980
    assign letter[0] = ~(a0 & a1);                       // column 7 NAND6, output 16188 (four more inputs)

    // bit 1: the colour set
    wire b0 = ~(not7     & css & text & old);            // column 7 NAND4, output 20160
    wire b1 = ~(n_oldtxt & css & text & old);            // column 7 NAND4, output 20404
    assign letter[1] = ~(b0 & b1);                       // column 7 NAND8, output 20751 (six more inputs)

    // bit 2
    wire c0 = ~(not7     & text & old);                  // column 11 NAND3, output 12333
    wire c1 = ~(n_oldtxt & text & old);                  // column 9 NAND3, output 19601
    assign letter[2] = ~(c0 & c1);                       // column 9 NAND8, output 19250 (six more inputs)

    // bit 3
    wire d0 = ~(not7     & text & old);                  // column 11 NAND3, output 12088
    wire d1 = ~(n_oldtxt & text & old);                  // column 8 NAND3, output 16218 (joins at column 8 row 16150)
    assign letter[3] = ~(d0 & d1);                       // column 9 NAND5, output 18761 (four more inputs)
endmodule
