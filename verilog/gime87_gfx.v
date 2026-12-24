// 1987 GIME: the graphics pixel register's next state and its colour terms, transcribed from the die photos. See NOTES.md.
// Same function as the 1986's gime_gfx.v (proved by check_gfx87.py), built mostly from 4-to-1 selectors instead of NAND gates.
// Positions are 1987 metal-photo column and first row; "u" = cell upside down. Data bit names come from the pattern of the load
// connections, as on the 1986. Each wire comes from a two-way switch (select = NAND4 9 7454, see gime87_fetch.v) with two RAM data latches behind it; bit 2 is followed to the
// pad RAMD2, the other seven not yet. See NOTES.md, "1987 SCREEN BYTE WIRES".

module gime87_sel4 (input wire s1, s2, a00, a10, a01, a11, output wire y);   // cell type 56; aXY = input used at s1=X, s2=Y
    assign y = s2 ? (s1 ? a11 : a01) : (s1 ? a10 : a00);
endmodule

module gime87_gfxnext (
    input  wire [7:0] q,
    input  wire [7:0] d,
    input  wire cres1, cres0,
    input  wire shift,         // V 12816 = NOT load, see gime87_load.v
    output wire [7:0] next
);
    wire s1 = shift | cres0;   // column 5 OR2 4488, output 4610
    wire s2 = shift | cres1;   // column 5 OR2 4660, output 4785

    // shifted value: 1, 2 or 4 steps; the fourth input is tied to ground, so CRES = 3 shifts in zeros
    wire [7:0] sh;
    //                    s1     s2     1 step 2 steps 4 steps  CRES=3
    gime87_sel4 h0 (cres0, cres1, q[1],  q[2],  q[4],  1'b0,  sh[0]);  // column 5 3088u
    gime87_sel4 h1 (cres0, cres1, q[2],  q[3],  q[5],  1'b0,  sh[1]);  // column 6 3506
    gime87_sel4 h2 (cres0, cres1, q[3],  q[4],  q[6],  1'b0,  sh[2]);  // column 6 3960u
    gime87_sel4 h3 (cres0, cres1, q[4],  q[5],  q[7],  1'b0,  sh[3]);  // column 6 3090u
    gime87_sel4 h4 (cres0, cres1, q[5],  q[6],  1'b0,  1'b0,  sh[4]);  // column 6 4800
    gime87_sel4 h5 (cres0, cres1, q[6],  q[7],  1'b0,  1'b0,  sh[5]);  // column 6 6858u
    assign sh[6] = ~(~q[7] | cres0 | cres1);                           // column 6 NOR3 6722u
    assign sh[7] = 1'b0;                                               // row 4435, tied to ground by the tap 6 5218

    //                  s1  s2  2 col 4 col 16 col shift
    gime87_sel4 n0 (s1, s2, d[7], d[6], d[4], sh[0], next[0]);         // column 3 3296
    gime87_sel4 n1 (s1, s2, d[6], d[7], d[5], sh[1], next[1]);         // column 4 3924
    gime87_sel4 n2 (s1, s2, d[5], d[4], d[6], sh[2], next[2]);         // column 4 3508u
    gime87_sel4 n3 (s1, s2, d[4], d[5], d[7], sh[3], next[3]);         // column 4 3088
    gime87_sel4 n4 (s1, s2, d[3], d[2], d[0], sh[4], next[4]);         // column 6 5776
    gime87_sel4 n5 (s1, s2, d[2], d[3], d[1], sh[5], next[5]);         // column 5 3542u
    gime87_sel4 n6 (s1, s2, d[1], d[0], d[2], sh[6], next[6]);         // column 5 4800u
    gime87_sel4 n7 (s1, s2, d[0], d[1], d[3], sh[7], next[7]);         // column 6 4380
endmodule

// The CoCo 3 graphics terms of the four colour bits, active low.
module gime87_gfxcolor (
    input  wire [3:0] q,
    input  wire graphics, coco3, cres1, cres0,
    output wire gfx0_n, gfx1_n, gfx2_n, gfx3_n
);
    wire e1 = cres1 & graphics & coco3;      // column 3 6750-6926, NAND3 + inverter: 6845, 6810, 6775; output 6915
    wire e0 = cres0 & graphics & coco3;      // column 2 7346-7522, NAND3 + inverter: 7438, 7473, 7508; output 7368
    assign gfx0_n = ~(graphics & q[0]);      // column 1 NAND2 3614: 3633, 3703; output 3668
    assign gfx1_n = ~((e0 | e1) & q[1]);     // column 3 OAI21 6508: 6600, 6635, 6530; output 6565. Two NAND4s on the 1986
    assign gfx2_n = ~(e1 & q[2]);            // column 3 NAND2 7314: 7403, 7333; output 7369
    assign gfx3_n = ~(e1 & q[3]);            // column 3 NAND2 6650: 6739, 6670; output 6705
endmodule
