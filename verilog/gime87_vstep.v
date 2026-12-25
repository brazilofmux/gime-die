// End of the frame on the 1987 GIME: last line gate, end-of-frame flip-flop, counter clear, and the lines of field sync. NOTES.md has the coordinates.
// The same circuit as the 1986's (gime_vcount.v, gime_vstep), in columns 16-21. Written as one step of a line.
//   end_q = flip-flop 17 15918, clocked with the counter when the frame strobe falls (its own inverter 17 15768; the counter's is 16 14520).
//   Its inverse and the chip reset make the clear of all nine counter stages (AND2 16 15010). It lasts a whole line, so the
//   counter starts late and LINE 0 COMES TWICE: 263 or 314 lines. The flip-flop itself is cleared by the reset alone.
module gime87_vstep(input [8:0] line, input end_q, h50, output [8:0] line_next, output end_next, sync_start, sync_stop);
  wire [3:0] b = line[3:0]; wire [4:0] a = line[8:4];
  wire h60 = ~h50;                                                       // inverter 16 16616. h50 = Q of latch 19 15256, FF98 D3
  wire e60 = ~&{h60, b[0], b[2], a[4]};                                  // NAND4 17 16546: line 261
  wire e50 = ~&{h50, b[3], a[0], a[1], a[4]};                            // NAND5 20 15464: line 312
  assign end_next = ~&{e60, e50};                                        // NAND2 19 15606 -> D of 17 15918, and the set input of the field sync latch
  assign sync_start = end_next;                                          // 15662 -> V 7480 -> V 7465 -> 17232
  assign sync_stop = ~(~b[1] | a[4]);                                    // NOR2 21 16862 -> 17616: line 2
  wire clr_n = ~end_next;                                                // the flip-flop as it is after this step: the clear acts at once
  assign line_next = (end_q | ~clr_n) ? 9'd0 : line + 9'd1;
endmodule
