// 1987 GIME: from the last cell of the letter shift register to the inverse gate: attributes, underline and blink.
// From the die photos, see NOTES.md, "THE 1987 UNDERLINE AND BLINK GATES". Positions are metal-photo column and row of the 1987 set.
// Gate for gate the 1986 circuit (gime_textpixel.v, underline of gime_rowdecode.v); check_textdot87.py proves both the same.
// The blink phase comes from the same two toggle flip-flops as in gime_blink.v: column 19 14084 (clock 14545 = the timer event, V 6151),
// then column 18 13458 (clock 13917), both cleared by V 5962; output 13393 -> V 5952 -> 11997 -> V 12351.
module gime87_textdot (
    input  wire pixel,       // 3 10614 -> V 11984 -> 10440, V 12815 -> 9742, V 12807 -> 8798
    input  wire attr6,       // latch 3 8430: 8729 -> V 12293 -> 10231, V 12729 -> 10684. Underline
    input  wire attr7,       // latch 3 8838: 9148 -> V 12154 -> 10126 -> V 12789, bends to V 12756 -> 10545 -> V 12325 -> 10650. Blink
    input  wire attr_en,     // V 12045: 10300, 10475, 10615; V 12928 -> 9707
    input  wire underline,   // V 10992 -> V 10978 -> V 12282 -> 10754, V 12784 -> 10265
    input  wire blink_on,    // V 12351 -> 10720, V 12350 -> 10510
    output wire fg           // 10091 -> V 11985, bends to V 11959 -> 8903 -> V 11992 -> V 11963 -> 6495, the inverse gate
);
    wire attr_off = ~attr_en;                                      // 5 7976: 7996 -> 8030 -> V 13075
    wire attr7_n  = ~attr7;                                        // 4 10106: 10126 -> 10161 -> V 12731
    wire p1 = ~(attr7_n & pixel & attr_en);                        // 5 9652 NAND3: 9777, 9742, 9707 -> 9672 -> V 12928 -> V 12069
    wire p2 = ~(attr7 & pixel & attr_en & blink_on);               // 4 10390 NAND4: 10545, 10440, 10475, 10510 -> 10405 -> V 11964
    wire p3 = ~(pixel & attr_off);                                 // 5 8710 NAND2: 8798, 8729 -> 8763 -> V 12775 -> 9147 over 4 -> V 12356
    wire u1 = ~(attr7_n & attr6 & underline & attr_en);            // 4 10176 NAND4: 10196, 10231, 10265, 10300 -> 10335 -> V 12357
    wire u2 = ~(attr7 & attr6 & underline & attr_en & blink_on);   // 4 10560 NAND5: 10650, 10684, 10754, 10615, 10720 -> 10579 -> V 11938
    assign fg = ~(p1 & p2 & p3 & u1 & u2);                         // 3 10060 NAND5: 10266, 10230, 10161, 10196, 10126 -> 10091
endmodule

// The underline row. Followed by wire: lpr[1] both ways, row[0] true, row[3] both ways. The other inputs are taken from the 1986 by
// elimination: the gates have the right number of inputs, four shared between the first two. A real 1987 underlines the same rows.
module gime87_underline (input wire [2:0] lpr, input wire [3:0] row, output wire underline);
    wire [2:0] l = lpr, ln = ~lpr;
    wire [3:0] b = row, bn = ~row;
    wire u10x = ~(bn[0] & ln[1] & b[3] & (l[2] & bn[2] & bn[1]));     // 24 17970 NAND6: 17999, 18173, 18103, (18034, 18069, 18138) -> 18208
    wire u11x = ~( b[0] &  l[1] & b[3] & (l[2] & bn[2] & bn[1]));     // 24 18364 NAND6: 18591, 18417, 18487, (18557, 18522, 18452) -> 18382
    wire u011 = ~(bn[3] & l[1] & b[0] & (ln[2] & l[0] & b[2] & b[1])); // 23 17666 NAND7: 17825, 17894, 17720, (17755, 17790, 17860, 17929) -> 17964
    assign underline = ~(u10x & u11x & u011);                        // 24 18226 NAND3: 18313, 18348, 18278 -> 18243 -> V 10992
endmodule
