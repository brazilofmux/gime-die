// First and end line of the picture on the 1987 GIME: columns 20-25, y 15360-17520. Same gates as the 1986's gime_vcount.v.
// Followed wire by wire: all twelve NOR2s, all twelve NAND2s, both NAND6s, the six setting wires, and from the decodes a2, a3, a4, a14, a15, a17,
// b0, b3, b4, b7, b9, b14 to their NOR2s. b8 leaves on row 16602 -> V 9868 -> 15591.
// a16's wire to its second NOR2 (22 15082) goes 16184 -> V 9054, a hidden sidestep under row 15312, V 9038 -> 15103.
// The bits each decode takes are READ ON THIS DIE, every input pin of all fifteen decodes, back to the counter's flip-flops. They are the same
// numbers as on the 1986. Each counter stage has an inverter that makes the true output from the inverse one. h50 = FF98 bit 3 as on the 1986.
module gime87_vcount(input [8:0] line, input h50, input [1:0] lpf, output first, end_, output [7:0] sel_n);
  wire [3:0] b = line[3:0];                          // flip-flops 16 15986, 18 16180, 18 15552, 18 14924
  wire [4:0] a = line[8:4];                          // flip-flops 19 16180, 22 15308, 23 14820, 25 15220, 21 15744
  assign sel_n = ~(8'd1 << {h50, lpf});              // 3-to-8 decoder 20 15676; outputs 2 and 6 (rows 16428, 15870) end at the cell
  wire s0 = ~sel_n[0];                               // 16638 -> inverter 19 15080 -> 15731 -> 15346 -> 15555
  wire s1 = ~sel_n[1];                               // 16568 -> inverter 21 15454 -> V 8370 -> 17127
  wire s3 = ~sel_n[3];                               // 16290 -> inverter 21 15640 -> 15591 -> 16078 -> 15799
  wire s4 = ~sel_n[4];                               // 16115 -> inverter 21 15570 -> V 8233 -> 16463 -> 16707
  wire s5 = ~sel_n[5];                               // 16046 -> inverter 20 16964 -> 16220 -> V 9248
  wire s7 = ~sel_n[7];                               // 15836 -> inverter 20 15394 -> V 7435
  // decodes, active low: high part of the line number
  wire a1  = ~&{~a[3], ~a[2], ~a[1],  a[0]};         // 22 14452
  wire a2  = ~&{~a[3], ~a[2],  a[1], ~a[0]};         // 24 15360
  wire a3  = ~&{~a[4], ~a[3], ~a[2], a[1], a[0]};    // 22 16616
  wire a4  = ~&{~a[3],  a[2], ~a[1], ~a[0]};         // 22 14870
  wire a14 = ~&{ a[3],  a[2],  a[1], ~a[0]};         // 23 15780
  wire a15 = ~&{ a[3],  a[2],  a[1],  a[0]};         // 23 15324
  wire a16 = ~&{ a[4], ~a[3], ~a[2], ~a[1], ~a[0]};  // 22 16152
  wire a17 = ~&{ a[4], ~a[3], ~a[2], ~a[1],  a[0]};  // 22 15814
  // low part
  wire b0  = ~&{~b[3], ~b[2], ~b[1], ~b[0]};         // 24 16406
  wire b3  = ~&{~b[3], ~b[2],  b[1],  b[0]};         // 20 17034
  wire b4  = ~&{~b[3],  b[2], ~b[1], ~b[0]};         // 21 16372
  wire b7  = ~&{~b[3],  b[2],  b[1],  b[0]};         // 22 17350
  wire b8  = ~&{ b[3], ~b[2], ~b[1], ~b[0]};         // 24 16582
  wire b9  = ~&{ b[3], ~b[2], ~b[1],  b[0]};         // 24 17034
  wire b14 = ~&{ b[3],  b[2],  b[1], ~b[0]};         // 24 16232
  // NAND6 22 16816, output 17057: picture on
  assign first = ~&{
     ~(~(a2 | b9) & s0),                             // 24 15990, 24 15536 -> 16847
     ~(~(a2 | b7) & s1),                             // 22 17210, 22 17070 -> 16917
     ~(~(a1 | b8) & s3),                             // 23 15536, 23 15954 -> 16882
     ~(~(a4 | b4) & s4),                             // 22 16372, 22 16478 -> 16952
     ~(~(a4 | b0) & s5),                             // 23 16094, 23 16198 -> 16987
     ~(~(a3 | b3) & s7) };                           // 20 16862, 20 16758 -> 17022
  // NAND6 25 16024, output 16043: picture off
  assign end_ = ~&{
     ~(~(a14 | b9)  & s0),                           // 25 16408, 25 16268 -> 16253
     ~(~(a14 | b14) & s1),                           // 24 15884, 24 16094 -> 16183
     ~(~(a15 | b9)  & s3),                           // 24 15676, 24 15780 -> 16218
     ~(~(a16 | b4)  & s4),                           // 22 15082, 24 16942 -> 16148
     ~(~(a16 | b9)  & s5),                           // 23 16336, 23 16476 -> 16113
     ~(~(a17 | b4)  & s7) };                         // 21 15362, 22 16024 -> 16078
endmodule
