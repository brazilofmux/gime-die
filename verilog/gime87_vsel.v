// Picks the row length for the address step in gime87_vrow.v (1987 GIME). NOTES.md has the coordinates of every gate.
// The same decoder as the 1986's gime_vsel.v, gate for gate, in another place: two sums make a 2-bit code, four NOR gates decode it.
// The code also sets the clock of the fetch counter (P and Q of the notes). Nothing here causes the 32-byte row fault: that is the carry in gime87_vrow.v.
module gime87_vsel(input [2:1] hres, input attr, gfx, txt, output m16, m32, m64, m128);
  wire p = ~&{~&{gfx, ~hres[2]}, ~&{txt, ~hres[2], ~attr}};                                  // NAND2 13 8408 of 13 7930, 13 8500: 1 = short rows (16 or 32)
  wire q = ~&{~&{gfx, ~hres[1]}, ~&{txt, hres[2], ~attr}, ~&{txt, ~hres[2], attr}};          // NAND3 11 9304 of 11 9432, 11 8432, 11 7488: 1 = 16 or 64
  wire p_n = ~p, q_n = ~q;                                                                   // inverters 37 17420, 36 16410
  assign m16  = ~(p_n | q_n);                                                                // 37 17490
  assign m32  = ~(p_n | q);                                                                  // 37 17630
  assign m64  = ~(p | q_n);                                                                  // 36 16268
  assign m128 = ~(p | q);                                                                    // 36 16478
endmodule
