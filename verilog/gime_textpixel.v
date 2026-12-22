// 1986 GIME (TCC1014 / VC2645QC): end of the text pixel path, transcribed from the die photos. See NOTES.md.
// Positions are metal-photo column and row. en_*, sel and extra are wires whose meaning is not known yet.
module gime_textpixel (
    input  wire row3,       // row counter bit 3: 1 on text rows 8-15
    input  wire reset_n,    // regional reset, column 8 row 12448
    input  wire pixel,      // last stage of the pixel shift register, column 7 row 11022
    input  wire underline,  // from gime_rowdecode
    input  wire attr6,      // latch 16: attribute bit 6, underline enable
    input  wire sel,        // V 21844
    input  wire en_a,       // V 22541
    input  wire en_b,       // V 20511
    input  wire en_c,       // V 20907
    input  wire extra,      // V 20395
    output wire shift_clr_n,// column 8 NOR2, output 11820: clears the pixel shift register when low
    output wire fg          // column 4 NAND5, output 17062: 1 = foreground (the 1 = foreground sense is inferred)
);
    assign shift_clr_n = ~(row3 | ~reset_n);

    wire p1 = ~(~sel & pixel & en_a);                      // column 3 NAND3, output 16890
    wire p2 = ~( sel & pixel & en_b & en_c);               // column 4 NAND4, output 15877
    wire p3 = ~(pixel & extra);                            // column 4 NAND2, output 17133
    wire u1 = ~(~sel & attr6 & underline & en_a);          // column 3 NAND4, output 16469
    wire u2 = ~( sel & attr6 & underline & en_b & en_c);   // column 4 NAND5, output 16293
    assign fg = ~(p1 & p2 & p3 & u1 & u2);
endmodule
