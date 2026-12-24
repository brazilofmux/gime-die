// 1986 GIME: is the processor's address RAM? See NOTES.md "THE 1986'S RAM DECODER".
// Seven terms, like the 1987 (gime87_cpurd.v). m = address after the MMU. A term is 0 when it says "RAM".
module gime_ramsel (
    input  wire nff,         // V 7279 = 15947 / 16161: 0 for FF00-FFFF (column 14 NAND8)
    input  wire fe,          // V 5532: FE00-FEFF (named FE00-FFFF at first; the gate has NOT A8 as its eighth input)
    input  wire [18:15] m,   // V 14627, V 8927, V 12555 (lower), V 6203
    input  wire ty, mc3,     // SAM all-RAM bit (V 7471 / V 7950); FF90 D3 (V 6752)
    output wire ram
);
    wire t  = ~(~&{nff, m[16], m[17], m[18]});   // NAND4 17 21531 (21531 nff), inverter 18 21634: top 64K, page FF excepted
    wire r0 = ~(~m[18] & nff);                   // NAND2 10 17086 (17086 <- inverter 9 17855; 17155), out 17121
    wire r1 = ~(~m[17] & nff);                   // NAND2 9 16598 (16598 <- inverter 9 17017; 16668), out 16633
    wire r2 = ~(~m[16] & nff);                   // NAND2 11 17187 (17187 <- inverter 11 16943; 17260), out 17224
    wire r3 = ~(t & ~m[15]);                     // NAND2 18 20762 (20832 <- inverter 17 20622), out 20796
    wire r4 = ~&{t, fe, ~ty, mc3};              // NAND4 18 21005 (21042, 21077, 21112, 21146): constant RAM at FExx
    wire r5 = ~&{t, fe, ty};                    // NAND3 18 20865 (20902, 20938, 20973)
    wire r6 = ~&{t, ~fe, ty};                   // NAND3 18 21181 (21215, 21252, 21287): all-RAM mode
    wire a = ~&{r0, r1, r2};                     // NAND3 10 16945 (16945, 16980, 17015), out 17052
    wire b = ~&{r3, r4, r5, r6};                 // NAND4 18 20588 (20622, 20656, 20692, 20726)
    wire ram_n = ~(a | b);                       // NOR2 10 17189 (17224, 17260)
    assign ram = ~ram_n;                         // inverter 4 15774 (15809)
endmodule
