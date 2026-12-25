// Vertical line counter, first/last line gates and the FF99 lines-per-field decoder (1986 GIME), columns 0-5.
// Gates as read from the die unless marked. All wires named by function; NOTES.md has the coordinates.
//   line[3:0] = four ripple stages (columns 6, 5, 5, 4), line[8:4] = five more (columns 1, 1, 0, 2, 3).
// INFERRED, not traced: h50 = FF98 bit 3 (it selects a 263 or 314 line frame), and a few decode inputs identified by being
// the only bit missing from a full decode (bit 2 of a4, bit 1 of a2, bit 3 of a14, bits of a17 and a15).
module gime_vcount(input [8:0] line, input h50, input [1:0] lpf,   // lpf = FF99 bits 6-5
                   output last_n, first, final_, output [7:0] sel_n);
  wire [3:0] b = line[3:0]; wire [4:0] a = line[8:4];
  // the one-of-a-kind cell in column 4: a full 3-to-8 decoder, eight NAND3 and three inverters
  assign sel_n[0] = ~&{~h50, ~lpf[1], ~lpf[0]};
  assign sel_n[1] = ~&{~h50, ~lpf[1],  lpf[0]};
  assign sel_n[2] = ~&{~h50,  lpf[1], ~lpf[0]};   // row 13298: capped at both ends, NOT CONNECTED
  assign sel_n[3] = ~&{~h50,  lpf[1],  lpf[0]};
  assign sel_n[4] = ~&{ h50, ~lpf[1], ~lpf[0]};
  assign sel_n[5] = ~&{ h50, ~lpf[1],  lpf[0]};
  assign sel_n[6] = ~&{ h50,  lpf[1], ~lpf[0]};   // row 13856: capped at both ends, NOT CONNECTED
  assign sel_n[7] = ~&{ h50,  lpf[1],  lpf[0]};
  // decoded, but the two outputs end at the cell edge. Meant for a fourth picture height (FF99 bits 6-5 = 10, often called "210 lines"): a guess
  wire unused_lpf10_60hz_n = sel_n[2], unused_lpf10_50hz_n = sel_n[6];
  // shared decodes, active low
  wire b0 = ~&{~b[3],~b[2],~b[1],~b[0]}, b3 = ~&{~b[3],~b[2],b[1],b[0]}, b4 = ~&{~b[3],b[2],~b[1],~b[0]};
  wire b7 = ~&{~b[3],b[2],b[1],b[0]}, b8 = ~&{b[3],~b[2],~b[1],~b[0]}, b9 = ~&{b[3],~b[2],~b[1],b[0]}, b14 = ~&{b[3:1],~b[0]};
  wire a1 = ~&{~a[3],~a[2],~a[1],a[0]}, a2 = ~&{~a[3],~a[2],a[1],~a[0]}, a3 = ~&{~a[4],~a[3],~a[2],a[1],a[0]};
  wire a4 = ~&{~a[3],a[2],~a[1],~a[0]}, a14 = ~&{a[3:1],~a[0]}, a15 = ~&a[3:0];
  wire a16 = ~&{a[4],~a[3:0]}, a17 = ~&{a[4],~a[3:1],a[0]};
  // end of frame: line 261 or 312
  assign last_n = ~(h50 ? &{b[3],a[0],a[1],a[4]} : &{b[0],b[2],a[4]});
  // first line of the picture (column 4 NAND6, 10857-11147, output row 10885)
  assign first = ~&{
     ~(~(a2|b9) & ~sel_n[0]), ~(~(a2|b7) & ~sel_n[1]), ~(~(a1|b8) & ~sel_n[3]),
     ~(~(a4|b4) & ~sel_n[4]), ~(~(a4|b0) & ~sel_n[5]), ~(~(a3|b3) & ~sel_n[7]) };
  // line after the picture (column 3, 11614-11836)
  assign final_ = ~&{
     ~(~(a14|b9) & ~sel_n[0]), ~(~(a14|b14) & ~sel_n[1]), ~(~(a15|b9) & ~sel_n[3]),
     ~(~(a16|b4) & ~sel_n[4]), ~(~(a16|b9)  & ~sel_n[5]), ~(~(a17|b4) & ~sel_n[7]) };
endmodule

// The three latches those decodes drive. Each is a cross-coupled pair of AND-OR-INVERT gates opened by one shared strobe g (V 17501).
// g = the picture start pulse of the line (p_start in gime_hcount.v, count 27 or 19), which also clocks the row step:
//   q = NOT(rst | out | g & start)    out = NOT(q | g & stop)
// Written here as one step: prev = the latch before this line, out = after it. Reset leaves all three high.
module gime_vlatch(input prev, rst, g, start, stop, output out);
  assign out = rst | (g & start) | (prev & ~(g & stop));
endmodule

module gime_vlatches(input [8:0] line, input h50, input [1:0] lpf, input rst, g,
                     input border_prev, vsync_prev, wide_prev, output border, vsync, wide);
  wire last_n, first, final_; wire [7:0] sel_n;
  gime_vcount u(line, h50, lpf, last_n, first, final_, sel_n);
  // column 6 9328-9654, output V 18177 -> V 13674 (lower) = V 12408: high outside the picture. Nothing else moves it, so lpf = 10 leaves it as it was.
  gime_vlatch b(border_prev, rst, g, final_, first, border);
  // column 7 10302-10591, output V 17633: high for the last line and lines 0 and 1 (four lines: 0 comes twice, see gime_vstep). Vertical sync by its shape; not followed to the pin.
  gime_vlatch v(vsync_prev, rst, g, ~last_n, ~line[8] & line[1], vsync);
  // column 6 8945-9270, output V 16316: vertical blanking, high from the line before the last until line 5. Its start (V 19451 / 19462):
  wire w60_n = ~&{~h50, line[8], line[2]};                                              // column 5 NAND3, output 10882: lines 260, 261
  wire w50_n = ~&{h50, h50, line[8], line[5], line[4], line[2], line[1], line[0]};      // column 4 NAND8, output 11549: line 311; two inputs tied
  gime_vlatch w(wide_prev, rst, g, ~(w60_n & w50_n), ~line[8] & line[2] & line[0], wide); // column 5 NAND2, output 10635
endmodule

// One line forward. The last line sets the flip-flop column 6 10471 (end_q), which clears the counter through the AND2
// column 6 11980. It stays set for one whole line, so the counter starts late and LINE 0 COMES TWICE: 263 or 314 lines.
// READ since (2026-12-24): both are clocked by NOT the picture start strobe V 17501 (column 6, 11093 -> 11127 and 11233 -> 11196), so they step
// together when the strobe ends, after the three latches have used the old line number.
module gime_vstep(input [8:0] line, input end_q, h50, input [1:0] lpf, output [8:0] line_next, output end_next);
  wire last_n, first, final_; wire [7:0] sel_n;
  gime_vcount u(line, h50, lpf, last_n, first, final_, sel_n);
  assign end_next = ~last_n;
  assign line_next = (end_q | end_next) ? 9'd0 : line + 9'd1;
endmodule
