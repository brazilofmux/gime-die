// Test only, not chip logic. CoCo 3 graphics from screen byte to palette number: load one byte, shift it out, and compare every
// pixel with the documented layout (leftmost pixel in the high bits; 2, 4 or 16 colours for CRES 0, 1, 2).
// Also: with CRES = 3, which is not documented, the palette number is 0 whatever the byte.
module check_gfx (
    input wire [7:0] start, d, input wire [7:0] fill, input wire [4:2] ff99hi, input wire [1:0] cres,
    input wire ag, v0, invert, fg, input wire [2:0] gm, input wire [5:0] attr, output wire ok
);
    wire coco3, txt, attr_en, graphics, cres1;
    gime_mode md (.coco(1'b0), .bp(1'b1), .ff99({ff99hi, cres}), .ag(ag), .gm(gm), .v0(v0), .coco3(coco3), .text(txt),
                  .attr_en(attr_en), .graphics(graphics), .hres(), .cres1(cres1));
    wire [71:0] q; wire [31:0] color; wire [7:0] good;
    gime_gfxnext load (.q(start), .d(d), .cres1(cres1), .attr_en(attr_en), .shift(1'b0), .fill(fill[7]), .next(q[7:0]));
    genvar i;
    generate for (i = 0; i < 8; i = i + 1) begin : px
        gime_gfxnext s (.q(q[8*i+7:8*i]), .d(~d), .cres1(cres1), .attr_en(attr_en), .shift(1'b1), .fill(fill[i]), .next(q[8*i+15:8*i+8]));
        wire g0, g2, g3; wire [1:0] g1;
        gime_gfxcolor c (.q(q[8*i+3:8*i]), .graphics(graphics), .coco3(coco3), .cres1(cres1), .attr_en(attr_en),
                         .gfx0_n(g0), .gfx1_n(g1), .gfx2_n(g2), .gfx3_n(g3));
        gime_textcolor t (.fg(fg), .invert(invert), .coco3(coco3), .text(txt), .attr_en(attr_en), .attr(attr), .k(1'b0), .m(1'b0), .n(1'b0),
                          .other0_n(g0), .other1_n(g1), .other2_n(g2), .other3_n({3'b111, g3}), .old(4'b0), .color(color[4*i+3:4*i]), .color_d());
        wire [3:0] want = cres == 0 ? {3'b0, d[7-i]} :
                          cres == 1 ? {2'b0, d[7-2*(i%4)], d[6-2*(i%4)]} :
                          cres == 2 ? (i%2 ? d[3:0] : d[7:4]) : 4'd0;
        assign good[i] = (cres == 1 & i > 3) | (cres == 2 & i > 1) | color[4*i+3:4*i] == want;
    end endgenerate
    assign ok = &good;
endmodule
