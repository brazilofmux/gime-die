// Lines per row and "four colours" in the CoCo 1/2 modes on the 1987 GIME, columns 20-24 y 13880-15780.
// Read from the die (NOTES: "THE OLD-MODE LINES PER ROW ARE READ"). v = SAM V2-V0, ag and gm = the copy of FF22.
// lpr = FF98 D2-D0, named by use here (their latches are not matched to data bits on this chip).
// code is the FF98 lines-per-row code. CoCo 3 mode, as documented: 0, 1 = 1 line, 2 = 2, 3 = 8, 4 = 9, 5 = 10, 6 = 11.
// In CoCo 1/2 mode the codes 1, 2, 6 must give 2, 3, 12 lines to match the old SAM, one more than above. Row heights
// MEASURED by Luc Dion on both chips (gime-measurements 1.2, section 9). The row counter starts AT FF9C (BASIC sets $0F) and the
// end count itself never shows, because the load acts before the line is drawn (gime87_step.v). The end-of-row decoder itself
// has the same gates as the 1986's (gime_rowdecode.v): columns 20-22 y 18640-20800, NOTES: "THE 1987 END OF ROW IS FOUND".
module gime87_lines (input coco, ag, input [2:0] v, gm, lpr, output [2:0] code, output old1_n, old2_n);
    wire coco3 = ~coco;                                    // 27 13686, inverse output; at the L1 and L0 gates by use
    wire nv0 = ~v[0], nv1 = ~v[1], nv2 = ~v[2];            // 21 15290, 21 15150, 21 15220
    wire txt_n = ~(coco & ~ag);                            // 24 14626
    wire a_n = ~(v[0] & v[1] & nv2 & ag & coco);           // 23 14496: V = 3
    wire b_n = ~(nv0 & nv1 & v[2] & ag & coco);            // 22 14628: V = 4
    wire c_n = ~(coco & ag & nv2 & nv1);                   // 21 14732: V = 0, 1
    wire d_n = ~(coco & ag & nv2 & nv0);                   // 21 14942: V = 0, 2
    assign code[0] = ~(a_n & b_n & ~(coco3 & lpr[0]));     // 20 15256, 20 14244
    assign code[1] = ~(c_n & d_n & txt_n & ~(coco3 & lpr[1])); // 22 14278, 22 14138
    assign code[2] = ~(txt_n & ~(coco3 & lpr[2]));         // 23 15640, 24 13894
    assign old1_n = ~(~(&gm) & ag & nv0 & coco);           // 23 14102, with 23 14312
    assign old2_n = ~(coco & ~gm[2] & ~gm[1] & ~gm[0] & ag & v[0]);  // 24 14768 (coco pin by use)
endmodule
