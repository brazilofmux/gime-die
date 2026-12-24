// Test only, not chip logic. At the strobe the 1987 opens group X where the 1986 clocks its first register, and group W where it clocks its third.
// The same at pulse p, with the second set of terms.
module check_fetch87 (input wire n1, h0, h1, h2, attr, g, t, input wire [2:1] h, output wire ok);
    wire s1, s3, b1, b3, xn, wn, xp, wp, u0, u1;
    gime_fetch   u (.c32(h0), .c64(~h1), .c128(h2), .hres(h), .attr(attr), .gfx(g), .txt(t), .slot1(s1), .slot3(s3));
    gime_fetch2  b (.c32(h0), .c64(~h1), .c128(h2), .hres(h), .attr(attr), .gfx(g), .txt(t), .slot1b(b1), .slot3b(b3));
    gime87_fetch v (.n1(n1), .h0(h0), .h1(h1), .h2(h2), .hres(h), .attr(attr), .gfx(g), .txt(t), .strobe(1'b1), .p(1'b0), .x_n(xn), .w_n(wn), .sel(u0));
    gime87_fetch w (.n1(n1), .h0(h0), .h1(h1), .h2(h2), .hres(h), .attr(attr), .gfx(g), .txt(t), .strobe(1'b0), .p(1'b1), .x_n(xp), .w_n(wp), .sel(u1));
    assign ok = (s1 == ~xn) & (s3 == ~wn) & (b1 == ~xp) & (b3 == ~wp);
endmodule
