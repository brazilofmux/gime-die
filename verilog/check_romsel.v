// The 1986 ROM select against the 1987's, every address and setting.
module check_romsel (input [15:0] a, input [18:14] m, input rw, ty, mc3, mc1, mc0, output ok);
    wire i6, x6, i7, x7;
    gime_romsel   u6 (.a(a), .m(m), .rw(rw), .ty(ty), .mc3(mc3), .mc1(mc1), .mc0(mc0), .rom_int(i6), .rom_ext(x6));
    gime87_romsel u7 (.a(a), .m(m), .rw(rw), .ty(ty), .mc3(mc3), .mc1(mc1), .mc0(mc0), .rom_int(i7), .rom_ext(x7));
    assign ok = i6 == i7 && x6 == x7;
endmodule
