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
// rgb = the colour as it leaves the cells, upright. Each strong driver (types 156 and 154) inverts it once on the way to its pad. High bits go to
// the pads' double wire, low bits to the single one.
//
// One border cell, read transistor by transistor from the mean of the six copies and simulated for every input: tools/bordercell87.py.
module gime87_rgbcell (input border, coco, blank, old, ff9a, pal, output out);
    wire m1 = ~(coco ? old : ff9a);                  // rows 49-128
    wire m2 = ~pal;                                  // rows 158-235, the same switch again with palette on both inputs
    wire z  = ~(border ? m1 : m2);                   // rows 265-350
    wire nb = ~blank;                                // rows 485-507
    wire nn = ~(z & nb);                             // rows 434-472
    assign out = ~nn;                                // rows 544-581, leaves on row +575
endmodule

module gime87_border (input border, coco, blank, input [5:0] palette, ff9a, input ag, gm2, gm1, css, output [5:0] rgb);
    wire r, gh, gl, b;
    gime87_oldborder o (ag, gm2, gm1, css, r, gh, gl, b);
    wire [5:0] old = {r, gh, b, r, gl, b};
    // cell, its output wire's first piece, driver:
    gime87_rgbcell c5 (border, coco, blank, old[5], ff9a[5], palette[5], rgb[5]);   // R high: 5 9237,  V 13552, driver 5 5858
    gime87_rgbcell c4 (border, coco, blank, old[4], ff9a[4], palette[4], rgb[4]);   // G high: 5 10004, V 13504, driver 8 3124
    gime87_rgbcell c3 (border, coco, blank, old[3], ff9a[3], palette[3], rgb[3]);   // B high: 7 9406,  V 15342, driver 8 3346
    gime87_rgbcell c2 (border, coco, blank, old[2], ff9a[2], palette[2], rgb[2]);   // R low:  6 10772, V 14776, driver 8 4474
    gime87_rgbcell c1 (border, coco, blank, old[1], ff9a[1], palette[1], rgb[1]);   // G low:  5 8224,  V 13582, driver 7 3100
    gime87_rgbcell c0 (border, coco, blank, old[0], ff9a[0], palette[0], rgb[0]);   // B low:  6 8114,  V 14551, driver 9 7640
endmodule

// One flip-flop per palette bit between the palette and the border cells, as on the 1986 (gime_rgbout.v). Found because the joined chip (gime87_top.v)
// was one dot off without them. READ: six flip-flops side by side, 1 8726, 1 9232, 2 8360, 2 9110, 2 9616, 3 9530, all on the dot clock (V 10027 / V 11268), five
// seen on the reset wire V 10613; palette outputs 9485 and 9625 end on the data pins of 2 9616 and 1 9232. The other four data wires and the outputs are not followed.
module gime87_palreg (input clk, reset_n, input [5:0] d, output reg [5:0] q);
    always @(posedge clk or negedge reset_n) if (!reset_n) q <= 6'd0; else q <= d;
endmodule
