// GIME (1986) RGB output, from the palette memory to the R, G and B pads.
// Traced on the die photos; see NOTES.md "PALETTE TO THE RGB PINS".
//
// Each of the six palette bits has its own flip-flop, inverter, two-way selector and strong driver.
// All six follow the documented order: D5..D0 = R1 G1 B1 R0 G0 B0.
//
// NOT read, so not claimed here:
//  - the number of inversions on the way (written here as none),
//  - where the select wire comes from (V 13434),
//  - the selectors' other inputs. They come from the side where the border register FF9A sits,
//    so border colour is the likely use. Named "other" until followed.
module gime_rgbout(
  input        clk,        // V 13180 / V 13341, driven from column 10 7434
  input        rst,        // column 9 rows 6091, 6892, 7452
  input        sel_other,  // V 13434, shared by the selectors
  input  [5:0] pal,        // palette memory outputs, D5..D0
  input  [5:0] other,      // the selectors' left inputs
  output [1:0] r, g, b,    // to the pads. Bit 1 drives two of the pad's three inputs, bit 0 drives one
  output       all_same    // six-input NAND, column 10 7697 -> V 13741, to the composite logic
);
  reg [5:0] q;             // D0 c9 6734, D1 c9 5932, D2 c9 7293, D3 c9 8650, D4 c9 8058, D5 c11 6763
  always @(posedge clk or posedge rst) if (rst) q <= 6'd0; else q <= pal;
  wire [5:0] v = sel_other ? other : q;
                           // selectors: D0 c10 6508, D1 c10 6311, D2 c10 7221, D3 c10 6975, D4 c10 6764, D5 c12 9030
  assign r = {v[5], v[2]};
  assign g = {v[4], v[1]};
  assign b = {v[3], v[0]};
  assign all_same = ~&v;   // detects one of the two extremes, all ones or all zeros (polarity not read)
endmodule
