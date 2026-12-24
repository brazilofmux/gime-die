// The 1986 device select against the 1987's, every input. In normal use the pins show the code and FF91 bits 1, 2 stay 0.
module check_devsel (input [15:0] a, input d2, rom_en, rom_int, rom_ext, ca, cb, cc, w1, w2, output ok);
    wire [2:0] s6, s7, p;
    wire q1, q2;
    gime_devsel   u6 (.a(a), .d2(d2), .rom_en(rom_en), .rom_int(rom_int), .rom_ext(rom_ext), .s(s6));
    gime87_devsel u7 (.a(a), .d2(d2), .rom_en(rom_en), .rom_int(rom_int), .rom_ext(rom_ext), .s(s7));
    gime_spins    up (.test_pin(1'b1), .code(s6), .a(ca), .b(cb), .c(cc), .s(p));
    gime_ff91test uq (.test_pin(1'b1), .d1(w1), .d2(w2), .q1(q1), .q2(q2));
    assign ok = s6 == s7 && p == s7 && !q1 && !q2;
endmodule
