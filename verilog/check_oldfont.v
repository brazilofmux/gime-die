// Test only, not chip logic. From the screen byte and a font dot to the palette number, in the CoCo 1/2 text mode.
// Expected (6847T1 as documented): codes 64-95 are capitals and 96-127 symbols, dark on the light colour. 0-31 and 32-63 are the same,
// inverse. FF22 bit 4 turns 0-31 into small letters, not inverse. FF22 bit 5 swaps ink and paper everywhere.
// Dark = palette 12 / 14, light = 13 / 15: BASIC's own palette has black in 12 and 14, green in 13 and orange in 15.
// Second claim: with coco3 = 1 the code reaches the font unchanged and nothing is inverted.
module check_oldfont (
    input wire [6:0] code, input wire [2:0] gm, input wire css, v0, bp, ag3, dot, input wire [4:0] ff99, input wire [5:0] attr, output wire ok
);
    wire c1, t1, a1; gime_mode m (.coco(1'b1), .bp(bp), .ff99(ff99), .ag(1'b0), .gm(gm), .v0(v0), .coco3(c1), .text(t1), .attr_en(a1));
    wire f6, f5, inv; gime_oldfont f (.coco3(c1), .ag(1'b0), .gm(gm[1:0]), .s(code[6:5]), .r(code[6:5]), .font6(f6), .font5(f5), .invert(inv));
    wire [3:0] let, cd;
    gime_oldtext l (.coco3(c1), .text(t1), .attr_en(a1), .ag(1'b0), .css(css), .r7(1'b0), .pix(dot ^ inv), .letter(let));
    gime_textcolor t (.fg(dot), .invert(inv), .coco3(c1), .text(t1), .attr_en(a1), .attr(attr), .k(1'b0), .m(1'b1), .n(1'b1),
        .other0_n(1'b1), .other1_n(2'b11), .other2_n(1'b1), .other3_n(4'b1111), .old(let), .color(), .color_d(cd));

    wire small = gm[0] & code[6:5] == 2'b00;
    wire [6:0] want_char = small ? {2'b11, code[4:0]} : code[5] ? {2'b01, code[4:0]} : {2'b10, code[4:0]};
    wire light_ink = (~code[6] & ~small) ^ gm[1];
    wire light = dot ? light_ink : ~light_ink;

    wire g6, g5, inv3; gime_oldfont f3 (.coco3(1'b1), .ag(ag3), .gm(gm[1:0]), .s(code[6:5]), .r(code[6:5]), .font6(g6), .font5(g5), .invert(inv3));
    assign ok = {f6, f5, code[4:0]} == want_char & ~cd == {2'b11, css, light} & {g6, g5} == code[6:5] & ~inv3;
endmodule
