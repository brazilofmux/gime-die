// The memory mapper: which of the 16 MMU registers is used, and the six selectors for A13-A18. 1986 GIME.
//
// gime_mmu_addr: four two-way selectors pick the register number (array address wires V 19581, 19737, 19638, 19609).
// READ:     one shared select wire (V 10729 / 13792 / 13789 / 14869); normal side = processor A13, A14, A15 (from the pads)
//           and the output of latch 80, a D0 latch, for the top bit; other side = A0-A3, all four traced from their pads.
//           Latch 80 = FF91 D0 (written by the gate for FF91). The select is high for FFA0-FFAF (NOTES, V 7481 -> inverter column 13 13285), and
//           select 1 passes the pin beside it, A0-A3: read from the cell's transistors (tools/muxsim86.py).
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
//           the shared select wire (V 9123 / V 14950) and its gate, column 15 NAND2 20981. Its inputs:
//           latch 113 = FF90 D6, the documented mapper enable, and column 16 NAND2 20975 of
//           the column 16 latch at 19265 = FF90 D3 (documented: FExx is constant RAM) and "page FE"
//           (column 14 NAND8 16250-16562, A9-A15 and NOT A8 -> V 5413 -> column 18 inverter 21331-21413 -> V 5532 = V 6117);
//           mapper off: A13-A15 = the processor's own pins, A16 and A17 = wires tied to the supply rail, a constant 1.
// INFERRED: A18 = 1 as well (V 16111 reaches only inputs, no driver; the tie itself is not found);
//           the rest is read. A bit comes out of the array as it was written: tools/arraysim.py. The sense of the select is read: tools/muxsim86.py.
module gime_mmu(
    input  wire         mmuen,   // FF90 D6, latch 113
    input  wire         mc3,     // FF90 D3
    input  wire [5:0]   d,       // the array's outputs, D0-D5
    input  wire [15:8]  cpu,     // from the pins
    output wire [18:13] a);      // to gime_zmux.v
    wire top_n = ~(&cpu[15:9] & ~cpu[8]);   // V 5413, low for FE00-FEFF. Eight inputs: 16263 = NOT A8 (first read as seven, FE00-FFFF)
    wire ena2  = ~(mc3 & ~top_n);
    wire sel   = ~(mmuen & ena2);
    assign a = sel ? {3'b111, cpu[15:13]} : d;
endmodule
