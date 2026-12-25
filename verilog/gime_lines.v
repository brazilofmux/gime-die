// Lines per row in the CoCo 1/2 modes on the 1986 GIME, columns 15-17 y 4990-7540.
// Read from the die (NOTES: "1986: THE OLD-MODE LINES PER ROW AND THE TEXT SHIFT REGISTER ARE READ"). v = SAM V2-V0, ag = FF22 bit 7 (V 7569).
// lpr = FF98 D2-D0: latches 14 6065, 17 6095, 16 6945. The same gates as the 1987's (gime87_lines.v), in another place.
// The four-colour terms of the 1986 are in gime_mode.v. Row heights MEASURED by Luc Dion on both chips (gime-measurements 1.2, section 9).
module gime_lines (input coco3, ag, input [2:0] v, lpr, output [2:0] code);
    wire coco = ~coco3;                                    // 16 5618 -> 5582 = V 7312 / V 7311
    wire nv0 = ~v[0], nv1 = ~v[1], nv2 = ~v[2];            // V 7460 (15 7086 -> 7051), V 7502 (15 6144 -> 6180), V 7534
    wire ag_n = ~ag;                                       // V 7894
    wire txt_n = ~(coco & ag_n);                           // 16 NAND2 5794, 5864 -> 5828
    wire a_n = ~(v[0] & v[1] & nv2 & ag & coco);           // 15 NAND5 7122, 7157, 7192, 7227, 7262 -> 7297: V = 3
    wire b_n = ~(nv0 & nv1 & v[2] & ag & coco);            // 16 NAND5 6597, 6632, 6666, 6701, 6736 -> 6772: V = 4
    wire c_n = ~(coco & ag & nv2 & nv1);                   // 15 NAND4 6563, 6598, 6634, 6667 -> 6529: V = 0, 1
    wire d_n = ~(coco & ag & nv2 & nv0);                   // 16 NAND4 6456, 6492, 6529, 6562 -> 6420: V = 0, 2
    wire l0_n = ~(coco3 & lpr[0]);                         // 16 NAND2 7399, 7330 -> 7365
    wire l1_n = ~(coco3 & lpr[1]);                         // 17 NAND2 4990, 5060 -> 5025 = V 6120
    wire l2_n = ~(coco3 & lpr[2]);                         // 16 NAND2 5478, 5548 -> 5513
    assign code[0] = ~(b_n & a_n & l0_n);                  // 16 NAND3 7435, 7470, 7503 -> 7540 = V 7249
    assign code[1] = ~(l1_n & txt_n & c_n & d_n);          // 16 NAND4 5932, 5969, 6002, 6037 -> 5897 = V 6809
    assign code[2] = ~(l2_n & txt_n);                      // 16 NAND2 5688, 5757 -> 5723 = V 6266
endmodule
