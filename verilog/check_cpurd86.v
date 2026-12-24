// The 1986 answers a read, and takes a RAM byte, exactly when the 1987 does.
module check_cpurd86 (input [15:0] a, input [18:15] m, input rw, ty, mc3, e1, e2, input [3:0] n, output ok);
    wire r86, r87, d86, d87, o86, s87;
    gime_ramsel  s (.nff(~&a[15:8]), .fe(&a[15:9] & ~a[8]), .m(m), .ty(ty), .mc3(mc3), .ram(r86));
    gime_cpurd   x (.a(a), .ram(r86), .rw(rw), .e1(e1), .e2(e2), .drive(d86));
    gime87_cpurd y (.a(a), .m(m), .rw(rw), .ty(ty), .mc3(mc3), .rst_n(1'b1), .e1(e1), .e2(e2), .ram(r87), .drive(d87));
    gime_ramtake   t (.f2(n[0]), .f1(n[1]), .t(n[2]), .n1(n[3]), .a0(a[0]), .open(o86));
    gime87_ramtake u (.c2(n[0]), .c4(n[1]), .c8(n[2]), .c16(n[3]), .late(a[0]), .strobe_n(s87));
    wire doc = rw & (r86 | (a >= 16'hff80 & a <= 16'hffdf) | e1 | e2);
    assign ok = (d86 == d87) & (d86 == doc) & (o86 == ~s87) & (o86 == (n == (a[0] ? 4'd7 : 4'd5)));
endmodule
