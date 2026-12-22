// The once-per-row step of the screen address, A3-A8 (1986 GIME), columns 18-19. NOTES.md has the coordinates of every gate.
// This is an adder, not a ripple counter: one row pulse clocks all of A3-A8 together, and t[i] says whether bit i turns over.
// So t = a XOR (a + bytes per row), worked out by hand-made carry terms.
// Row length = base (16, 32, 64, 128: m16..m128, one at a time) times 5/4 when x5 = 1.
// m16..m128 come from gime_vsel.v, traced to the FF99 bits. INFERRED: x5 = HRES0. That comes from the arithmetic; its driver is not found.
// Read as drawn, two row lengths do not come out right (checked in check_vrow.v):
//   base 16 with x5 (20 bytes): x5 has no effect, the step is 16.
//   base 32 with x5 (40 bytes): there is no gate for the carry x5 & a3 & a4 & a6 & a7 into A8, so from a[7:3] = 11011 the step is 40 - 256.
module gime_vrow(input [8:3] a, input m16, m32, m64, m128, x5, hven, output [8:3] t);
  wire nx = ~x5;                                                         // V 4195
  assign t[3] = x5 & m32;                                                // V 4716
  assign t[4] = ~&{~&{x5, m64}, ~&{m32, x5, a[3]}, ~m16};                // V 4230
  assign t[5] = ~&{~&{m16, a[4]}, ~&{nx, m32}, ~&{x5, m32, ~a[3] | ~a[4]}, ~&{m64, x5, a[4]}, ~&{m128, x5}};             // V 4225
  assign t[6] = ~&{~&{a[5], x5, m128}, ~&{m64, x5, ~a[4] | ~a[5]}, ~&{m64, nx}, ~&{m32, a[5]},
                   ~&{x5, a[4], a[3], m32}, ~&{m16, a[4], a[5]}};         // V 3762, column 19 13602
  assign t[7] = ~&{~&{x5, a[6], a[4], a[3], m32}, ~&{m64, a[4], a[5], x5}, ~&{a[6], m64}, ~&{x5, m128, ~a[5] | ~a[6]},
                   ~&{a[6], a[5], m32}, ~&{m16, a[4], a[5], a[6]}, ~&{m128, nx}};                                        // V 3739
  assign t[8] = ~&{~&{x5, a[7], a[5], a[4], m64}, ~&{m128, x5, a[5], a[6]}, ~&{a[7], x5, m128}, ~&{m128, a[7], nx},
                   ~&{m64, a[6], a[7]}, ~&{m32, a[5], a[6], a[7]}, ~&{m16, a[4], a[5], a[6], a[7]}, ~hven};              // V 4178
endmodule

// The clock gates. row_n = NOT the once-per-row pulse (V 5224 = V 4527). A stage turns over when its clock rises, at the start of the pulse.
module gime_vrow_clocks(input [8:3] t, input hven, row_n, output [8:3] ck);
  wire run = ~hven;                                                      // V 4554
  assign ck[7:3] = ~(t[7:3] & {5{run}} & {5{row_n}});                    // five NAND3
  assign ck[8] = ~(t[8] & row_n);                                        // NAND2: HVEN does not stop it, it turns t[8] on
endmodule
