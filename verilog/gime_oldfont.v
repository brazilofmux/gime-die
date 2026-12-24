// 1986 GIME (TCC1014 / VC2645QC): screen byte to font character, and inverse letters, in the CoCo 1/2 text mode. From the die photos.
// Positions are metal-photo column and row. See NOTES.md.
// The font is laid out like ASCII and the old screen codes are not, so bits 6 and 5 go through these gates on their way to the font ROM.
// Bits 4 to 1 and bit 0 go straight from the third RAM-data register to the ROM.
module gime_oldfont (
    input  wire       coco3,   // its inverse is V 18235
    input  wire       ag,      // FF22 bit 7. Its inverse is V 17057 / V 19701
    input  wire [1:0] gm,      // FF22 bits 5 and 4. Inverses: GM1 V 18285 / V 15958, GM0 V 14988 / V 18568
    input  wire [6:5] s,       // screen byte, third RAM-data register: latches 21 and 34
    input  wire [6:5] r,       // the same byte one stage later: latches 45 and 41
    output wire       font6,   // V 22375, "yellow"
    output wire       font5,   // V 22237, "blue"
    output wire       invert   // to the XOR in gime_textcolor
);
    wire old = ~coco3, txt = ~ag;

    wire a = ~(coco3 & s[6]);                                     // column 7 NAND2, output 15419
    wire b = ~(old & ~txt & s[6]);                                // column 7 NAND3, output 15594
    wire c = ~(old & txt & ~s[5]);                                // column 8 NAND3, output 17927
    assign font6 = ~(a & b & c);                                  // column 6 NAND3, output 14793

    wire lower = ~(old & txt & gm[0] & ~s[6] & ~s[5]);            // column 6 NAND5, output 20893
    assign font5 = ~(lower & ~s[5]);                              // column 7 NAND2, output 17686

    wire i0 = ~(old & txt & gm[1] & ~gm[0] & ~r[6]);              // column 6 NAND5, output 20928
    wire i1 = ~(old & txt & gm[1] &  gm[0] & ~r[6] &  r[5]);      // column 5 NAND6, output 21356
    wire i2 = ~(old & txt & ~gm[1] & gm[0] & ~r[6] & ~r[5]);      // column 6 NAND6, output 21208
    wire i3 = ~(old & txt & ~gm[1] & r[6]);                       // column 5 NAND4, output 21568
    assign invert = ~(i0 & i1 & i2 & i3);                         // column 5 NAND4, output 21392 -> V 20264 -> column 4 row 20765
endmodule
