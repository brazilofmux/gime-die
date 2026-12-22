// 1986 GIME (TCC1014 / VC2645QC): end of the text pixel path, transcribed from the die photos. See NOTES.md.
// Positions are metal-photo column and row. blink_on is named from how it is used.
// en_c was attr_en and en_e in earlier versions: they are one wire. It is NOT Q of a flip-flop that toggles (simulated)
// (column 0, 13573-14231), clocked from the crystal oscillator through two more. The colour gates use it like "attributes on"; the conflict is open.
module gime_textpixel (
    input  wire row3,       // row counter bit 3: 1 on text rows 8-15
    input  wire reset_n,    // regional reset, column 8 row 12448
    input  wire pixel,      // last stage of the pixel shift register, column 7 row 11022
    input  wire underline,  // from gime_rowdecode
    input  wire attr6,      // latch 16: attribute bit 6, underline enable
    input  wire attr7,      // latch 7, V 21844: attribute bit 7, blink
    input  wire en_c,       // V 20511 = V 22541, from the column 13 inverter, output 10762
    input  wire blink_on,   // V 20907, from a buffered flip-flop in column 5 (rows 13390-13835)
    output wire shift_clr_n,// column 8 NOR2, output 11820: clears the pixel shift register when low
    output wire fg          // column 4 NAND5, output 17062: 1 = foreground (the 1 = foreground sense is inferred)
);
    assign shift_clr_n = ~(row3 | ~reset_n);

    wire not_c = ~en_c;                                       // column 6 inverter, input 15805, output 15908; V 20395

    wire p1 = ~(~attr7 & pixel & en_c);                       // column 3 NAND3, output 16890
    wire p2 = ~( attr7 & pixel & en_c & blink_on);         // column 4 NAND4, output 15877
    wire p3 = ~(pixel & not_c);                            // column 4 NAND2, output 17133
    wire u1 = ~(~attr7 & attr6 & underline & en_c);           // column 3 NAND4, output 16469
    wire u2 = ~( attr7 & attr6 & underline & en_c & blink_on); // column 4 NAND5, output 16293
    assign fg = ~(p1 & p2 & p3 & u1 & u2);
endmodule
