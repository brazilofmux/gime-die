// The memory mapper's output: six two-way selectors, one per address bit A13-A18. 1986 GIME.
// READ:     the right-hand memory array's six outputs, each to its own selector and on to its RAM address selector;
//           the shared select wire (V 9123 / V 14950) and its gate, column 15 NAND2 20981; one input of that gate is
//           latch 113 = D6 of the register whose D7 is COCO, so that register is FF90 and D6 is the documented mapper enable;
//           the values used with the mapper off: A13-A15 = the processor's own pins; A16-A18 = three gates (off16-off18).
// INFERRED: the sense of the select and of the array's outputs. NOT READ: ena2's meaning, what drives off16-off18,
//           the array's address side (A13-A15 and the task bit).
module gime_mmu(
    input  wire         mmuen,   // FF90 D6, latch 113
    input  wire         ena2,    // column 16 NAND2 20975 (inputs 20940, 21010)
    input  wire [5:0]   d,       // the array's outputs, D0-D5
    input  wire [15:13] cpu,     // from the pins
    input  wire         off16,   // V 14790 = NOT V 14632
    input  wire         off17,   // V 9605, column 14 NAND2 11493
    input  wire         off18,   // V 16111, column 8 eight-input NAND 20717
    output wire [18:13] a);      // to gime_zmux.v
    wire sel = ~(mmuen & ena2);
    assign a = sel ? {off18, off17, off16, cpu} : d;
endmodule
