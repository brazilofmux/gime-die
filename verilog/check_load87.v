// Test only, not chip logic. The 1987 load gates give the same answer as the 1986 ones for every input.
module check_load87 (input wire p, n1, h0, h1, g, t, input wire [2:1] h, output wire ok);
    wire a, b;
    gime_load   u (.pulse_n(p), .n1(n1), .c32(h0), .c64(~h1), .hres(h), .gfx(g), .txt(t), .load(a));
    gime87_load v (.pulse_n(p), .n1(n1), .h0(h0), .h1(h1), .hres(h), .gfx(g), .txt(t), .load(b));
    assign ok = a == b;
endmodule
