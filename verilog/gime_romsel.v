// ROM select of the 1986 GIME (internal ROM, cartridge ROM), read from the die.
// Numbers are cell column and top edge in metal pixels. Same gates and terms as the 1987 (gime87_romsel.v); check_romsel.py proves them equal.
// a = CPU address. m = A14 to A18 after the MMU. ty = all-RAM bit (FFDF). mc3, mc1, mc0 = FF90 bits 3, 1, 0.
// By use, not followed to their latches: which wire is mc1 and which is mc0. By elimination: the order of ~mc1 and FExx on i2.
module gime_romsel (input [15:0] a, input [18:14] m, input rw, ty, mc3, mc1, mc0, output rom_int, rom_ext);
    wire nff = ~(&a[15:8]);                                          // V 7279 = V 6846
    wire nfe = ~(&a[15:9] & ~a[8]);                                  // V 5413
    wire ff  = ~nff;                                                 // 17 20738
    wire fe  = ~nfe;                                                 // 18 21327
    wire b   = ~ty;                                                  // V 7950
    wire h = &{rw, m[15], m[16], m[17], m[18]};                      // 17 21330, 17 20738
    wire n = &{rw, m[14], m[15], m[16], m[17], m[18]};               // 17 21086, 18 20525
    wire e = &{rw, m[18], m[17], m[16], nff, m[15], b, nff};         // 16 21158, 16 21054
    wire y = ~m[14];                                                 // 16 20634
    wire i0 = ~&{~mc0, mc1, ~mc3, e};                                // 16 20005
    wire i1 = ~&{~mc0, mc1, mc3, nfe, e};                            // 16 20145
    wire i2 = ~&{~mc3, y, ~mc1, fe, e};                              // 16 20740
    wire i3 = ~&{e, y, nfe, ~mc1};                                   // 17 20899
    wire i4 = ~&{ff, nfe, a[7], a[6], a[5]};                         // 18 21432
    assign rom_int = ~&{i0, i1, i2, i3, i4};                         // 16 20378
    wire x0 = ~&{nff, b, ~mc3, mc0, mc1, h};                         // 17 20073
    wire x1 = ~&{mc0, mc1, mc3, b, h, nfe, nff, h};                  // 17 20317
    wire x2 = ~&{n, ~mc1, ~mc3, b, nff};                             // 18 20314
    wire x3 = ~&{n, nff, nfe, mc3, b, ~mc1};                         // 18 20070
    assign rom_ext = ~&{x0, x1, x2, x3};                             // 17 19759
endmodule
