// The memory mapper's address side and its off switches on the 1987 GIME, read from the die. NOTES.md "THE 1987 MAPPER'S ADDRESS SIDE".
// Same function as the 1986 (gime_mmu.v; check_mmu87.py proves it).
//
// gime87_mmu_addr: which of the 16 mapper registers is used. Four two-way switches, one select wire = FFA0-FFAF by address alone
//   (strong inverter 31 18746; no E and no Q, unlike this chip's palette): 24 14348 = A13 or A0, 23 13534 = A14 or A1, 24 14032 = A15 or A2,
//   23 16570 = the task bit (latch 23 16836) or A3.
// gime87_mmu: six two-way switches, one select wire. Off inputs: A13 (24 13626), A14 (23 13324), A15 (23 13882); the other three
//   (22 13324 = A16, 24 13334 = A17, 22 13858 = A18, by the mapper rows D3, D4, D5 that feed them) sit on tie cells: supply strips 13565, 17756 and 13599 with one contact in place of two.
//   Select = NAND2 25 14174 of FF90 D6 (latch 25 14288) and NAND2 26 17420 of FF90 D3 (17475) and page FE (17545).
// Sense of the selects: in all ten switches the pin beside the select (A0-A3; the off inputs) passes at select 1 (type 162 read on this die,
//   type 150 on the 1986: tools/muxsim86.py), and both select wires are high for that side.
// A bit comes out of the arrays as it was written: read from the transistors, tools/arraysim.py.
module gime87_mmu_addr (input map, tr, input [15:13] cpu, input [3:0] a, output [3:0] r);
    assign r[0] = map ? a[0] : cpu[13];
    assign r[1] = map ? a[1] : cpu[14];
    assign r[2] = map ? a[2] : cpu[15];
    assign r[3] = map ? a[3] : tr;
endmodule

module gime87_mmu (input mmuen, mc3, fexx, input [5:0] d, input [15:13] cpu, output [18:13] a);
    wire keep = ~(mc3 & fexx);          // 26 17420
    wire off  = ~(mmuen & keep);        // 25 14174
    assign a = off ? {3'b111, cpu} : d;
endmodule
