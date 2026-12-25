// GIME (1986) composite video: hue, colour burst and level code.
// Traced on the die photos; see NOTES.md "COMPOSITE VIDEO READ".
//
// NOT read, so not claimed here:
//  - the voltages. Weights c : a : b = 4 : 2 : 1 are INFERRED: they give sync 2 steps below
//    black, white 5 above and a burst of +-1, which at 20 IRE a step is the NTSC standard
//    (-40, +100, +-20). The pad's three inputs drive equal switches; on the 1987
//    three unequal resistors behind them make the weights (NOTES.md "THE ANALOG PADS ARE READ"), not looked at on the 1986.
//    Luc Dion measured 3.9 : 2.2 : 1 (1986) and 3.5 : 2.3 : 1 (1987). Earlier, provisional: 0, 1.0, 2.7, 5.0 for
//    palette 0, 16, 32, 48 and sync at -2.5 (1986, after the board's amplifier): a fair fit,
//  - whether the burst cell inverts. It is written so that FF98 D5 = 0 puts the burst on hue 3. A 1986 on a TV shows this (photo by Luc Dion,
//    gime-measurements section 11, CC BY 4.0; check_video86.py), and BASIC leaves the bit at 0. On the 1987 the gates themselves say so,
//  - where the two blanking wires come from. The burst window is in gime_hline.v (gime_burst).

// The colour clock runs down eight latches, open on alternate halves of the crystal clock.
// "half" stands for one half of a crystal period (1/16 of a colour cycle, 22.5 degrees).
module gime_phases(
  input        half,
  input        rst,       // V 13135
  input        t,         // V 12662, the clock divider's CK/8 output, 3.58 MHz
  output reg [7:0] line   // 0 = c11 6025, 1 = c11 4350, 2 = c11 3831, 3 = c10 5265,
);                        // 4 = c10 5582, 5 = c10 3235, 6 = c9 3161,  7 = c9 3558
  always @(posedge half or posedge rst)
    if (rst) line <= 8'd0; else line <= {line[6:0], t};
endmodule

module gime_composite(                          // with the phase line; the gates alone are gime_composite_gates below
  input        half, rst, t,
  input  [5:0] pal,       // final colour after the palette/border selector, D5..D0
  input        mono,      // FF98 D4 (MOCH), latch 90
  input        bpi,       // FF98 D5 (burst phase invert), latch 89
  input        burst_win, // V 9933, from gime_burst
  input        blank,     // V 12754
  input        csync,     // V 13214
  output       a, b, c
);
  wire [7:0] line;
  gime_phases ph(.half(half), .rst(rst), .t(t), .line(line));
  gime_composite_gates g(.line(line), .pal(pal), .mono(mono), .bpi(bpi), .burst_win(burst_win), .blank(blank), .csync(csync), .a(a), .b(b), .c(c));
endmodule

module gime_composite_gates(input [7:0] line, input [5:0] pal, input mono, bpi, burst_win, blank, csync, output a, b, c);

  wire [3:0] hue = pal[3:0];
  wire i1 = pal[5], i0 = pal[4];

  // One five-input NAND per hue: four hue bits and one phase wire.
  reg chroma;
  always @* case (hue)
    4'd1:  chroma = ~line[2];   // c10 4274
    4'd2:  chroma = ~line[3];   // c9 5582
    4'd3:  chroma = ~line[4];   // c9 6384
    4'd4:  chroma = ~line[5];   // c9 5093
    4'd5:  chroma = ~line[6];   // c9 4151
    4'd6:  chroma = ~line[7];   // c9 4395
    4'd7:  chroma =  line[0];   // c9 5338
    4'd8:  chroma =  line[1];   // c11 5331
    4'd9:  chroma =  line[2];   // c10 4740
    4'd10: chroma =  line[3];   // c10 3659
    4'd11: chroma =  line[4];   // c10 4531
    4'd12: chroma =  line[6];   // c10 4079. line[5] true has no hue: one step is skipped
    4'd13: chroma =  line[7];   // c9 3894
    4'd14: chroma = ~line[0];   // c9 7746
    4'd15: chroma = ~line[1];   // c10 5892
    default: chroma = 1'b0;     // hue 0: decoded by c10 5054 as "no colour"
  endcase

  // No colour for hue 0, for colour 63, and in monochrome. Column 11 7563, V 12281.
  wire grey   = (hue == 4'd0) | (&pal) | mono;
  wire active = ~(csync | blank);              // column 11 8124, V 12100
  wire burst_on = burst_win & ~mono;           // column 13 10980, inverse on V 9794
  wire burst  = ~(line[4] ^ bpi);                 // column 12 5783, V 11648

  assign a = (active & grey & i1 & i0)         // c12 7842
           | (burst & burst_on)                // c13 7383
           | (blank & ~csync & ~burst_on)      // c12 7375
           | (active & grey & ~i1)             // c12 8015
           | (active & ~grey & i1 & ~i0)       // c12 8433
           | (active & ~grey & ~i1 & i0)       // c13 8675
           | (active & ~grey & i1 & i0 & chroma); // c12 8189. All seven meet at c12 7563
  assign b = burst_on
           | (active & grey & i0)              // c14 7867
           | (active & ~grey & i1)             // c13 7874
           | (active & ~grey & ~i1 & ~i0)      // c13 9095
           | (active & grey & i1 & ~i0);       // c14 7696. All five meet at c14 8708
  assign c = (active & grey & i1)              // c13 8360
           | (active & i1 & i0)                // c13 8118
           | (active & ~grey & chroma);        // c13 8852. All three meet at c13 8490
endmodule

// The last step to the pin: one large inverter each, then the pad cell's three inputs.
// Followed on the photos; there is nothing here to prove.
module gime_composite_drv(
  input  a, b, c,
  output pad_top, pad_centre, pad_bottom
);
  assign pad_top    = ~a;   // c8 19186 (type 156)
  assign pad_centre = ~b;   // c0 15208 (type 158)
  assign pad_bottom = ~c;   // c5 13925 (type 120)
endmodule
