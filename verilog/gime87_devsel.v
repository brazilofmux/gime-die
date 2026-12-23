// Device select pins S0-S2 of the 1987 GIME, read from the die (NOTES: "THE S0-S2 CODE TABLE").
// Outside the chip S0, S1, S2 go to A, B, C of a 74LS138: Y0 = ROM, Y1 = CTS, Y2 = PIAs, Y6 = SCS.
// Not from the die: the level of the pin drivers. It is set so that the codes fit that wiring.
// d2 = FF90 bit 2, the SCS bit (latch 32 17840, data and write strobe followed).
// rom_en, rom_int, rom_ext: inputs of the two ROM gates. rom_int comes from NAND5 29 18596 and rom_ext from
// NAND4 29 17700; the address gates behind those are not read yet.
module gime87_devsel (input [15:0] a, input d2, rom_en, rom_int, rom_ext, output [2:0] s);
    wire ff   = &a[15:8];                    // 28 16338
    wire nfe  = ~(&a[15:9] & ~a[8]);         // 28 16000
    wire pia  = ~(~a[7] & ~a[6] & ~a[4] & nfe & ff);                 // 33 20144
    wire un1  = ~(~a[7] & ~a[6] &  a[4] & nfe & ff);                 // 34 20308
    wire un2  = ~(~a[7] &  a[6] &  a[5] & nfe & ff);                 // 34 19934
    wire un   = ~(~(un1 & un2));                                     // 34 20144, 34 20518
    wire scs  = ~(~a[7] & a[6] & ~a[5] & nfe & ff & d2);             // 34 19316
    wire f5x  = ~(~a[7] & ~a[7] & a[6] & ~a[5] & a[4] & ff & nfe & ~d2);  // 34 19582
    wire f4hi = ~(~d2 & nfe & ff &  a[3] & a[6] & ~a[4] & ~a[5] & ~a[7]); // 32 19562
    wire f4lo = ~(~d2 & nfe & ff & ~a[3] & a[6] & ~a[4] & ~a[5] & ~a[7]); // 32 20098
    wire rom  = ~(rom_int & rom_en);                                 // 31 18608
    wire cts  = ~(rom_ext & rom_en);                                 // 31 17596
    wire scsn = ~(~(scs & f5x));                                     // 34 19168, 33 20342
    wire x0 = ~(scsn & f4lo & pia & rom);                            // 33 20492
    wire x1 = ~(f4hi & f4lo & cts & rom);                            // 32 19900
    wire x2 = ~(cts & pia & un & rom);                               // 33 19936
    assign s = ~{x2, x1, x0};
endmodule
