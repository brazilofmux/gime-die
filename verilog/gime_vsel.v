// Picks the row length for the address step in gime_vrow.v (1986 GIME). NOTES.md has the coordinates of every gate.
// Two sums of products in columns 0-1 make a 2-bit code (active low), and four NOR gates at the foot of column 8 decode it.
// Text rows double when attributes are on: 32 / 64 bytes without, 64 / 128 with. Graphics: 16, 32, 64, 128 from HRES2, HRES1.
// NOT HERE: x5 (the 5/4 step, V 4286). It is the 320-pixel width by its use (gime_hcount.v), but its driver has not been found.
module gime_vsel(input [2:1] hres, input attr, gfx, txt, output m16, m32, m64, m128);
  wire p = ~&{~&{gfx, ~hres[2]}, ~&{txt, ~hres[2], ~attr}};                                  // V 18723: 1 = short rows (16 or 32)
  wire q = ~&{~&{gfx, ~hres[1]}, ~&{txt, hres[2], ~attr}, ~&{txt, ~hres[2], attr}};          // V 17144: 1 = 16 or 64
  assign m16  = ~(~p | ~q);                                                                  // column 8, output row 21064
  assign m32  = ~(~p |  q);                                                                  // 21518
  assign m64  = ~( p | ~q);                                                                  // 21273
  assign m128 = ~( p |  q);                                                                  // 21378
endmodule
