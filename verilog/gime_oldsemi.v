// 1986 GIME (TCC1014 / VC2645QC): CoCo 1/2 semigraphics blocks, from the die photos. See NOTES.md.
// A block has four quarters. Each colour bit has four wide gates, one per quarter; a gate fires when its quarter is being
// drawn and is lit, and that colour bit is on in the screen byte. Bit 3 works the other way round: it fires when the
// quarter is NOT lit, which gives palette 8.
// Several gates have a spare input tied to the supply (V 17029, V 14790) or doubled; those are left out.
// The four gates of bit 0 also have the text wire as an input. It changes nothing (CoCo 1/2 with A/G off is always text), so it is left out here;
// it is in netlist/colour86.cells.
module gime_oldsemi (
    input  wire coco3,       // from gime_mode
    input  wire ag,          // latch 99, FF22 bit 7
    input  wire [7:0] r,     // screen byte: latches 43, 45, 41, 44, 37, 39, 46, 38 = bits 7-0
    input  wire lower,       // V 17343, the c/d latch beside the row counter: 1 = lower half. See gime_semihalf.v
    input  wire right,       // V 17706 / V 15649: 1 = right half. = text AND NOT HRES2 AND the half-character clock
                             // (NOT crystal/32, delayed a few clocks). Column 3 NAND3, output 19927, gives the inverse, `left`
    output wire [3:0] block  // 1 = this term turns the colour bit on
);
    wire semi  = ~coco3 & ~ag & r[7];   // on the chip these are three separate inputs of every gate below
    wire upper = ~lower;                // column 8 inverter 20997 -> 20962; V 16327, V 16111
    wire left  = ~right;                // V 18352 (column 7 inverter 19117 -> 19079 makes `right` from it). V 15912 is the same wire
    // bit 0 (r4). Upper left, upper right, lower left, lower right
    wire a_ul = ~(semi & upper & left  & r[3] & r[4]);   // column 8 NAND8, output 16394
    wire a_ur = ~(semi & upper & right & r[2] & r[4]);   // column 9 NAND8, output 18170
    wire a_ll = ~(semi & lower & left  & r[1] & r[4]);   // column 7 NAND8, output 16431
    wire a_lr = ~(semi & lower & right & r[0] & r[4]);   // column 8 NAND8, output 17404
    assign block[0] = ~(a_ul & a_ur & a_ll & a_lr);      // column 7 NAND6, output 16188
    // bit 1 (r5)
    wire b_ul = ~(semi & upper & left  & r[3] & r[5]);   // column 8 NAND8, output 20437
    wire b_ur = ~(semi & upper & right & r[2] & r[5]);   // column 8 NAND8, output 20751
    wire b_ll = ~(semi & lower & left  & r[1] & r[5]);   // column 7 NAND8, output 21625
    wire b_lr = ~(semi & lower & right & r[0] & r[5]);   // column 7 NAND8, output 21031
    assign block[1] = ~(b_ul & b_ur & b_ll & b_lr);      // column 7 NAND8, output 20751
    // bit 2 (r6)
    wire c_ul = ~(semi & upper & left  & r[3] & r[6]);   // column 8 NAND8, output 19809
    wire c_ur = ~(semi & upper & right & r[2] & r[6]);   // column 9 NAND8, output 20299
    wire c_ll = ~(semi & lower & left  & r[1] & r[6]);   // column 9 NAND8, output 19741
    wire c_lr = ~(semi & lower & right & r[0] & r[6]);   // column 9 NAND8, output 19286
    assign block[2] = ~(c_ul & c_ur & c_ll & c_lr);      // column 9 NAND8, output 19250
    // bit 3: unlit
    wire d_ul = ~(semi & upper & left  & ~r[3]);         // column 8 NAND6, output 15767 (joins at column 8 row 16115)
    wire d_ur = ~(semi & upper & right & ~r[2]);         // column 8 NAND6, output 18101
    wire d_ll = ~(semi & lower & left  & ~r[1]);         // column 9 NAND7, output 20055
    wire d_lr = ~(semi & lower & right & ~r[0]);         // column 8 NAND6, output 17123
    assign block[3] = ~(d_ul & d_ur & d_ll & d_lr);      // column 9 NAND5, output 18761
endmodule
