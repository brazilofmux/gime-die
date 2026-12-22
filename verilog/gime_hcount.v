// Position along the scan line (1986 GIME), columns 13-19. NOTES.md has the coordinates of every gate.
// h = seven divide-by-two stages, each clocked by the inverse output of the one before (so it counts up). One count = 4 pixels of a 320-pixel line.
// x5 = 1 for the wide picture (320 pixels, 40 columns). Its driver has not been found: the name comes from this file and from gime_vrow.v.
// Clock = NOT CK/16, the same wire that switches the RAM address selectors. So one count = 16 crystal clocks.
// NOT READ: what clears the counter, so the length of a full line (about 114 counts) is not proved here.
// p_idle, b_idle: outputs of two set/reset latches, 1 = that window is not open.
module gime_hgates(input [6:0] h, input x5, p_idle, b_idle, output p_start, p_end, b_start, b_end);
  wire c = ~&{p_idle, h[3], ~h[2], h[4], h[1], h[0], ~x5, ~h[6]};          // column 16, output 17237 (V 6302)
  wire d = ~&{p_idle, ~h[3], ~h[2], h[4], h[1], h[0], x5, ~h[6]};          // column 16, output 17588 (V 6331)
  assign p_start = ~&{c, d};                                               // column 17, 18634. Also loads the FF9F counter
  wire a = ~&{x5, ~h[1], h[2], h[5], ~h[3], ~h[4], h[6]};                  // column 16, output 18183 (V 6182)
  wire b = ~&{~x5, h[0], ~h[1], h[2], ~h[5], h[3], h[4], h[6]};            // column 16, output 18495 (V 6609)
  assign p_end = ~(b & (a | ~h[0]));                                       // column 17 OAI21, 18496
  assign b_start = &{~h[6], ~h[2], h[3], ~h[0], h[1], b_idle};             // column 16 NAND6, output 16717 (V 7896)
  assign b_end = &{h[6], h[5], h[3], h[2], h[0]};                          // column 16 NAND5, output 18564 (V 6758)
endmodule

// The picture latch. start reaches it two clocks late (flip-flops column 18 19429, column 17 17322); end is direct. Both act while ck is low.
module gime_hlatch(input ck, start_dly, stop, clear_n, input q_in, qn_in, output q, qn);
  assign q  = ~(qn_in & (ck | ~start_dly));                                // column 17, 17972 (V 5572): 1 = picture
  assign qn = ~((ck | ~stop) & clear_n & q_in);                            // column 17, 17168 (V 6208): 1 = idle
endmodule
