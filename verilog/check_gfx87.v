// The 1987 pixel register logic and colour terms equal the 1986's (whose fill input is taken as 0, the value tied in on the 1987),
// and with CRES = 3 the next state is all zeros whatever the byte or the register holds.
module check_gfx87 (input wire [7:0] q, d, input wire cres1, cres0, shift, graphics, coco3, output wire ok);
    wire [7:0] a, b;
    gime_gfxnext   x (.q(q), .d(d), .cres1(cres1), .attr_en(cres0), .shift(shift), .fill(1'b0), .next(a));
    gime87_gfxnext y (.q(q), .d(d), .cres1(cres1), .cres0(cres0), .shift(shift), .next(b));
    wire a0, a2, a3, b0, b1, b2, b3; wire [1:0] a1;
    gime_gfxcolor   u (.q(q[3:0]), .graphics(graphics), .coco3(coco3), .cres1(cres1), .attr_en(cres0),
                       .gfx0_n(a0), .gfx1_n(a1), .gfx2_n(a2), .gfx3_n(a3));
    gime87_gfxcolor v (.q(q[3:0]), .graphics(graphics), .coco3(coco3), .cres1(cres1), .cres0(cres0),
                       .gfx0_n(b0), .gfx1_n(b1), .gfx2_n(b2), .gfx3_n(b3));
    assign ok = (a == b) & (a0 == b0) & (&a1 == b1) & (a2 == b2) & (a3 == b3) & (~(cres1 & cres0) | (b == 0));
endmodule
