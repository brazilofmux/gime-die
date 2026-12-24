// 1987 GIME: screen byte to font character, and inverse letters, in the CoCo 1/2 text mode. From the die photos.
// Positions are metal-photo column and row of the 1987 set. See NOTES.md. Same function as gime_oldfont.v (1986), proved in check_oldfont87.py.
module gime87_oldfont (
    input  wire       coco3,   // row 5413 = V 8914
    input  wire       ag,      // FF22 bit 7. Its inverse is V 11240 -> V 11217 -> V 9778
    input  wire [1:0] gm,      // FF22 bits 5 and 4. NOT GM0 = V 11057 -> V 9010 -> row 6704, NOT GM1 = V 12238 -> row 6599
    input  wire [6:5] s,       // screen byte, latches on clock W: 4 6940 and 3 3728
    input  wire [6:5] r,       // the same byte one stage later: latches 2 5918 and 2 5498
    output wire       font6,   // row 5310 into the font ROM
    output wire       font5,   // row 5903 into the font ROM
    output wire       invert   // row 6914 -> V 10462 -> V 11352 -> the XOR 3 6310
);
    wire txt = ~ag;
    wire old = ~coco3;                                            // inverter 0 4588 (4611 -> 4644); for the inverse gates 3 9164 -> V 11297

    wire a = ~(s[6] & coco3);                                     // 0 5326 NAND2: 5343, 5413 -> 5378
    wire b = ~(old & ~txt & s[6]);                                // 0 4800 NAND3: 4855, 4890 (inverter 0 4940), 4925 -> 4821
    wire c = ~(old & txt & ~s[5]);                                // 0 5428 NAND3: 5484, 5518, 5553 -> 5448
    assign font6 = ~(a & b & c);                                  // 0 5186 NAND3: 5204, 5239, 5274

    wire lower = ~(~s[5] & ~s[6] & gm[0] & txt & old);            // 0 5578 NAND5: 5588, 5623, 5658, 5692, 5727 -> 5762
    assign font5 = ~(lower & ~s[5]);                              // 0 5858 NAND2: 5867, 5936

    wire i0 = ~(~r[6] & ~gm[0] & gm[1] & txt & old);              // 1 6554 NAND5: 6564, 6600, 6634, 6669, 6704 -> 6740
    wire i1 = ~(old & gm[1] & txt & gm[0] & ~r[6] & r[5]);        // 1 5768 NAND6: 5797, 5832, 5866, 5901, 5936, 5971 -> 6006
    wire i2 = ~(old & ~gm[1] & txt & gm[0] & ~r[6] & ~r[5]);      // 2 6218 NAND6: 6251, 6285, 6320, 6355, 6390, 6425 -> 6460
    wire i3 = ~(r[6] & ~gm[1] & txt & old);                       // 2 6544 NAND4: 6564, 6599, 6634, 6669 -> 6704
    assign invert = ~(i3 & i2 & i0 & i1);                         // 1 6754 NAND4: 6774, 6809, 6844, 6879 -> 6914
endmodule
