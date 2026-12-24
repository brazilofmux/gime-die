// Never both banks at once, never during a read, never in the half with crystal/16 = 1; each bank only at its own select.
module check_we87 (input rw, c16, s, t, u, sel, output ok);
    wire a, b;
    gime87_we x (.rw(rw), .c16(c16), .s(s), .t(t), .u(u), .sel(sel), .we0_n(a), .we1_n(b));
    assign ok = (a | b) & (~(rw | c16) | (a & b)) & (a | ~sel) & (b | sel)
              & ((rw | c16 | ~u | (s & t)) | (sel ? ~b : ~a));
endmodule
