// The once-per-row step of the screen address, A3-A8, on the 1987 GIME: columns 35-37 (NOTES.md has the coordinates).
// The same adder as gime_vrow.v (1986), term by term, with one difference: the 32-byte term of A8.
//   1986: m32 & a5 & a6 & a7                       1987: m32 & (a5 | a3 & a4) & a6 & a7
// The extra gate is column 36 18156, an OAI21: NOT((~a3 | ~a4) & ~a5). Its output (row 18239) loops round at x 20975 to
// the NAND4 column 36 18294 (row 18413), where the 1986 chip has plain a5.
// It supplies the carry that 40-byte rows lack on the 1986. But no x5 goes into it, so it also acts on 32-byte rows,
// where a3 & a4 must NOT carry: from a[7:3] = 11011 the step is 32 + 256. Proved in check_vrow87.v; a PREDICTION, not yet seen on a machine.
// READ: all eight inputs of A8's sum, and the gates of A3 to A7 but for what follows.
// NOT FOLLOWED, taken from the 1986: the m32 input of m32 & a5 (A6, column 36 17106), and x5 & m64 (A4).
// The names m16..m128 and x5 come from the arithmetic; their drivers are not traced on this chip.
module gime87_vrow(input [8:3] a, input m16, m32, m64, m128, x5, hven, output [8:3] t);
  wire nx = ~x5;                                                         // column 35 19838
  assign t[3] = x5 & m32;                                                // column 34 18852
  assign t[4] = ~&{~&{x5, m64}, ~&{m32, x5, a[3]}, ~m16};                // column 37 18922; column 36 19098, column 37 19202
  assign t[5] = ~&{~&{m16, a[4]}, ~&{nx, m32}, ~&{x5, m32, ~a[3] | ~a[4]}, ~&{m64, x5, a[4]}, ~&{m128, x5}};
                                                                         // 35 19434; 35 19270, 36 18852, 36 17978, 36 19480, 35 19654
  assign t[6] = ~&{~&{a[5], x5, m128}, ~&{m64, x5, ~a[4] | ~a[5]}, ~&{m64, nx}, ~&{m32, a[5]},
                   ~&{x5, a[4], a[3], m32}, ~&{m16, a[4], a[5]}};         // 36 16920, 36 16616, 36 17840, 36 17106, 36 18642, 36 16792
  assign t[7] = ~&{~&{x5, a[6], a[4], a[3], m32}, ~&{m64, a[4], a[5], x5}, ~&{a[6], m64}, ~&{x5, m128, ~a[5] | ~a[6]},
                   ~&{a[6], a[5], m32}, ~&{m16, a[4], a[5], a[6]}, ~&{m128, nx}};
                                                                         // 36 19272, 36 19900, 37 19410, 36 17490, 37 19272, 37 19548, 36 18992
  wire c5 = ~((~a[3] | ~a[4]) & ~a[5]);                                  // 36 18156, new on this chip
  assign t[8] = ~&{~&{x5, a[7], a[5], a[4], m64}, ~&{m128, x5, a[5], a[6]}, ~&{a[7], x5, m128}, ~&{m128, a[7], nx},
                   ~&{m64, a[6], a[7]}, ~&{m32, c5, a[6], a[7]}, ~&{m16, a[4], a[5], a[6], a[7]}, ~hven};
                                                                         // 35 18152; 35 17736, 35 18468, 35 17934, 36 17654, 36 18504, 36 18294, 35 18702
endmodule

// HVEN (FF9F D7) keeps A3-A7 still: one AND2 in front of the carry-in of each counter cell, all on NOT HVEN = strong inverter 36 16152 (latch 31 15790).
// A8 has none; there HVEN turns t[8] on (NAND8 pin 18448, the same wire).
module gime87_vrow_hven(input [8:3] t, input hven, output [8:3] c);
  wire run = ~hven;                                                      // 16250 -> V 21029 / 21033, V 20379 / 20384 -> 18448 -> V 19451
  assign c[7:3] = t[7:3] & {5{run}};                                     // 35 19130 (A7), 37 17734 (A6), 35 18958 (A5), 37 18748 (A4), 32 18154 (A3, by what is left)
  assign c[8] = t[8];
endmodule
