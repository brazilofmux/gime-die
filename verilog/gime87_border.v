// What the 1987 GIME's border signal switches. Read from the die (NOTES: "THE BORDER SIGNAL SWITCHES THE SIX COLOUR BITS, 1987").
// One four-way selector per colour bit. Two of its four inputs are tied together and carry the palette.
// Bit order is FF9A's: [5:0] = R1 G1 B1 R0 G0 B0.
// border = OR2 column 8 11396, high outside the picture in any direction.
// By use, not proved from the gates: which way round `old` works, and that it means CoCo 1/2 mode.
// Its latch, column 4 9278 (through the inverter 6 11188), is not tied to a register yet.
module gime87_border (input border, old, input [5:0] palette, ff9a,
                      input old_red, old_green_hi, old_green_lo, old_blue, output [5:0] rgb);
    // red: one wire feeds both bits; blue: the same; green: two separate wires
    wire [5:0] oldc = {old_red, old_green_hi, old_blue, old_red, old_green_lo, old_blue};
    assign rgb = !border ? palette : old ? oldc : ff9a;
endmodule
