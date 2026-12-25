// 1987 GIME: RAS and CAS, read back from their pads. See NOTES.md "RAS, CAS AND THE WHOLE RAM CYCLE". With gime87_we.v (write enables).
// t1, l1, t2 = taps of the start-up ring: 13 11572, latch 13 10222, 13 9380. High in 1.0-6.0, 1.5-6.5 and 3.0-8.0 of each 8 clocks (ring_taps.v).
module gime87_ramctl (
    input  wire c16,         // crystal / 16 (V 19078): 1 = picture's half, 0 = processor's half
    input  wire t1, l1, t2,
    input  wire ram,         // the processor's address is RAM (V 17478)
    input  wire h0,          // crystal / 32
    input  wire fast,        // SAM R1, set by FFD9 (row 12456 -> 11519)
    input  wire rst_n,       // V 20396 / 20397, the divider's clear: reset OR TEST, OR2 9 11258 (followed, NOTES "WHAT RESET CLEARS ON THE 1987")
    input  wire hold,        // the latch: value of set_n's partner before this moment, see below
    output wire u,           // the processor gets this slot
    output wire hold_next,   // NAND2 13 7070, output 7156
    output wire ras_n,       // s: also input of gime87_we
    output wire cas_n        // t: also input of gime87_we
);
    assign u = fast ? ram : (ram & ~h0);          // switch 10 11328 (11484 at 1, 11380 at 0), AND2 10 10910 (11031, 10960)
    wire need = c16 | u;                          // picture always, processor only when wanted
    assign ras_n = ~(need & t1);                  // OR2 11 10804, NAND2 12 11364 (11379, 11449), output 11414
    wire set_n = ~(need & t2);                    // OAI21 11 9720 (9739 t2, 9808 c16, 9843 u), output 9774 -> V 19371 -> 7191
    // Two gates that feed each other: NAND3 12 7210 (7261 hold, 7296 l1, 7331 rst_n) and NAND2 13 7070 (7121 cas_n, 7191 set_n).
    // "hold" is the loop's old value; the two lines below let it settle once.
    wire c0 = ~(hold & l1 & rst_n);
    assign hold_next = ~(c0 & set_n);
    assign cas_n = ~(hold_next & l1 & rst_n);
    // Pads: s -> buffer 11 3760 -> driver 10 3336 -> RAS; t -> buffer 11 3938 -> driver 10 4100 -> CAS. Driver and pad invert once each.
endmodule
