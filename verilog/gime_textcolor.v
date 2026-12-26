// 1986 GIME (TCC1014 / VC2645QC): the 4-bit text colour, up to the output register. From the die photos, see NOTES.md.
// Read for text. Other terms share the last gate of each bit and come in as other*_n (1 = inactive): the CoCo 3 graphics terms are
// in gime_gfx.v, the CoCo 1/2 terms in gime_oldtext.v, gime_oldsemi.v and gime_oldgfx.v.
module gime_textcolor (
    input  wire fg,          // from gime_textpixel
    input  wire invert,      // column 5 row 21392, from gime_oldfont: inverse letters in CoCo 1/2 text, 0 in CoCo 3 mode
    input  wire coco3,
    input  wire text,
    input  wire attr_en,
    input  wire [5:0] attr,  // attribute byte: 2-0 background (latches 5, 14, 9), 5-3 foreground (latches 13, 6, 8)
    input  wire k, m, n,     // enables of a second, identical set of terms on bits 1, 2 and 3: k = screen byte bit 7 (V 19830, column 6 row 21558),
                             // m = NOT A/G (V 17057 -> column 7 row 21380 -> V 19701), n = NOT coco3 (V 18235). They also need attr_en, which
                             // in CoCo 1/2 mode needs A/G on, so the pair can never act (proved in check_oldgfx.v)
    input  wire       other0_n, // column 4 row 17830: gfx0_n
    input  wire [1:0] other1_n, // column 2 rows 20070, 20104: gfx1_n
    input  wire       other2_n, // column 4 row 20137: gfx2_n
    input  wire [3:0] other3_n, // column 8 rows 16010 ([0]: gfx3_n), 16115, 16150; the others are spare here
    input  wire [3:0] old,   // 1 = turn this colour bit on, whatever the other terms say. From four wide gates that make the
                             // CoCo 1/2 colours. Column 5 rows 17654, 20764, 18597; column 8 row 17752
    output wire [3:0] color, // palette number: 0-7 background, 8-15 foreground with attributes; 1 on 0 without
    output wire [3:0] color_d // D of the output register (column 6), inverted colour
);
    // column 4, output 20835. The cell is an exclusive-OR by its gate counts. XOR, not XNOR, by use: with the other one CoCo 3
    // text would have its attribute colours swapped, and BASIC's 32-column text would be green on black.
    wire pix   = fg ^ invert;
    wire pix_n = ~pix;                                           // column 4 inverter, output 20066

    // bit 0
    wire b0 = ~(attr_en & text & pix_n & attr[0]);               // column 4 NAND4, output 18250
    wire f0 = ~(attr_en & text & pix   & attr[3]);               // column 3 NAND4, output 19752
    wire plain = ~(pix & coco3 & text & ~attr_en);               // column 4 NAND4, output 17657: palette 1 on palette 0
    assign color[0] = ~(b0 & f0 & plain & other0_n);             // column 4 NAND4, output 17690

    // unused_*: read from the die, but no register setting can switch them on. Best guess: attribute colours for semigraphics.

    // bit 1
    wire b1 = ~(coco3 & text & attr_en & pix_n & attr[1]);       // column 2 NAND5, output 21079
    wire f1 = ~(coco3 & text & attr_en & pix   & attr[4]);       // column 2 NAND5, output 21289
    wire unused_b1x = ~(k & m & n & attr_en & pix_n & attr[1]);         // column 2 NAND6, output 20802
    wire unused_f1x = ~(k & m & n & attr_en & pix   & attr[4]);         // column 2 NAND6, output 20835
    assign color[1] = ~(b1 & f1 & unused_b1x & unused_f1x & other1_n[0] & other1_n[1]); // column 2 NAND6, output 20033

    // bit 2
    wire b2 = ~(coco3 & text & attr_en & pix_n & attr[2]);       // column 3 NAND5, output 19683
    wire f2 = ~(coco3 & text & attr_en & pix   & attr[5]);       // column 3 NAND5, output 20101
    wire unused_b2x = ~(k & m & n & attr_en & pix_n & attr[2]);         // column 4 NAND6, output 20870
    wire unused_f2x = ~(k & m & n & attr_en & pix   & attr[5]);         // column 3 NAND6, output 20660
    assign color[2] = ~(b2 & f2 & unused_b2x & unused_f2x & other2_n);         // column 4 NAND5, output 20311

    // bit 3 has no attribute latch: any foreground pixel sets it, which is why attribute foregrounds use palettes 8-15
    wire f3 = ~(coco3 & text & attr_en & pix);                   // column 8 NAND4, output 15940
    wire unused_f3x = ~(k & m & n & attr_en & pix);              // column 7 NAND5, output 15943 (15769, 15804, 15838, 15872, 15908) -> column 8 row 16080
    assign color[3] = ~(f3 & unused_f3x & (&other3_n));          // column 8 NAND5, output 16183

    // NOR2s: column 5 outputs 17619 (bit 0), 20792 (bit 1), 18560 (bit 2); column 8 output 17789 (bit 3)
    // register D rows, column 6: bit 0 from H 15736, bit 1 20337, bit 2 18490, bit 3 19326
    assign color_d = ~(old | color);
endmodule
