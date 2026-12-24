// Test only, not chip logic. The 1987 colour gates equal the 1986's for every register setting and every byte.
module check_color87 (
    input wire coco, bp, ag, v0, css, z, lower, pix, input wire [4:0] ff99, input wire [2:0] gm, input wire [5:0] attr,
    input wire [7:0] r, input wire [3:0] q, output wire ok
);
    wire coco3, text, attr_en, graphics, cres1; wire [2:1] hres;
    gime_mode m (.coco(coco), .bp(bp), .ff99(ff99), .ag(ag), .gm(gm), .v0(v0), .coco3(coco3), .text(text), .attr_en(attr_en),
                 .graphics(graphics), .hres(hres), .cres1(cres1));
    // 1986
    wire n0, n2, n3; wire [1:0] n1; wire [3:0] let, blk, d86; wire [3:1] gx;
    wire right = text & ~hres[2] & z;
    gime_gfxcolor c (.q(q), .graphics(graphics), .coco3(coco3), .cres1(cres1), .attr_en(attr_en), .gfx0_n(n0), .gfx1_n(n1), .gfx2_n(n2), .gfx3_n(n3));
    gime_oldgfx   o (.coco3(coco3), .graphics(graphics), .gm0(gm[0]), .css(css), .q1(q[1]), .gfx(gx));
    gime_oldtext  l (.coco3(coco3), .text(text), .attr_en(attr_en), .ag(ag), .css(css), .r7(r[7]), .pix(pix), .letter(let));
    gime_oldsemi  b (.coco3(coco3), .ag(ag), .r(r), .lower(lower), .right(right), .block(blk));
    gime_textcolor t (.fg(pix), .invert(1'b0), .coco3(coco3), .text(text), .attr_en(attr_en), .attr(attr), .k(r[7]), .m(~ag), .n(~coco3),
        .other0_n(n0), .other1_n(n1), .other2_n(n2), .other3_n({3'b111, n3}), .old({gx, 1'b0} | let | blk), .color(), .color_d(d86));
    // 1987
    wire w0, w1, w2, w3; wire [3:0] d87;
    gime87_gfxcolor g (.q(q), .graphics(graphics), .coco3(coco3), .cres1(cres1), .cres0(attr_en), .gfx0_n(w0), .gfx1_n(w1), .gfx2_n(w2), .gfx3_n(w3));
    gime87_color    e (.pix(pix), .coco3(coco3), .text(text), .graphics(graphics), .attr_en(attr_en), .ag(ag), .gm0(gm[0]), .css(css),
        .hres2(hres[2]), .z(z), .lower(lower), .attr(attr), .r(r), .q1(q[1]), .gfx0_n(w0), .gfx1_n(w1), .gfx2_n(w2), .gfx3_n(w3), .color_d(d87));
    assign ok = d86 == d87;
endmodule
