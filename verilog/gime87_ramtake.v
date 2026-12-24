// 1987 GIME: when the eight latches between RAM and processor (gime87_ramread.v) take a byte. Read from the die; see NOTES.md "WHEN THE CPU'S BYTE IS TAKEN".
module gime87_ramtake (
    input  wire c2, c4, c8, c16,    // crystal / 2, / 4, / 8, / 16
    input  wire late,               // select 7679 of switch 12 7488 (V 19055, V 19050). Also picks WE0 or WE1 (gime87_we.v), so LIKELY address bit A0; wire not followed to the pad here. On the 1986 the same select is A0 (gime_cpurd.v)
    output wire strobe_n            // V 17306 / V 16193 / V 15314: LOW = the eight latches are open
);
    wire slot = ~(~c2 | c16 | ~c8);         // NOR3 13 6918: 6982 = NOT c2, 7016 = c16, 7051 = NOT c8; output 6946 -> V 20056 -> 6422
    wire half = late ? c4 : ~c4;            // switch 12 7488: 7644 = c4, 7540 = NOT c4 (7121); output 7505 -> 7470 -> V 19254 -> 6492
    wire g    = ~(slot & half);             // NAND2 12 6404, output 6456 -> V 19254 (upper piece) -> 3734
    wire a    = ~g;                         // inverter 11 3614 (three fingers), output 3630 -> V 19258 -> 3211
    wire b    = a;                          // two inverters in a row, 11 3192-3362, output 3350 -> V 18548 -> 3805
    assign strobe_n = ~b;                   // inverter 10 3790, output 3875 -> (17309, 3875)
endmodule
