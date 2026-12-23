// GIME (1986): register bits that are stored on the chip but whose outputs go nowhere. Read from the die photos, see NOTES.md.
// Other unused logic carries the same unused_ prefix where it belongs: unused_b1x, unused_f1x, unused_b2x, unused_f2x in gime_textcolor.v and
// unused_lpf10_60hz_n, unused_lpf10_50hz_n in gime_vcount.v. More may turn up: not all of the chip has been read.
// The write enables are true sense here; the strobes' own polarity is left out.
module gime_unused(
  input  wire [7:0] d,          // processor data bus
  input  wire       wr_ff99,
  input  wire       wr_ff22,    // only while FF23 bit 2 is 1, as for the rest of the FF22 copy
  output reg        unused_ff99_d7,   // latch 36, D row 14585; output rows 14306 and 14377 both end at the cell
  output reg        unused_ff22_d2    // latch 97, no wire on either output. In a CoCo this bit is the RAM size input of the PIA
);
  always @* if (wr_ff99) unused_ff99_d7 = d[7];
  always @* if (wr_ff22) unused_ff22_d2 = d[2];
endmodule
