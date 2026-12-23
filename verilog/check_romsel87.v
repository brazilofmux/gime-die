// The gates against the documented ROM map, and, with the device select gates behind them, no clash with I/O.
module check_romsel87 (input [15:0] a, input [18:14] m, input rw, ty, mc3, mc2, mc1, mc0, e, output ok);
    wire ri, rx;
    wire [2:0] s;
    gime87_romsel r (.a(a), .m(m), .rw(rw), .ty(ty), .mc3(mc3), .mc1(mc1), .mc0(mc0), .rom_int(ri), .rom_ext(rx));
    gime87_devsel d (.a(a), .d2(mc2), .rom_en(e), .rom_int(ri), .rom_ext(rx), .s(s));
    wire area = rw && !ty && (m >= 5'b11110) && (a < 16'hff00) && !(mc3 && a >= 16'hfe00);
    wire lower = !m[14];
    wire want_i = (a >= 16'hffe0) || (area && (mc1 ? !mc0 : lower));
    wire want_x = area && (mc1 ? mc0 : !lower);
    wire map = (ri == want_i) && (rx == want_x) && !(ri && rx);
    wire io = (a >= 16'hff00) && (a < 16'hff80);
    wire pins = ((s == 3'd0) == (e && ri)) && ((s == 3'd1) == (e && rx)) && !(io && (ri || rx));
    assign ok = map && pins;
endmodule
