// How the GIME clears its interrupt flags. Read from both dies (NOTES: "WHEN THE 1987 CLEARS AN INTERRUPT FLAG" and
// "THE 1986 CLEARS ITS INTERRUPT FLAGS THE SAME WAY"). Same gates; only ck differs. The cell numbers below are the 1987's.
// On the 1986, FF92 / FF93: select NOR3 17 11478 / 17 11350; flip-flop 9 14048 / 9 14954; NOR2 "ended" 9 14553 / 10 13398;
// NOR2 clear 9 14658 / 10 13491.
// One copy for FF92 (IRQ), one for FF93 (FIRQ). sel puts the six flags on the CPU data bus while E is high. The flags
// are cleared by a short pulse after sel has fallen, so after the read, until the next rising edge of ck.
// num_n = low for this register's number. s1_n, s2_n = the two terms both copies share; not named yet (page and R/W by use).
module gime87_irqclr (
    input  ck,                  // 1987: crystal/8 = 3.58 MHz, driver 10 9650, V 2804. 1986: F2 = crystal/2 = 14.3 MHz
    input  rst_n, e, num_n, s1_n, s2_n,
    output sel,                 // NOR3 24 17808 (FF92), 24 18610 (FF93)
    output clr_n                // low clears the six flags: NOR2 16 19688, 15 19060
);
    reg sd;                     // flip-flop 16 20142, 14 20282 (type 40); its inverse output is the one used
    always @(posedge ck or negedge rst_n) if (!rst_n) sd <= 1'b0; else sd <= sel;
    assign sel = ~((num_n | s1_n) | ~e | s2_n);     // OR2 24 17524, 25 17104
    wire ended = ~(sel | ~sd);                      // NOR2 16 20806, 15 19862
    assign clr_n = ~(ended | ~rst_n);               // inverter 15 20794 for the reset
endmodule

// One flag with its enable gate, type 19. The bus driver is left out.
module gime87_iflag (input ev, en, clr_n, output reg q);
    wire c = ev & en;
    always @(posedge c or negedge clr_n) if (!clr_n) q <= 1'b0; else q <= 1'b1;
endmodule
