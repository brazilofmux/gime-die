// 1986 GIME (TCC1014 / VC2645QC): end of the text pixel path, transcribed from the die photos. See NOTES.md.
// Positions are metal-photo column and row. blink_on is named from how it is used.
// attr_en was called en_c for a while, when it was thought to come from the clock divider. That was a misread cell:
// it is the attribute enable, FF99 bit 0 in CoCo 3 mode. See gime_mode.v.
module gime_textpixel (
    input  wire row3,       // row counter bit 3: 1 on text rows 8-15
    input  wire reset_n,    // regional reset, column 8 row 12448
    input  wire pixel,      // last stage of the pixel shift register, column 7 row 11022
    input  wire underline,  // from gime_rowdecode
    input  wire attr6,      // latch 16: attribute bit 6, underline enable
    input  wire attr7,      // latch 7, V 21844: attribute bit 7, blink
    input  wire attr_en,    // V 20511 = V 22541, from gime_mode (column 13 buffer, output 10762)
    input  wire blink_on,   // V 20907, from a buffered flip-flop in column 5 (rows 13390-13835)
    output wire shift_clr_n,// column 8 NOR2, output 11820: clears the pixel shift register when low
    output wire fg          // column 4 NAND5, output 17062: 1 = foreground: it reaches the colour gates through a true XOR, where 1 picks the attribute's foreground bits
);
    assign shift_clr_n = ~(row3 | ~reset_n);

    wire attr_off = ~attr_en;                                     // column 6 inverter, input 15805, output 15908; V 20395

    wire p1 = ~(~attr7 & pixel & attr_en);                       // column 3 NAND3, output 16890
    wire p2 = ~( attr7 & pixel & attr_en & blink_on);         // column 4 NAND4, output 15877
    wire p3 = ~(pixel & attr_off);                            // column 4 NAND2, output 17133
    wire u1 = ~(~attr7 & attr6 & underline & attr_en);           // column 3 NAND4, output 16469
    wire u2 = ~( attr7 & attr6 & underline & attr_en & blink_on); // column 4 NAND5, output 16293
    assign fg = ~(p1 & p2 & p3 & u1 & u2);
endmodule
