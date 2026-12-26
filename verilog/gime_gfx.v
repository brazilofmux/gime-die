// 1986 GIME (TCC1014 / VC2645QC): the graphics pixel register and its colour terms, transcribed from the die photos. See NOTES.md.
// Positions are metal-photo column and row. The data bit names d[7:0] come from the pattern of the 24 load connections
// (only one naming fits all three pixel sizes; gime87_gfx.v is the 1987's version); the eight wires come from
// the byte switches in gime_fetch.v (gime_bytesel), which confirms the naming for all eight.

// Next state of the 8-bit register. q[0] is the pixel's low bit. It shifts down by 1, 2 or 4.
module gime_gfxnext (
    input  wire [7:0] q,
    input  wire [7:0] d,       // screen byte, d[7] = leftmost pixel
    input  wire cres1,         // from gime_mode
    input  wire attr_en,       // from gime_mode; in graphics this is CRES0
    input  wire shift,         // 1 = shift, 0 = load. H 8988, V 13184: column 8 inverter 9062 behind the load signal
    input  wire fill,          // V 16344, enters q[7] behind the byte; not named
    output wire [7:0] next
);
    // pixel size, one line each
    wire two    = ~(cres1 | attr_en);        // column 11 NOR2, output 8948
    wire four   = ~(cres1 | ~attr_en);       // column 11 NOR2, output 8423
    wire sixteen = ~(attr_en | ~cres1);      // column 11 NOR2, output 9435; inverter 9542 -> 9507

    // the two selects of every 4-to-1 selector
    wire s1 = shift | attr_en;               // column 11 OR2, output 8808
    wire s2 = shift | cres1;                 // column 12 OR2, output 8700

    // shifted value: NAND2s into a NAND3 or NAND2 per bit
    wire [7:0] sh;
    assign sh[0] = ~(~(sixteen & q[4]) & ~(four & q[2]) & ~(two & q[1]));  // column 10 NAND3, output 11638
    assign sh[1] = ~(~(sixteen & q[5]) & ~(four & q[3]) & ~(two & q[2]));  // column 10 NAND3, output 11358
    assign sh[2] = ~(~(sixteen & q[6]) & ~(four & q[4]) & ~(two & q[3]));  // column 9 NAND3, output 12584
    assign sh[3] = ~(~(sixteen & q[7]) & ~(four & q[5]) & ~(two & q[4]));  // column 9 NAND3, output 11290
    assign sh[4] = ~(~(four & q[6]) & ~(two & q[5]));                      // column 11 NAND2, output 7344
    assign sh[5] = ~(~(four & q[7]) & ~(two & q[6]));                      // column 10 NAND2, output 8221; its q[6] gate is column 11, output 8322
    assign sh[6] = two & q[7];                                             // column 10 AND2, output 10485
    assign sh[7] = fill;

    // Selector inputs by row: +350 shift, +280 load for 16 colours, +245 for 4, +210 for 2.
    //                 16 colours                     4 colours                      2 colours
    wire [7:0] by4 = {d[3], d[2], d[1], d[0], d[7], d[6], d[5], d[4]};
    wire [7:0] by2 = {d[1], d[0], d[3], d[2], d[5], d[4], d[7], d[6]};
    wire [7:0] by1 = {d[0], d[1], d[2], d[3], d[4], d[5], d[6], d[7]};
    assign next = s2 ? (s1 ? sh : by4) : (s1 ? by2 : by1);
endmodule

// The register itself. Flip-flop outputs: q[0] column 11 row 11985, q[1] column 11 9788, q[2] column 11 10347,
// q[3] column 11 11080, q[4] column 10 9161, q[5] column 10 9717, q[6] column 10 9893, q[7] column 9 11150.
module gime_gfxshift (
    input  wire clk,           // V 13364/13572 pair, column 10 8637 and 8427, from row 8602 = V 13804, the dot clock
    input  wire clear_n,       // V 13633, one clear for all eight: NOR2 column 8 12309 of NOT graphics (column 8 14929) and reset, so 0 all the time outside the graphics modes
    input  wire [7:0] d,
    input  wire cres1, attr_en, shift, fill,
    output reg  [7:0] q
);
    wire [7:0] next;
    gime_gfxnext n (.q(q), .d(d), .cres1(cres1), .attr_en(attr_en), .shift(shift), .fill(fill), .next(next));
    always @(posedge clk or negedge clear_n) if (!clear_n) q <= 0; else q <= next;
endmodule

// The graphics terms of the four colour bits, active low; they go to the other*_n inputs of gime_textcolor.
module gime_gfxcolor (
    input  wire [3:0] q,
    input  wire graphics, coco3, cres1, attr_en,   // all from gime_mode
    output wire       gfx0_n,
    output wire [1:0] gfx1_n,
    output wire       gfx2_n,
    output wire       gfx3_n
);
    assign gfx0_n    = ~(graphics & q[0]);                       // column 5 NAND2, output 18700
    assign gfx1_n[0] = ~(q[1] & attr_en & graphics & coco3);     // column 2 NAND4, output 19023
    assign gfx1_n[1] = ~(q[1] & cres1   & graphics & coco3);     // column 2 NAND4, output 19375
    assign gfx2_n    = ~(q[2] & cres1   & graphics & coco3);     // column 8 NAND4, output 18589
    assign gfx3_n    = ~(q[3] & cres1   & graphics & coco3);     // column 8 NAND4, output 16707
endmodule
