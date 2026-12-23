// What the 1987 GIME's border signal switches, and the CoCo 1/2 border colours. Read from the die
// (NOTES: "THE BORDER SIGNAL SWITCHES THE SIX COLOUR BITS" and "THE OLD RED DRIVER IS FOUND").

// Border colour in CoCo 1/2 mode, from the chip's FF22 copy.
module gime87_oldborder (input ag, gm2, gm1, css, output red, green_hi, green_lo, blue);
    wire nag = ~ag, ncss = ~css, ngm1 = ~gm1;        // latch outputs: 27 14104, 29 13372, 26 13860; GM2 = inverter 4 11616 of 26 13336
    assign blue = ~(nag | ncss);                     // NOR2 5 10422
    wire hi = ~&{nag, ncss, gm2, ngm1};              // NAND4 4 10908
    assign green_hi = ~&{nag, hi};                   // NAND2 5 10526
    wire lo = ~&{nag, gm2, ngm1};                    // NAND3 4 10770
    assign green_lo = ~&{nag, lo};                   // NAND2 5 10630
    wire css2 = ~ncss;                               // inverter 5 10770
    wire ag2 = ~nag;                                 // inverter 4 11092
    wire r1 = ~&{css2, ag2};                         // NAND2 5 10840
    wire r2 = ~&{nag, gm2, ngm1, css2};              // NAND4 5 10942
    assign red = ~&{r1, r2};                         // NAND2 5 11118, both red bits
endmodule

// One four-way selector per colour bit; two of its four inputs are tied together and carry the palette.
// Bit order is FF9A's: [5:0] = R1 G1 B1 R0 G0 B0.
// border = OR2 column 8 11396, high outside the picture in any direction.
// coco = FF90 D7, followed from its latch 27 13686 to the select pins (NOTES: "S1 IS THE COCO MODE BIT").
// blank = OR2 column 7 10420 (gime87_blank.v), a third wire shared by the six cells. (First taken for a clock: wrong.)
// That it forces black is BY USE: the upper half of the cell, and whether the output is inverted, are not simulated.
module gime87_border (input border, coco, blank, input [5:0] palette, ff9a, input ag, gm2, gm1, css, output [5:0] rgb);
    wire r, gh, gl, b;
    gime87_oldborder o (ag, gm2, gm1, css, r, gh, gl, b);
    assign rgb = blank ? 6'h00 : !border ? palette : coco ? {r, gh, b, r, gl, b} : ff9a;
endmodule
