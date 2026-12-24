// 1986 GIME: the processor clocks E and Q. Read from this die on its own; see NOTES.md "E AND Q ON THE 1986". Same gates as the 1987's gime87_eq.v (check_eq86.py).
// Flip-flops take their data when the clock rises. Clears (reset) are left out.
module gime_eq (
    input  wire ck,              // crystal, for the simulation's edges only
    input  wire f1, t, n1, h0,   // crystal / 4, / 8, / 16, / 32 (the divider's names in NOTES.md)
    input  wire r1,              // SAM R1 = the speed wire 14375, V 21886 -> 13614
    output wire fast, q, e       // e = pin E, q = pin Q
);
    // Q's clock: NOR2 2 12602 (12638, 12675), output 12602 -> V 23210 -> 12252
    //   12675 = V 23427 = 12779 = V 24347 = NOT f1; 12638 = V 23700 = 12079 = NOR2 1 12079 (12114 = V 23387 = 13125 = NOT fast, 12150 = V 24621 = t)
    wire qg  = ~(~fast | t);
    wire qck = ~(qg | ~f1);
    // E's clock: NOR2 0 12641 (12676, 12714), output 12641 -> bend x 25100 -> 12537
    //   12714 = V 24347 = NOT f1; 12676 = V 24379 -> 14636 -> V 23719 -> 14731 = NOR2 2 14731 (14765 = V 22493 = fast, 14802 = V 23606 = 14037 = NOT t)
    wire eg  = ~(fast | ~t);
    wire eck = ~(eg | ~f1);
    wire d   = fast ? n1 : h0;   // switch 2 12358: select 12533, 12499 = n1 at 1, 12392 = V 24562 = h0 at 0; output 12358 -> V 22807 -> 12220
    reg qp = 0, ep = 0, hp = 0, fr = 0, qr = 0, er = 0;
    assign fast = (h0 & ~hp)  ? r1 : fr;   // 3 13125: data 13614, clock 13651 = h0, output 13196, inverse 13125
    assign q    = (qck & ~qp) ? d  : qr;   // 2 11728: data 12220, clock 12252, output 11799 -> V 24590
    assign e    = (eck & ~ep) ? qr : er;   // 0 12012: data 12502 = V 24590 = q, clock 12537, output 12082 -> V 25095
    always @(posedge ck) begin qp <= qck; ep <= eck; hp <= h0; fr <= fast; qr <= q; er <= e; end
endmodule
