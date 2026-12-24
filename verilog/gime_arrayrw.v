// 1986 GIME: when the processor reads and writes the two small memories, the palette and the MMU registers.
// Read from the die; see NOTES.md "READ AND WRITE GATES OF THE PALETTE AND THE MMU REGISTERS".
module gime_arrayrw (
    input  wire [15:0] a,
    input  wire e, rw,          // pins; rw high = read
    input  wire e2,             // CPU read AND FF91 bit 2 (undocumented)
    output wire pal_rd, pal_wr, mmu_rd, mmu_wr
);
    wire rw_n   = ~rw;                                     // inverter 12 8596 (input 8631 = V 11065): V 12106 upper part, 9297, 8566, V 14973
    wire pal    = (a[15:4] == 12'hFFB);                    // V 12073 = 11352, the palette select (NAND6 16 12080)
    wire mmu    = (a[15:4] == 12'hFFA);                    // V 14869 = V 10729 (NAND5 16 14565)
    wire pal_n  = ~(pal & e);                              // NAND2 12 11388 (E), 11460 (select); out 11425 -> V 12720
    wire mmu_n  = ~(mmu & e);                              // NAND2 9 12654 (E), 12723 (select); out 12691 -> V 14968
    wire pr     = ~(pal_n | rw_n);                         // NOR2 11 9262, 9298; out 9334
    assign pal_rd = pr | e2;                               // OR2 11 9610, 9646; out 9576 -> row 4670 of the left array
    assign pal_wr = ~(pal_n | rw);                         // NOR2 11 8671, 8635; out 8600
    assign mmu_rd = ~(mmu_n | rw_n);                       // NOR2 9 10072, 10035; out 10000 -> V 19345 -> row 4680 of the right array
    assign mmu_wr = ~(mmu_n | rw);                         // NOR2 9 10175, 10210; out 10138 (way to the array not followed)
endmodule
