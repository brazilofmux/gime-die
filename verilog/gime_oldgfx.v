// 1986 GIME (TCC1014 / VC2645QC): colours of the CoCo 1/2 graphics modes, from the die photos. See NOTES.md.
// Bit 0 is not here: it is gfx0_n of gime_gfxcolor, shared with the CoCo 3 modes (that gate has no CoCo 3 input).
module gime_oldgfx (
    input  wire coco3, graphics,           // from gime_mode
    input  wire gm0,                       // latch 103, FF22 bit 4: 1 = two colours, 0 = four. Until 24 December 2026 this was taken
                                           // for gime_mode's attr_en: V 13180 is two wires end to end (rows 10905 and 10940)
    input  wire css,                       // latch 98, FF22 bit 3
    input  wire q1,                        // pixel register bit 1 (column 11 row 9788), arriving on V 18324
    output wire [3:1] gfx                  // 1 = this term turns the colour bit on
);
    wire old = ~coco3;
    wire four = ~gm0;                                    // latch 103's inverse output -> V 13180 (lower) -> V 14988 -> V 18568
    wire two = ~four;                                    // column 6 inverter 21627 -> 21592, V 19366
    wire p1  = ~(four & graphics & old & q1);         // column 6 NAND4, output 20512
    wire s1  = ~(css & two & graphics & old);            // column 6 NAND4, output 20685
    assign gfx[1] = ~(p1 & s1);                          // column 7 NAND8, output 20751
    wire s2  = ~(four & css & graphics & old);        // column 9 NAND4, output 18623
    assign gfx[2] = ~s2;                                 // column 9 NAND8, output 19250
    wire b3  = ~(two & old & graphics);                  // column 8 NAND3, output 20820
    assign gfx[3] = ~b3;                                 // column 9 NAND5, output 18761
endmodule
