// The blink phase of the 1986 GIME. Read from the die (NOTES: "THE BLINK CLOCK IS THE TIMER").
// Two toggle flip-flops in a row, column 5 12595 and 13275, both on the chip's reset (V 19754).
// `event_q` is the timer's reached-zero flip-flop (gime_timer.v). So the phase changes at every second timer expiry:
// measured by Luc Dion on a 1986 and a 1987 with the timer at $0FFF, $07FF and $03FF.
// The wire from the timer is LIKELY: one crossing (column 7, row 11822) could not be followed by eye; the 1986 measurement confirms it by behaviour.
// Which clock edge toggles each stage, and the phase after reset, are not settled.
module gime_blink (input event_q, reset, output blink_on);
    reg s0, s1;
    always @(posedge event_q or posedge reset) if (reset) s0 <= 0; else s0 <= ~s0;     // column 5 12595, clock row 12526
    always @(posedge s0 or posedge reset)      if (reset) s1 <= 0; else s1 <= ~s1;     // column 5 13275, clock row 13294 = V 20311
    assign blink_on = s1;                                                              // V 20907
endmodule
