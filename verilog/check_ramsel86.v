// Every address, MMU page and mode: equal to the 1987's decoder and to the documented map.
module check_ramsel86 (input [15:0] a, input [18:15] m, input ty, mc3, output ok);
    wire r86, r87, d;
    wire ff = &a[15:8], fe = &a[15:9] & ~a[8];
    gime_ramsel  x (.nff(~ff), .top(&a[15:9]), .m(m), .ty(ty), .mc3(mc3), .ram(r86));
    gime87_cpurd y (.a(a), .m(m), .rw(1'b1), .ty(ty), .mc3(mc3), .rst_n(1'b1), .e1(1'b0), .e2(1'b0), .ram(r87), .drive(d));
    wire doc = ~ff & (m != 4'hf | ty | (fe & mc3));      // ROM only in the last 32K, not in all-RAM mode, not at FExx with FF90 D3
    assign ok = (r86 == r87) & (r86 == doc);
endmodule
