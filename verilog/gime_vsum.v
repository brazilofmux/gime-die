// The video address as it reaches the RAM pins: start-of-row address (A3-A18) plus the horizontal counter FF9F (A1-A7). 1986 GIME.
// READ gate for gate: the sum gates of A3 (column 18) and A4 (columns 13, 14); the half adders of A9, A10, A11, A13, A14 (columns 12-15).
// PARTLY READ: A12, A15 (same cells, not every pin followed).
// READ (2026-12-24): A5-A8. Full adders up to A7 (sum NAND4s: A5 column 19 3240, A6 column 11 13660, A7 column 12 11946), half adder A8 (column 13 15288 / 15322, column 12 15404).
//   (A5's sum is column 17 3767-3908, not column 19.) A5-A8 then pass a switch that replaces them in blanking: see gime_refresh.v.
// READ (2026-12-24): the whole carry chain up to A8. Carry into A3 = 0: a tie cell, column 18 16258. Each full adder gives out NOT carry (cb below),
//   and one inverter turns it round: A3 -> A4 column 11 16315, A4 -> A5 column 11 4167, A5 -> A6 column 16 3317, A7 -> A8 column 12 14566.
// NOT READ, filled in with the same cells: A16-A18.
module vsum_full(input wire x, y, z, output wire s, co);        // column 18 16026-17259
    wire nxy = ~(x & y), nxz = ~(x & z), nyz = ~(y & z);
    assign co = ~(nxy & nxz & nyz);                             // type 163: a NAND4 with two inputs tied, and an inverter for cb
    wire cb = ~co;
    assign s = ~(~(x & y & z) & ~(x & cb) & ~(y & cb) & ~(z & cb));   // type 204, a NAND4
endmodule
module vsum_half(input wire a, c, output wire s, co);           // e.g. A10: column 12 18023-18105, column 13 18380-18601
    assign co = a & c;                                          // types 260 / 266
    assign s  = ~(~(a | c) | co);                               // two NOR2 (types 306 / 268)
endmodule
module gime_vsum(input wire [18:3] start, input wire [7:1] x, output wire [18:1] a);
    wire [19:3] c;
    assign c[3] = 1'b0, a[2:1] = x[2:1];                        // the tie cell; A1, A2 come straight from two flip-flops
    genvar i;
    generate
        for (i = 3; i < 8;  i = i + 1) begin : lo vsum_full f(start[i], x[i], c[i], a[i], c[i+1]); end
        for (i = 8; i < 19; i = i + 1) begin : hi vsum_half h(start[i], c[i], a[i], c[i+1]); end
    endgenerate
endmodule
