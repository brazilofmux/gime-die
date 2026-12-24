// 1987 GIME: the processor clocks E and Q, from the crystal divider to the two flip-flops. Read from the die; see NOTES.md "WHERE E AND Q FALL".
// Each flip-flop takes its data when its clock rises. Written with one clock and enables: qck / eck are the clock wires themselves.
module gime87_eq (
    input  wire ck,              // crystal, for the simulation's edges only
    input  wire c4, c8, c16, h0, // crystal / 4, / 8, / 16, / 32
    input  wire r1,              // SAM R1, set by FFD9, cleared by FFD8 (V 20391 -> V 17331 -> 10333)
    output wire fast, q, e       // e is pin E, q is pin Q; fast = r1 taken over when h0 rises
);
    // 9 9338 NOR2: 9355 = V 17144 = NOT c4 (V 17178, V 17154, V 18236, V 19284, 12 7121), 9390 = bend x 17095 = 9460; output 9425 -> V 16345 -> 9285
    // 9 9442 NOR2: 9495 = V 16566 = 9845 = inverse of fast, 9530 = V 17424 = crystal / 8 (V 17230); output 9460
    wire qck = ~(~c4 | ~(~fast | c8));
    // 9 10422 NOR2: 10437 = V 17144 = NOT c4, 10472 = V 17260 = 10089; output 10507 -> V 17061 -> 10682
    // 10 9992 NOR2: 10054 = V 17174 = fast, 10019 = V 18138 = V 19518 = V 20266 = V 20281 = 6702 = NOT crystal / 8; output 10089
    wire eck = ~(~c4 | ~(fast | ~c8));
    wire d   = fast ? c16 : h0;  // switch 9 9572: select 9775, 9739 = V 17059 = V 19078 at 1, 9635 at 0; output 9600 -> V 16601 -> 9320
    reg qp = 0, ep = 0, hp = 0, fr = 0, qr = 0, er = 0;
    assign fast = (h0 & ~hp)  ? r1 : fr;   // 9 9914, clock 10368 = V 17365 = h0
    assign q    = (qck & ~qp) ? d  : qr;   // 8 9236
    assign e    = (eck & ~ep) ? qr : er;   // 9 10630, data 10718 = V 16344 = q; when both clocks rise together it takes the old q
    always @(posedge ck) begin qp <= qck; ep <= eck; hp <= h0; fr <= fast; qr <= q; er <= e; end
endmodule
