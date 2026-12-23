module check_devsel87 (input [15:0] a, input d2, rom_en, rom_int, rom_ext, output ok);
    wire [2:0] s;
    gime87_devsel u (.a(a), .d2(d2), .rom_en(rom_en), .rom_int(rom_int), .rom_ext(rom_ext), .s(s));
    // documented: PIAs at FF00-FF0F and FF20-FF2F; SCS = FF40-FF5F, or FF50-FF5F with FF90 bit 2 = 0
    wire io  = a >= 16'hFF00;
    wire pia = (a & 16'hFFD0) == 16'hFF00;
    wire scs = a >= 16'hFF40 && a <= 16'hFF5F && (d2 || a[4]);
    // assumed: no ROM select while an I/O address is out, never both at once
    wire legal = !(rom_en && io) && !(rom_en && rom_int && rom_ext);
    wire good = ((s == 3'd0) == (rom_en && rom_int)) && ((s == 3'd1) == (rom_en && rom_ext))
             && ((s == 3'd2) == pia) && ((s == 3'd6) == scs)
             && ((s == 3'd4) == (!d2 && a[15:3] == 13'h1FE8)) && ((s == 3'd5) == (!d2 && a[15:3] == 13'h1FE9))
             && ((s == 3'd3) == (io && !a[7] && (a[6] ? a[5] : a[4])));
    assign ok = !legal || good;
endmodule
