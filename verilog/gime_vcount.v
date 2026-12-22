// Vertical line counter, first/last line gates and the FF99 lines-per-field decoder (1986 GIME), columns 0-5.
// Gates as read from the die unless marked. All wires named by function; NOTES.md has the coordinates.
//   line[3:0] = four ripple stages (columns 6, 5, 5, 4), line[8:4] = five more (columns 1, 1, 0, 2, 3).
// INFERRED, not traced: h50 = FF98 bit 3 (it selects a 262 or 313 line frame), and a few decode inputs identified by being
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
  // shared decodes, active low
  wire b0 = ~&{~b[3],~b[2],~b[1],~b[0]}, b3 = ~&{~b[3],~b[2],b[1],b[0]}, b4 = ~&{~b[3],b[2],~b[1],~b[0]};
  wire b7 = ~&{~b[3],b[2],b[1],b[0]}, b8 = ~&{b[3],~b[2],~b[1],~b[0]}, b9 = ~&{b[3],~b[2],~b[1],b[0]}, b14 = ~&{b[3:1],~b[0]};
  wire a1 = ~&{~a[3],~a[2],~a[1],a[0]}, a2 = ~&{~a[3],~a[2],a[1],~a[0]}, a3 = ~&{~a[4],~a[3],~a[2],a[1],a[0]};
  wire a4 = ~&{~a[3],a[2],~a[1],~a[0]}, a14 = ~&{a[3:1],~a[0]}, a15 = ~&a[3:0];
  wire a16 = ~&{a[4],~a[3:0]}, a17 = ~&{a[4],~a[3:1],a[0]};
  // end of frame: line 261 or 312
  assign last_n = ~(h50 ? &{b[3],a[0],a[1],a[4]} : &{b[0],b[2],a[4]});
  // first line of the picture (column 4, 10857-11147); also fires at the end of the frame
  assign first = ~&{ last_n,
     ~(~(a2|b9) & ~sel_n[0]), ~(~(a2|b7) & ~sel_n[1]), ~(~(a1|b8) & ~sel_n[3]),
     ~(~(a4|b4) & ~sel_n[4]), ~(~(a4|b0) & ~sel_n[5]), ~(~(a3|b3) & ~sel_n[7]) };
  // line after the picture (column 3, 11614-11836)
  assign final_ = ~&{
     ~(~(a14|b9) & ~sel_n[0]), ~(~(a14|b14) & ~sel_n[1]), ~(~(a15|b9) & ~sel_n[3]),
     ~(~(a16|b4) & ~sel_n[4]), ~(~(a16|b9)  & ~sel_n[5]), ~(~(a17|b4) & ~sel_n[7]) };
endmodule
