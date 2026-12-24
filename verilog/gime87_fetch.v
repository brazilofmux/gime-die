// 1987 GIME: which slots open the two groups of RAM-data latches, and which group feeds the pixel register, transcribed from the die photos.
// Names are 1987 metal-photo column and row. See NOTES.md, "1987 FETCH SLOTS". The same eight terms as the 1986 (gime_fetch.v), proved by check_fetch87.py.
// NOT SETTLED: how the second byte of a slot reaches the pixel register in the mode with 160 bytes per line. sel points at group X there, and no gate read so far opens it.
module gime87_fetch (
    input  wire n1,             // crystal / 16; the gate sees it inverted (row 8203 -> V 17246 -> 7470)
    input  wire h0, h1, h2,     // crystal / 32, / 64, / 128. h0 and h1 are seen inverted (V 18194, V 18945), h2 true (V 17506)
    input  wire [2:1] hres,
    input  wire       attr,     // CRES0
    input  wire       gfx, txt,
    output wire       x_n,      // clock wire V 12960 of latch group X. LOW = open
    output wire       w_n,      // clock wire V 12187 of latch group W. LOW = open
    output wire       sel       // the eight two-way switches: 1 = group X, 0 = group W
);
    wire g16  = ~(gfx & ~hres[2] & ~hres[1] & ~h0 & ~h1 & h2);      // NAND6 11 8770 -> 9322
    wire g32  = ~(gfx & ~hres[2] &  hres[1] & ~h0 & ~h1);           // NAND5 11 8570 -> 9252
    wire g64  = ~(gfx &  hres[2] & ~hres[1] & ~h0);                 // NAND4 12 9756, output 9774 -> V 19601 -> 9284
    wire x    = ~(g16 & g32 & g64);                                 // NAND3 12 9198, output 9216
    assign x_n = ~x;                                                // inverter 12 9128, then a two-inverter driver 5 6934

    wire g128 = ~(gfx &  hres[2] &  hres[1]);                       // NAND3 6 10458 -> 10160
    wire t32  = ~(txt & ~hres[2] & ~attr & ~h0 & ~h1);              // NAND5 10 9234, output 9425 -> V 17118 -> 9984 -> V 16601 -> 9635 -> V 15373 -> 10057
    wire t32a = ~(txt & ~hres[2] &  attr & ~h0);                    // NAND4 6 9966 -> 10090
    wire t64  = ~(txt &  hres[2] & ~attr & ~h0);                    // NAND4 6 10142 -> 10125
    wire t64a = ~(txt &  hres[2] &  attr);                          // NAND3 6 10318 -> 10195
    wire w    = ~(g128 & t32 & t32a & t64 & t64a);                  // NAND5 7 10048, output 10230
    assign w_n = ~w;                                                // inverter 11 9976, then a two-inverter driver 5 7780

    assign sel = ~(gfx & hres[2] & hres[1] & ~n1);                  // NAND4 9 7454, output 7610 -> 7646 -> V 15649 -> 7507 -> ... -> 7612
endmodule
