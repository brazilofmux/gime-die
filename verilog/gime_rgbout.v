// GIME (1986) RGB output, from the palette memory to the R, G and B pads.
// Traced on the die photos; see NOTES.md "PALETTE TO THE RGB PINS".
//
// Each of the six palette bits has its own flip-flop, inverter, two-way selector and strong driver.
// All six follow the documented order: D5..D0 = R1 G1 B1 R0 G0 B0.
//
// Cell by cell since 2026-12-25: netlist/rgb86.v ("FIFTEENTH BLOCK" in NOTES.md). The selectors pass the palette bit when `inside` is high;
// the last gate before each pad is one inverter, and the pad's own transistors are not in the netlist (written here as no inversion).
// The other input is the border colour, black during blanking, and the select says "inside the picture":
// both come from gime_border.v.
module gime_rgbout(
  input        clk,        // the dot clock V 13804: buffer column 10 7554 makes two phases of it, V 13180 (row 7625, first half open while the clock is low) and V 14882 (second half)
  input        rst,        // chip reset V 15637: column 9 rows 6091, 6892, 7452, 8255, 8813, column 11 row 6924
  input        inside,     // V 13434, shared by the selectors: gime_border.v
  input  [5:0] pal,        // palette memory outputs, D5..D0
  input  [5:0] border,     // the selectors' left inputs: gime_border.v
  output [1:0] r, g, b,    // to the pads. Bit 1 drives two of the pad's three inputs, bit 0 drives one
  output       all_same    // six-input NAND, column 10 7697 -> V 13741, to the composite logic
);
  reg [5:0] q;             // D0 c9 6734, D1 c9 5932, D2 c9 7293, D3 c9 8650, D4 c9 8058, D5 c11 6763
  always @(posedge clk or posedge rst) if (rst) q <= 6'd0; else q <= pal;
  wire [5:0] v = inside ? q : border;
                           // selectors: D0 c10 6508, D1 c10 6311, D2 c10 7221, D3 c10 6975, D4 c10 6764, D5 c12 9030
  assign r = {v[5], v[2]};
  assign g = {v[4], v[1]};
  assign b = {v[3], v[0]};
  assign all_same = ~&v;   // detects one of the two extremes, all ones or all zeros (polarity not read)
endmodule
