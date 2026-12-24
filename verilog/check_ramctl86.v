// All input combinations: the 1986's gates against the 1987's.
module check_ramctl86 (input c16, t1, l1, t2, ram, h0, fast, rst_n, hold, rw, sel, output ok);
    wire [5:0] a, b;
    gime_ramctl x (.c16(c16), .t1(t1), .l1(l1), .t2(t2), .ram(ram), .h0(h0), .fast(fast), .rst_n(rst_n), .hold(hold), .rw(rw), .sel(sel),
                   .u(a[0]), .hold_next(a[1]), .ras_n(a[2]), .cas_n(a[3]), .wea_n(a[5]), .web_n(a[4]));
    gime87_ramctl y (.c16(c16), .t1(t1), .l1(l1), .t2(t2), .ram(ram), .h0(h0), .fast(fast), .rst_n(rst_n), .hold(hold),
                     .u(b[0]), .hold_next(b[1]), .ras_n(b[2]), .cas_n(b[3]));
    gime87_we z (.rw(rw), .c16(c16), .s(b[2]), .t(b[3]), .u(b[0]), .sel(sel), .we0_n(b[4]), .we1_n(b[5]));
    assign ok = a == b;
endmodule
