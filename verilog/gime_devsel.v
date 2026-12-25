// Device select pins S0-S2 of the 1986 GIME, read from the die, encoder to pads. Numbers are cell column and top edge.
// Same gates and terms as the 1987 (gime87_devsel.v); check_devsel.py proves them equal.
// The pad cells invert once more: one wire feeds the pull-up and the pull-down of each output pad (read on both dies). The codes then fit the board's 74LS138.
// d2 = FF90 bit 2, the SCS bit (latch 104). rom_en = the E pin. rom_int and rom_ext come from gime_romsel.v.
module gime_devsel (input [15:0] a, input d2, rom_en, rom_int, rom_ext, output [2:0] s);
    wire ff   = &a[15:8];
    wire nfe  = ~(&a[15:9] & ~a[8]);
    wire pia  = ~(ff & nfe & ~a[4] & ~a[6] & ~a[7]);                 // 15 15925
    wire un1  = ~(nfe & ff & ~a[7] & ~a[6] & a[4]);                  // 15 16134
    wire un2  = ~(a[5] & a[6] & ~a[7] & ff & nfe);                   // 16 13968
    wire un   = ~(~(un1 & un2));                                     // 15 15773, 14 15777
    wire scs  = ~(d2 & ff & nfe & ~a[5] & a[6] & ~a[7]);             // 16 14317
    wire f5x  = ~(~d2 & nfe & ff & a[4] & ~a[7] & ~a[5] & a[6] & ~a[7]);  // 16 14769
    wire f4hi = ~(~a[7] & ~a[5] & ~a[4] & a[6] & a[3] & ff & nfe & ~d2);  // 15 15401
    wire f4lo = ~(~d2 & nfe & ff & ~a[3] & a[6] & ~a[4] & ~a[5] & ~a[7]); // 15 14341
    wire rom  = ~(rom_int & rom_en);                                 // 13 17151
    wire cts  = ~(rom_ext & rom_en);                                 // 15 17321
    wire scsn = ~(~(scs & f5x));                                     // 16 15083, 15 15296
    wire x0 = ~(rom & pia & f4lo & scsn);                            // 15 14668
    wire x1 = ~(rom & cts & f4lo & f4hi);                            // 14 14810
    wire x2 = ~(cts & pia & un & rom);                               // 14 15263
    assign s = ~{x2, x1, x0};
endmodule

// The pins themselves. TEST (pin 39) is tied to +5 V through 4.7K on the CoCo 3 board, so the codes come out.
// With TEST low the three pins carry the composite video level as a number: c = 4, a = 2, b = 1 (gime_composite.v).
module gime_spins (input test_pin, input [2:0] code, input a, b, c, output [2:0] s);
    // Three two-way switches, then a strong driver of two stages each, then the pad:
    //   S0: 16 11104 -> 19 9562.   S1: 12 11011 -> 14 6291.   S2: 14 10096 -> 14 4011
    assign s = test_pin ? code : ~{c, a, b};
endmodule

// FF91 bits 1 and 2 (undocumented) are stored only while the TEST pin is low: 13 10088, 13 10833, inverter 13 11112.
// In a CoCo 3 both are therefore always 0.
module gime_ff91test (input test_pin, d1, d2, output q1, q2);
    assign q1 = d1 & ~test_pin;
    assign q2 = d2 & ~test_pin;
endmodule
