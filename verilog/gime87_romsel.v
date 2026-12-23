// ROM selects of the 1987 GIME, read from the die (NOTES: "THE ROM SELECT CASES" and "THE ADDRESS TERMS").
// rom_int and rom_ext feed gime87_devsel, together with rom_en = the E pin.
// a = processor address. m = address after the MMU, bits 18 to 14.
// rw = R/W pin, high for a read. ty = all-RAM bit (FFDE clears it, FFDF sets it); the die carries NOT ty (V 13241).
// mc3, mc1, mc0 = FF90 bits 3, 1, 0. mc3 and mc0 are named by use; mc1 also by its data wire.
module gime87_romsel (input [15:0] a, input [18:14] m, input rw, ty, mc3, mc1, mc0, output rom_int, rom_ext);
    wire nff = ~(&a[15:8]);                                          // 28 16338
    wire nfe = ~(&a[15:9] & ~a[8]);                                  // 28 16000
    wire b   = ~ty;                                                  // 26 17244
    wire h = &{rw, m[15], m[16], m[17], m[18]};                      // 28 16896, 28 16800
    wire n = &{rw, m[14], m[15], m[16], m[17], m[18]};               // 28 17480, 28 17724
    wire e = &{nff, b, m[15], nff, m[16], m[17], m[18], rw};         // 28 17138, 30 17744
    wire y = ~m[14];                                                 // 27 18720
    wire i0 = ~&{mc1, ~mc0, ~mc3, e};                                // 30 17560
    wire i1 = ~&{mc1, ~mc0, mc3, nfe, e};                            // 30 17362
    wire i2 = ~&{~mc1, ~mc3, ~nfe, e, y};                            // 29 18816
    wire i3 = ~&{~mc1, nfe, e, y};                                   // 29 18398
    wire i4 = ~&{~nff, nfe, a[7], a[6], a[5]};                       // 29 19200
    assign rom_int = ~&{i0, i1, i2, i3, i4};                         // 29 18596
    wire x0 = ~&{mc1, mc0, ~mc3, nff, b, h};                         // 29 17444
    wire x1 = ~&{mc1, mc0, mc3, nfe, nff, b, h, h};                  // 29 17104
    wire x2 = ~&{~mc1, ~mc3, nff, b, n};                             // 29 18188
    wire x3 = ~&{~mc1, mc3, nfe, nff, b, n};                         // 29 17866
    assign rom_ext = ~&{x0, x1, x2, x3};                             // 29 17700
endmodule
