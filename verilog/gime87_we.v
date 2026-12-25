// 1987 GIME: the two write enables of the RAM banks, WE0 and WE1. Read from the die; see NOTES.md "THE WRITE ENABLES WE0 AND WE1".
// s, t and u come from gime87_ramctl.v; check_ramctl87.v proves the clocks. The select is followed to the A0 pad (NOTES.md "THE 1987 BANK SELECT IS A0").
module gime87_we (
    input  wire rw,          // R/W pin, high = read (6317 <- V 19229)
    input  wire c16,         // crystal / 16; its inverse is row 6807 <- V 20967 / V 20966
    input  wire s,           // 6213 = RAS
    input  wire t,           // 6248 = CAS
    input  wire u,           // 6876 <- V 20225 <- 7575 <- V 19241: the processor gets this slot
    input  wire sel,         // V 19050 / 19055, the "late" of gime87_ramtake.v = processor address bit A0
    output wire we0_n,       // pad WE0
    output wire we1_n        // pad WE1
);
    wire g  = ~(~c16 & u);               // NAND2 13 6790, output 6842 -> V 20511 -> 6352
    wire w  = ~((s & t) | rw | g);       // AND-OR-INVERT 12 6200, output 6283 -> V 19605 -> 5934 -> 5899
    wire g0 = ~(w & ~sel);               // NAND2 12 5814, output 5864 (inverter 12 5744 makes NOT sel)
    wire g1 = ~(w &  sel);               // NAND2 12 5916, output 5968
    assign we0_n = g0;                   // driver 11 4114 and the pad invert once each
    assign we1_n = g1;                   // driver 10 3880, the same
endmodule
