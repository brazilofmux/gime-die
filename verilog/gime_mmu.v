// The memory mapper: which of the 16 MMU registers is used, and the six selectors for A13-A18. 1986 GIME.
//
// gime_mmu_addr: four two-way selectors pick the register number (array address wires V 19581, 19737, 19638, 19609).
// READ:     one shared select wire (V 10729 / 13792 / 13789 / 14869); normal side = processor A13, A14, A15 (from the pads)
//           and the output of latch 80, a D0 latch, for the top bit; other side = V 13196, V 8872, A2 (from its pad), A3 (from its pad).
// INFERRED: V 8872 = A1 (it is Z0's low processor input) and V 13196 = A0 (what remains). OPEN: the tracer follows V 13196
//           back to the pad labelled A1, which disagrees. Latch 80 = the task bit FF91 D0 (by data bit and use).
//           The sense of the select, and what drives it.
module gime_mmu_addr(
    input  wire         regsel,  // 1 = the processor addresses the registers themselves (FFA0-FFAF)
    input  wire         tr,      // FF91 D0, latch 80
    input  wire [15:13] cpu,
    input  wire [3:0]   a,       // processor A0-A3
    output wire [3:0]   r);      // register number
    assign r = regsel ? a : {tr, cpu};
endmodule

// gime_mmu: the array's six outputs to address bits A13-A18.
// READ:     the right-hand memory array's outputs, each to its own selector and on to its RAM address selector;
//           the shared select wire (V 9123 / V 14950) and its gate, column 15 NAND2 20981; one input of that gate is
//           latch 113 = D6 of the register whose D7 is COCO, so that register is FF90 and D6 is the documented mapper enable;
//           mapper off: A13-A15 = the processor's own pins, A16 and A17 = wires tied to the supply rail, a constant 1.
// INFERRED: A18 = 1 as well (V 16111 reaches only inputs, no driver; the tie itself is not found);
//           the sense of the select and of the array's outputs. NOT READ: ena2's meaning.
module gime_mmu(
    input  wire         mmuen,   // FF90 D6, latch 113
    input  wire         ena2,    // column 16 NAND2 20975 (inputs 20940, 21010)
    input  wire [5:0]   d,       // the array's outputs, D0-D5
    input  wire [15:13] cpu,     // from the pins
    output wire [18:13] a);      // to gime_zmux.v
    wire sel = ~(mmuen & ena2);
    assign a = sel ? {3'b111, cpu} : d;
endmodule
