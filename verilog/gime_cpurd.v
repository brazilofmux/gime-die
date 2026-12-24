// 1986 GIME: when it drives the processor's data pins, and when it takes a byte from RAM for the processor.
// Read from the die; see NOTES.md "THE 1986'S DATA PINS: WHEN IT ANSWERS, AND WHEN IT TAKES A BYTE". Same circuits as the 1987.
module gime_cpurd (
    input  wire [15:0] a,
    input  wire ram,            // gime_ramsel.v
    input  wire rw, e1, e2,     // R/W pin (high = read); FF91 bits 1 and 2 (undocumented; always 0 unless the TEST pin is low)
    output wire drive           // 11 7726 -> V 13873 -> 3996; buffer 10 3996 -> 3852 -> 3820 -> 3675: all eight port slices, high = drive
);
    wire ff  = &a[15:8];                          // V 6797 = V 8454
    wire nfe = ~(&a[15:9] & ~a[8]);               // NAND8 14 16250, A9-A15 and NOT A8 (V 8781 = V 7225 = V 6849)
    wire i0  = ~&{ff, nfe, a[7], ~a[6]};          // NAND4 14 15405, out 15425 -> V 9807: FF80-FFBF. 15459, 15493, 15531 = V 8611, 15564 = V 8901
    wire i1  = ~&{ff, nfe, a[7], a[6], ~a[5]};    // NAND5 16 15200, out 15393 -> V 7288 -> V 10074: FFC0-FFDF. 15358, 15320, 15285, 15252 = V 7925, 15216 = V 7546
    wire own = ~&{i0, i1, ~ram};                  // NAND3 13 17383-17488 (17421, 17383, 17454), out 17488 -> V 10291
    assign drive = rw & (own | e1 | e2);          // NOR3 13 10413, NOR2 11 7726
endmodule

module gime_ramtake (
    input  wire f1, f2, t, n1,   // crystal / 4, / 2, / 8, / 16 (the divider's names in NOTES.md)
    input  wire a0,              // V 23576, the wire that also picks WE0 or WE1
    output wire open             // 16257 = V 20278: high = the eight latches take the RAM's byte
);
    wire slot = ~(~f2 | ~t | n1 | n1);   // NOR4 1 13907: 13969 = V 23720, 14037 = V 24250, 14004 and 14074 = V 24313 twice; out 13935
    wire half = a0 ? f1 : ~f1;           // switch 3 13856: 13997 (V 23692), 13891, select 14031; out 13856
    wire g    = ~(slot & half);          // NAND2 1 13793 (13793, 13856), out 13824 = V 23358
    assign open = ~g;                    // inverter 2 14246, out 14347 = V 22770; two-stage buffer 4 15425 -> 15563, no inversion
endmodule

module gime_ramread (
    input  wire [7:0] ramd,
    input  wire open, reset_n,   // V 20451 / V 19840 and inverse; the clear pin is taken from the 1987's copy of the cell
    input  wire ram,             // V 20738 = inverter 4 16050 of NOT RAM: enable of all eight drivers
    output wire [7:0] cpud       // latches D0-D7: 31, 32, 27, 15, 40, 18, 17, 24
);
    reg [7:0] q;
    always @* if (!reset_n) q = 8'b0; else if (open) q = ramd;
    assign cpud = ram ? q : 8'bz;
endmodule
