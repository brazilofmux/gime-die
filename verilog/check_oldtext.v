// Test only, not chip logic. Two claims about the letter terms of the CoCo 1/2 colours:
// 1. CoCo 1/2 text, screen byte bit 7 = 0: palette 12/13, or 14/15 with CSS on (the numbers VCC uses). With bit 7 = 1 no letter term fires.
// 2. CoCo 3 text: these gates never change the colour, whatever FF22 or the screen byte hold.
// 3. CoCo 1/2 semigraphics (bit 7 = 1): a lit quarter shows palette 0-7 from bits 6-4, an unlit one palette 8. Bits 3, 2, 1, 0 are
//    the upper left, upper right, lower left and lower right quarters (the documented block format).
// The old graphics terms are left out: they all need graphics = 1 (see check_oldgfx.v). S = 1 gives the odd palette of the pair.
module check_oldtext (
    input wire bp, input wire [4:0] ff99, input wire [2:0] gm, input wire v0, css, lower, right, ag, input wire [7:0] r, input wire fg, invert, k, m, n, input wire [5:0] attr,
    output wire ok
);
    wire pix = fg ^ invert, r7 = r[7];
    wire c1, t1, a1, c3, t3, a3; wire [3:0] l1, l3, s1, s3, d1, d3, ref3;
    gime_mode m1 (.coco(1'b1), .bp(bp), .ff99(ff99), .ag(1'b0), .gm(gm), .v0(v0), .coco3(c1), .text(t1), .attr_en(a1));
    gime_oldtext o1 (.coco3(c1), .text(t1), .attr_en(a1), .ag(1'b0), .css(css), .r7(r7), .pix(pix), .letter(l1));
    gime_oldsemi g1 (.coco3(c1), .ag(1'b0), .r(r), .lower(lower), .right(right), .block(s1));
    gime_textcolor x1 (.fg(fg), .invert(invert), .coco3(c1), .text(t1), .attr_en(a1), .attr(attr), .k(k), .m(m), .n(n),
        .other0_n(1'b1), .other1_n(2'b11), .other2_n(1'b1), .other3_n(4'b1111), .old(l1 | s1), .color(), .color_d(d1));

    gime_mode m3 (.coco(1'b0), .bp(1'b0), .ff99(ff99), .ag(ag), .gm(gm), .v0(v0), .coco3(c3), .text(t3), .attr_en(a3));
    gime_oldtext o3 (.coco3(c3), .text(t3), .attr_en(a3), .ag(ag), .css(css), .r7(r7), .pix(pix), .letter(l3));
    gime_oldsemi g3 (.coco3(c3), .ag(ag), .r(r), .lower(lower), .right(right), .block(s3));
    gime_textcolor x3 (.fg(fg), .invert(invert), .coco3(c3), .text(t3), .attr_en(a3), .attr(attr), .k(k), .m(m), .n(n),
        .other0_n(1'b1), .other1_n(2'b11), .other2_n(1'b1), .other3_n(4'b1111), .old(l3 | s3), .color(ref3), .color_d(d3));

    wire lit = lower ? (right ? r[0] : r[1]) : (right ? r[2] : r[3]);
    wire [3:0] want = r7 ? (lit ? {1'b0, r[6:4]} : 4'd8) : {2'b11, css, pix};
    assign ok = (~d1 == want) & (~d3 == ref3);
endmodule
