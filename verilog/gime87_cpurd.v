// When the 1987 GIME drives the processor's data pins. Read from the die (NOTES: "THE RAM DECODER IS READ, 1987").
// a = processor address. m = address after the MMU, bits 18 to 15. rw = R/W pin, high for a read.
// ty = all-RAM bit (FFDF sets it), mc3 = FF90 bit 3. e1, e2 = FF91 bits 1 and 2 ANDed with a read (undocumented; always 0 unless the TEST pin is low).
// Until 26 December 2026 the third input of r6 was called "LIKELY the chip's reset": the wire goes to the other of two contacts side by side (13815, 16320) and is NOT page FE.
module gime87_cpurd (input [15:0] a, input [18:15] m, input rw, ty, mc3, e1, e2, output ram, drive);
    wire nff = ~(&a[15:8]);                          // 28 16338
    wire nfe = ~(&a[15:9] & ~a[8]);                  // 28 16000
    wire fe  = ~nfe;                                 // 29 19050
    wire t   = ~(~&{nff, m[16], m[17], m[18]});      // 27 17980, 27 17884: the top 64K, page FF excepted
    wire r0 = ~(nff & ~m[18]);                       // 27 18572, 27 18956
    wire r1 = ~(nff & ~m[17]);                       // 28 18328, 27 18188
    wire r2 = ~(nff & ~m[16]);                       // 28 18782, 28 18686
    wire r3 = ~(t & ~m[15]);                         // 27 17770, 27 17500
    wire r4 = ~&{mc3, ~ty, fe, t};                   // 27 17594: constant RAM at FE00-FEFF
    wire r5 = ~&{ty, fe, t};                         // 26 17550
    wire r6 = ~&{ty, nfe, t};                      // 26 17982: all-RAM mode
    wire ram_n = ~(~&{r0, r1, r2} | ~&{r3, r4, r5, r6});  // 27 18818, 26 17770, 27 18294
    wire i0 = ~&{nff == 1'b0, nfe, a[7], ~a[6]};     // 35 20178: FF80-FFBF
    wire i1 = ~&{nff == 1'b0, nfe, a[7], a[6], ~a[5]};    // 35 19934: FFC0-FFDF
    wire own = ~&{i0, i1, ram_n};                    // 35 20390
    assign ram = ~ram_n;
    assign drive = rw & (own | e1 | e2);             // 34 15712 (NOR3) and the gating with R/W beside the pads
endmodule
