// Test only, not chip logic. CoCo 1/2 graphics from screen byte to palette number: load a byte, shift it out, compare every pixel.
// Expected, as VCC draws it: two colours = palette 8/9, or 10/11 with CSS on; four colours = 0-3, or 4-7 with CSS on.
// The SAM bit v0 is set the documented way for each of the eight 6847 modes. Second claim: in CoCo 3 mode none of these gates fires.
// Third claim: the second pair of attribute gates in gime_textcolor (k, m, n) can never act, in any mode, whatever the registers hold.
module check_oldgfx (
    input wire [7:0] start, d, r, fill, input wire [4:0] ff99, input wire [2:0] gm, input wire css, bp, ag3, v3, lower, right, fg, invert,
    input wire coco4, bp4, ag4, v4, input wire [5:0] attr, output wire ok
);
    wire four = ~gm[0];                                              // CG modes are even, RG modes odd
    wire v0 = gm == 3'd0 | gm == 3'd1 | gm == 3'd3 | gm == 3'd5;     // SAM V0: 1 for the modes with 16 bytes per row
    wire c1, t1, a1, g1, cr1, c3, t3, a3, g3;
    gime_mode m1 (.coco(1'b1), .bp(bp), .ff99(ff99), .ag(1'b1), .gm(gm), .v0(v0), .coco3(c1), .text(t1), .attr_en(a1), .graphics(g1), .cres1(cr1));
    gime_mode m3 (.coco(1'b0), .bp(bp), .ff99(ff99), .ag(ag3), .gm(gm), .v0(v3), .coco3(c3), .text(t3), .attr_en(a3), .graphics(g3));
    wire [3:1] x3; gime_oldgfx o3 (.coco3(c3), .graphics(g3), .attr_en(a3), .css(css), .q1(d[1]), .gfx(x3));
    wire [71:0] q; wire [31:0] cd; wire [7:0] good;
    gime_gfxnext load (.q(start), .d(d), .cres1(cr1), .attr_en(a1), .shift(1'b0), .fill(fill[7]), .next(q[7:0]));
    genvar i;
    generate for (i = 0; i < 8; i = i + 1) begin : px
        gime_gfxnext s (.q(q[8*i+7:8*i]), .d(~d), .cres1(cr1), .attr_en(a1), .shift(1'b1), .fill(fill[i]), .next(q[8*i+15:8*i+8]));
        wire n0, n2, n3; wire [1:0] n1; wire [3:0] let, blk; wire [3:1] gx;
        gime_gfxcolor c (.q(q[8*i+3:8*i]), .graphics(g1), .coco3(c1), .cres1(cr1), .attr_en(a1), .gfx0_n(n0), .gfx1_n(n1), .gfx2_n(n2), .gfx3_n(n3));
        gime_oldgfx o (.coco3(c1), .graphics(g1), .attr_en(a1), .css(css), .q1(q[8*i+1]), .gfx(gx));
        gime_oldtext l (.coco3(c1), .text(t1), .attr_en(a1), .ag(1'b1), .css(css), .r7(r[7]), .pix(fg ^ invert), .letter(let));
        gime_oldsemi b (.coco3(c1), .ag(1'b1), .r(r), .lower(lower), .right(right), .block(blk));
        gime_textcolor t (.fg(fg), .invert(invert), .coco3(c1), .text(t1), .attr_en(a1), .attr(attr), .k(~r[5]), .m(1'b0), .n(~c1),    // m = NOT A/G, and A/G is 1 here
           
            .other0_n(n0), .other1_n(n1), .other2_n(n2), .other3_n({3'b111, n3}), .old({gx, 1'b0} | let | blk), .color(), .color_d(cd[4*i+3:4*i]));
        wire [3:0] want = four ? {1'b0, css, d[7-2*(i%4)], d[6-2*(i%4)]} : {2'b10, css, d[7-i]};
        assign good[i] = (four & i > 3) | ~cd[4*i+3:4*i] == want;
    end endgenerate
    wire c4, a4; gime_mode m4 (.coco(coco4), .bp(bp4), .ff99(ff99), .ag(ag4), .gm(gm), .v0(v4), .coco3(c4), .attr_en(a4));
    wire dead = ~(a4 & ~c4 & ~ag4);
    assign ok = &good & x3 == 3'b0 & dead;
endmodule
