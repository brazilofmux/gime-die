// 1986 GIME (TCC1014 / VC2645QC): bit 0 of the text colour, up to the 4-bit output register. From the die photos, see NOTES.md.
// Bits 1-3 are not read yet. One gate of bit 2 is: column 3 NAND5, output 20101 = NAND(attr_en, text, coco3, pix, attr5).
module gime_textcolor0 (
    input  wire fg,          // from gime_textpixel
    input  wire invert,      // column 5 row 21392 side of the XOR; its source is not traced (screen invert is a guess)
    input  wire coco3,
    input  wire text,
    input  wire attr_en,
    input  wire attr0,       // latch 9: attribute bit 0, background
    input  wire attr3,       // latch 8: attribute bit 3, foreground
    input  wire other_n,     // column 4 row 17830: fourth input of the last gate, from logic not read (graphics?)
    input  wire kill,        // column 5 row 17654: not read; forces the register input to 0 (blanking?)
    output wire color0,      // column 4 NAND4, output 17690
    output wire color0_d     // column 5 NOR2, output 17619: D of the output register (column 6), inverted colour
);
    // column 4, output 20835. The cell is an exclusive-OR by its gate counts; XOR or XNOR is NOT settled, so the
    // sense of `invert` is a guess.
    wire pix = fg ^ invert;

    wire bg_n    = ~(attr_en & text & ~pix & attr0);        // column 4 NAND4, output 18250
    wire fg_n    = ~(attr_en & text &  pix & attr3);        // column 3 NAND4, output 19752
    wire plain_n = ~(pix & coco3 & text & ~attr_en);        // column 4 NAND4, output 17657: palette 1 on palette 0
    assign color0   = ~(bg_n & fg_n & plain_n & other_n);
    assign color0_d = ~(kill | color0);
endmodule
