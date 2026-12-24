// 1987 GIME: which slots open the two groups of RAM-data latches, when, and which group feeds the pixel register, transcribed from the die photos.
// Names are 1987 metal-photo column and row. See NOTES.md, "1987 FETCH SLOTS". Every slot brings two bytes: the first at the strobe, the second
// at pulse p, 5 crystal clocks later. The first set of terms equals the 1986's (gime_fetch.v), proved by check_fetch87.py. check_fetchseq87.py runs
// the graphics modes clock by clock.
module gime87_fetch (
    input  wire n1,             // crystal / 16; the select sees it inverted (row 8203 -> V 17246 -> 7470)
    input  wire h0, h1, h2,     // crystal / 32, / 64, / 128. h0 V 19213, inverse V 18194; h1 V 20594, inverse V 18945; h2 V 17506, inverse V 18249
    input  wire [2:1] hres,
    input  wire       attr,     // CRES0
    input  wire       gfx, txt,
    input  wire       strobe,   // NAND5 12 9942 and inverters 13 9268, 12 10142
    input  wire       p,        // NAND3 13 9130 and inverters 13 9058, 13 8990
    output wire       x_n,      // clock wire V 12960 of latch group X. LOW = open
    output wire       w_n,      // clock wire V 12187 of latch group W. LOW = open
    output wire       sel       // the eight two-way switches: 1 = group X, 0 = group W
);
    // Group X, first byte
    wire g16  = ~(gfx & ~hres[2] & ~hres[1] & ~h0 & ~h1 & h2);      // NAND6 11 8770 -> 9322
    wire g32  = ~(gfx & ~hres[2] &  hres[1] & ~h0 & ~h1);           // NAND5 11 8570 -> 9252
    wire g64  = ~(gfx &  hres[2] & ~hres[1] & ~h0);                 // NAND4 12 9756, output 9774 -> V 19601 -> 9284 and 9495
    wire x1   = ~(g16 & g32 & g64);                                 // NAND3 12 9198, output 9216 -> 9180
    // Group X, second byte. In coloured text this is the attribute (by its terms)
    wire g16b = ~(gfx & ~hres[2] & ~hres[1] & h0 & ~h1 & ~h2);      // NAND6 11 9014, output 9250 -> V 18992 -> 9390
    wire g32b = ~(gfx & ~hres[2] &  hres[1] & h0 &  h1);            // NAND5 13 8048, output 8238 -> V 20401 -> 9565
    wire g128b = ~(gfx & hres[2] &  hres[1]);                       // NAND3 13 8258, output 8377 -> V 20427 -> 9530
    wire t32c = ~(txt & ~hres[2] & attr & h0);                      // NAND4 12 8848, output 9005 -> V 19518 -> 9425
    wire t64c = ~(txt &  hres[2] & attr);                           // NAND3 12 8664, output 8831 -> V 19572 -> 9460
    wire x2   = ~(g16b & g32b & g64 & g128b & t32c & t64c);         // NAND6 12 9338, output 9355 -> V 19492 -> 9075
    assign x_n = ~((p & x2) | (strobe & x1));                       // AOI22 12 9012-9194: 9040, 9075, 9110, 9180; output 9145; then a two-inverter driver 5 6934

    // Group W, first byte
    wire g128 = ~(gfx &  hres[2] &  hres[1]);                       // NAND3 6 10458 -> 10160
    wire t32  = ~(txt & ~hres[2] & ~attr & ~h0 & ~h1);              // NAND5 10 9234, output 9425 -> V 17118 -> 9984 -> V 16601 -> 9635 -> V 15373 -> 10057
    wire t32a = ~(txt & ~hres[2] &  attr & ~h0);                    // NAND4 6 9966 -> 10090
    wire t64  = ~(txt &  hres[2] & ~attr & ~h0);                    // NAND4 6 10142 -> 10125
    wire t64a = ~(txt &  hres[2] &  attr);                          // NAND3 6 10318 -> 10195
    wire w1   = ~(g128 & t32 & t32a & t64 & t64a);                  // NAND5 7 10048, output 10230 -> 10018
    // Group W, second byte: the second character of plain text
    wire t32b = ~(txt & ~hres[2] & ~attr & h0 & h1);                // NAND5 13 8686, output 8866 -> 8901
    wire t64b = ~(txt &  hres[2] & ~attr & ~h0);                    // NAND4 11 9548, output 9704 -> V 19021 -> 10542 -> V 20332 -> 8971
    wire w2   = ~(t32b & t64b);                                     // NAND2 13 8896, output 8936 -> V 20250 -> 10507 -> V 19368 -> 9913
    assign w_n = ~((p & w2) | (strobe & w1));                       // AOI22 11 9850-10050: 9878, 9913, 9948, 10018; output 9983; then a two-inverter driver 5 7780

    assign sel = ~(gfx & hres[2] & hres[1] & ~n1);                  // NAND4 9 7454, output 7610 -> 7646 -> V 15649 -> 7507 -> ... -> 7612
endmodule
