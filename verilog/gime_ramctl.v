// 1986 GIME: RAS, CAS and the write enables. Followed on to their pads. See NOTES.md "THE 1986'S RAM CYCLE".
// Read gate by gate on its own; check_ramctl86.py proves it does the same as the 1987's gime87_ramctl.v with gime87_we.v.
module gime_ramctl (
    input  wire c16,         // N1 = crystal / 16 (V 22672 <- 16158): 1 = picture's half
    input  wire t1, l1, t2,  // ring taps: V 23204 (FF3 14697), latch 2 13370 true output 13650, V 23750 (FF0)
    input  wire ram,         // the address is RAM: gime_ramsel.v, inverter 4 15774 -> V 20939
    input  wire h0,          // crystal / 32, 0 11350; its inverse is 0 11906 -> V 24682 -> 15145
    input  wire fast,        // 14375 <- 14446 <- 14373 <- 14361 <- V 13559 = SAM R1, set by FFD9 (OAI21 11 14324)
    input  wire rst_n,       // V 21914, reset OR TEST: gime_reset.v
    input  wire hold,        // the loop's old value, as in gime87_ramctl
    input  wire rw,          // R/W pin, high = read (12707 <- V 24166)
    input  wire sel,         // bank select = processor A0 (V 17123 -> 14271 -> 14033 -> V 23576)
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
    // Pads: RAS 22, CAS 21, wea_n = WE1 15 (A0 = 1), web_n = WE0 16 (A0 = 0). Routes in NOTES.md.
endmodule

// Which half of the address stands on the RAM address pins: s1 of gime_zmux.v. 0 = row (A1-A8), 1 = column (A9-A16).
module gime_colsel (
    input  wire c16, u,      // need = OR2 3 12810, as above: 12917 -> V 22702 -> via (22705,14385) -> 14417. It crosses OVER V 22770, another wire
    input  wire l2,          // second ring latch, 2 13370, true output -> V 23321 -> 14487
    output wire s1           // NAND2 2 14451 (14417, 14487) -> 14557 -> three-finger inverter 14660 -> V 22696
);
    assign s1 = (c16 | u) & l2;
endmodule
