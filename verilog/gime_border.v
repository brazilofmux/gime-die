// GIME (1986) border colour, blanking and the picture/border switch.
// Traced on the die photos; see NOTES.md "BORDER COLOUR AND BLANKING".
//
// Read: the six NOR3 gates, the switch NOR2, the two blanking wires and their OR, the register latches,
// the CoCo 3 / CoCo 1-2 selectors, and the gates behind the old blue and green colours.
// The old red wire: read 2026-12-25, five gates in columns 7 and 8 (NOTES "THE OLD RED DRIVER IS FOUND ON THE 1986"). Luc Dion's photos of a 1986
//   and a 1987 show the text border green or orange by CSS when GM2 = 1 and GM1 = 0, and black when both are 1, as these gates say.
// The selectors: select = NOT COCO on the pin beside the FF9A latch, which passes at select 1 (tools/muxsim86.py). The old-colour gates
//   are written with the active-low outputs they have; the rest is written so that the register bits come out true.

// Border colour in CoCo 1/2 mode, active low, from the chip's FF22 copy. Blue and red use one wire for both bits.
module gime_oldborder(input ag, gm2, gm1, css, output blue_n, green_lo_n, green_hi_n, red_n);
  wire v9681 = ~(~ag | ~css);                             // column 14 NOR2 4434 (4471, 4507)
  assign blue_n = ~v9681;                                 // column 13 inverter 4753 -> 4718 = V 11006
  wire lo = ~(~ag & gm2 & ~gm1);                          // column 14 NAND3 5692 (5728, 5762, 5798)
  assign green_lo_n = ~(~(~ag & lo));                     // column 14 NAND2 5623, inverter 5731 -> 5695 = V 10818
  wire hi = ~(~ag & ~css & gm2 & ~gm1);                   // column 14 NAND4 (4680, 4715, 4748, 4785)
  assign green_hi_n = ~(~(~ag & hi));                     // column 14 NAND2 4577, inverter 12 5071 -> 5107 = V 12053
  wire r1 = ~(ag & css);                                  // column 7 NAND2 19846 (19812, 19882)
  wire r2 = ~(css & ~gm1 & gm2 & ~ag);                    // column 8 NAND4 19635 (19496, 19531, 19566, 19600)
  assign red_n = ~(~(r1 & r2));                           // column 8 NAND2 19743 (19775, 19706), inverter 19462 -> 19426 = V 16300 = V 13228
endmodule

module gime_border(
  input  [5:0] ff9a,                                      // latches column 12: D0 6510, D1 7076, D2 14018, D3 6162, D4 6824, D5 14255
  input        coco,                                      // FF90 D7, by V 9683 (one select for all six)
  input        ag, gm2, gm1, css,
  input        hblank,                                    // V 6186: on from count 109 to 16
  input        vblank,                                    // V 16316 = V 12695: the 8 lines around field sync (line 0 comes twice)
  input        hborder, vborder,                          // V 11469 = V 11482, and V 18177 = V 13674 = V 12408
  output [5:0] colour,                                    // to the RGB selectors
  output       inside,                                    // their select, V 12164 = V 13434
  output       blank                                      // V 12754, to the composite logic
);
  wire bn, gln, ghn, rn;
  gime_oldborder o(ag, gm2, gm1, css, bn, gln, ghn, rn);
  //             D5 R high  D4 G high  D3 B high  D2 R low   D1 G low   D0 B low
  wire [5:0] old_n = {rn, ghn, bn, rn, gln, bn};
  wire [5:0] sel_n = coco ? old_n : ~ff9a;                // column 12 13448, column 11 5702, column 12 4654, 13694, 5037, 3291
  assign colour = ~(sel_n | {6{hblank}} | {6{vblank}});   // NOR3: column 12 8840, column 11 5549, 5017, 7917, column 10 6146, column 11 4842
  assign inside = ~(hborder | vborder);                   // column 12 NOR2 9225
  assign blank = hblank | vblank;                         // column 11 OR2 7426
endmodule
