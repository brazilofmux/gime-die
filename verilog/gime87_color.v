// 1987 GIME: from the letter dot, the attribute byte, the screen byte and the graphics terms to the four colour bits, in every mode.
// From the die photos, see NOTES.md, "THE 1987 COLOUR BITS". Positions are metal-photo column and row of the 1987 set.
// The 1986 does this in gime_textcolor.v, gime_oldtext.v, gime_oldsemi.v and gime_oldgfx.v; check_color87.py proves both the same.
// Built differently: one selector picks the lit quarter of a block (the 1986 has 16 wide gates), and the colour enable of the
// attributes already includes blocks (the 1986 has separate gates, which can never act there or here).
module gime87_color (
    input  wire pix,             // output of the XOR 3 6310: V 11525 -> V 10572 -> V 9914 -> V 9909. 1 = ink
    input  wire coco3, text, graphics,
    input  wire attr_en,         // V 10585 -> V 10488 -> V 10515 -> V 10482 -> 4750 -> V 9999
    input  wire ag, gm0, css,
    input  wire hres2, z,        // V 13987 = NOT HRES2; V 13903 = half-character clock (gime_semiside.v)
    input  wire lower,           // the latch 21 17350 / 21 17490 beside the row counter, 1 = lower half of a block
    input  wire [5:0] attr,      // attribute byte: 5-3 ink (latches 1 3194, 0 3228, 0 4066), 2-0 paper (V 10516, V 10821, latch 1 4346)
    input  wire [7:0] r,         // screen byte, second register
    input  wire q1,              // pixel register bit 1, V 10517 -> V 9694
    input  wire gfx0_n, gfx1_n, gfx2_n, gfx3_n,   // gime87_gfxcolor: V 10511, V 11469, V 11352 -> V 10729, 7194 -> V 9972
    output wire [3:0] color_d    // inverted colour bits, to the colour flip-flops: 4052, V 9212, V 9296, V 9768
);
    wire old = ~coco3, pix_n = ~pix;                              // 1 4870
    wire attr_n = ~attr_en;                                       // row 5099

    // semigraphics
    wire semi_n = ~(r[7] & old & ~ag);                            // 1 6022 NAND3: 6041, 6076, 6111 -> 6145
    wire semi   = ~semi_n;                                        // 1 4938: 5029 -> 4959
    wire left   = ~(text & ~hres2 & z);                           // 5 7104 NAND3: 7193, 7158, 7228 -> 7124
    // 1 8018, the cell of the border selectors: 8554, 8485, 8450, 8415 = r1, r0, r3, r2; selects 8589 and 8206; 8136 = A/G forces 0
    wire lit    = ~ag & (lower ? (left ? r[1] : r[0]) : (left ? r[3] : r[2]));
    wire s0_n = ~(lit & r[4] & semi & text);                      // 1 3718: 3738, 3772, 3808, 3843 -> 3878
    wire s1_n = ~(lit & r[5] & semi);                             // 0 6092: 6111, 6146, 6181 -> 6216
    wire s2_n = ~(lit & r[6] & semi);                             // 1 5638: 5657, 5692, 5727 -> 5762
    wire s3_n = ~(~lit & semi);                                   // 0 6824: 6845, 6914 -> 6880

    // letters of the CoCo 1/2 modes
    wire let_n = ~(text & old & semi_n);                          // 0 5952: 5971, 6006, 6041 -> 6076
    wire l1_n  = ~(css & ~let_n);                                 // 1 7348: 7369, 7438 (inverter 0 7592) -> 7404

    // graphics of the CoCo 1/2 modes
    wire four  = ~(~(old & graphics & ~gm0));                     // 0 6230-6405: 6250, 6286, 6320 -> 6390
    wire two   = ~(~(old & graphics & gm0));                      // 1 5395: 5413, 5448, 5483 -> 5518, inverter 1 5500 -> V 9830
    wire g1_n  = ~(four & q1);                                    // 0 6720: 6810, 6740 -> 6775
    wire g1c_n = ~(two & css);                                    // 0 7210: 7299, 7229 -> 7264
    wire g2_n  = ~(four & css);                                   // 1 7488: 7508, 7578 -> 7543
    wire g3_n  = ~two;                                            // 0 7312: 7334 -> 7369

    // attributes and plain letters
    wire en  = ~(~(attr_en & text & coco3) & ~(attr_en & semi));  // 0 4660, 0 4380, 0 4486 -> 4541 -> V 10052
    wire a0i_n = ~(attr[3] & pix   & text & attr_en);             // 0 5010: 5029, 5064, 5099, 5134 -> 5169
    wire a0p_n = ~(attr[0] & pix_n & text & attr_en);             // 1 4700: 4855, 4820, 4785, 4750 -> 4715
    wire p0_n  = ~(attr_n & text & semi_n & pix);                 // 1 5050: 5099, 5134, 5169, 5204 -> 5064
    wire a1i_n = ~(attr[4] & pix   & en);                         // 0 6510: 6530, 6565, 6600 -> 6635
    wire a1p_n = ~(attr[1] & pix_n & en);                         // 1 6162: 6181, 6216, 6250 -> 6285
    wire a2i_n = ~(attr[5] & pix   & en);                         // 1 3892: 3912, 3947, 3982 -> 4017
    wire a2p_n = ~(attr[2] & pix_n & en);                         // 1 6335: 6355, 6390, 6425 -> 6460
    wire a3_n  = ~(pix & en);                                     // 0 6410: 6425, 6495 -> 6460

    // one wide gate with an output inverter per bit
    assign color_d[0] = gfx0_n & a0p_n & a0i_n & s0_n & p0_n;                       // 1 4040: 4087, 4122, 4157, 4191, 4227 -> 4052
    assign color_d[1] = gfx1_n & a1p_n & a1i_n & s1_n & g1_n & g1c_n & l1_n;        // 0 6930: 6984, 7019, 7054, 7089, 7124, 7159, 7194 -> 6950
    assign color_d[2] = let_n & s2_n & g2_n & a2i_n & a2p_n & gfx2_n;               // 0 7660: 7683, 7717, 7752, 7787, 7822, 7857 -> 7927
    assign color_d[3] = gfx3_n & a3_n & s3_n & g3_n & let_n;                        // 0 7382: 7438, 7473, 7508, 7543, 7578 -> 7404
endmodule
