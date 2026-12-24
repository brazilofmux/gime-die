// 1986 GIME: RAS, CAS and the write enables, up to the drivers in column 1. See NOTES.md "THE 1986'S RAM CYCLE".
// Read gate by gate on its own; check_ramctl86.py proves it does the same as the 1987's gime87_ramctl.v with gime87_we.v.
module gime_ramctl (
    input  wire c16,         // N1 = crystal / 16 (V 22672 <- 16158): 1 = picture's half
    input  wire t1, l1, t2,  // ring taps: V 23204 (FF3 14697), latch 2 13370 true output 13650, V 23750 (FF0)
    input  wire ram,         // V 20939 <- column 7 16885. "The address is RAM" by its place in the gates, NOT followed to the decoder
    input  wire h0,          // crystal / 32, 0 11350; its inverse is 0 11906 -> V 24682 -> 15145
    input  wire fast,        // 14375 <- V 18515 <- column 7 13363. SAM R1 by its place, NOT followed to the flip-flop
    input  wire rst_n,       // V 21914, reset by use
    input  wire hold,        // the loop's old value, as in gime87_ramctl
    input  wire rw,          // R/W pin, high = read (12707 <- V 24166)
    input  wire sel,         // bank select, V 23576 <- 14033 <- 14271 <- column 7. LIKELY A0, NOT followed
    output wire u, hold_next, ras_n, cas_n, wea_n, web_n
);
    wire own = ram & ~h0;                       // AND2 5 15109 (15215, 15145), output 15109 -> 14237
    assign u = fast ? ram : own;                // switch 4 14204 (select 14375, 14345 at 1, 14237 at 0), output 14205
    wire need = c16 | u;                        // OR2 3 12810 (12845, 12882), output 12917
    assign ras_n = ~(need & t1);                // NAND2 2 13056 (13056, 13129), output 13091
    wire set_n = ~(t2 & (c16 | u));             // OAI21 2 13719 (13719, 13789, 13823), output 13754
    wire c0 = ~(hold & l1 & rst_n);
    assign hold_next = ~(c0 & set_n);           // NAND2 2 12917 (12917, 12988), output 12952
    assign cas_n = ~(hold_next & l1 & rst_n);   // NAND3 2 12743 (12813, 12777, 12743), output 12847
    wire g = ~(u & ~c16);                       // NAND2 3 12947 (12947, 13019), output 12985
    wire w = ~((ras_n & cas_n) | rw | g);       // AND-OR-INVERT 3 12600 (12600, 12635, 12707, 12739), output 12670
    assign wea_n = ~(w &  sel);                 // NAND2 1 11484 (11484, 11554), output 11520 -> driver input 11169
    assign web_n = ~(w & ~sel);                 // NAND2 1 11836 (11836, 11904), output 11870 -> 11415; 11904 = inverter 11974 <- 12011
    // RAS: 13091 -> driver 1 11624 (input 11765). CAS: 12847 -> driver input 10262. Drivers to pads not followed.
endmodule
