// Interrupts of the 1986 GIME (FF92, FF93, and the IRQ and FIRQ pins). Read from the die, columns 9-19.
//
// The two sides are copies of each other. Each source has an AND2 (event, enable bit) that clocks a flip-flop
// whose data input is tied high. Two NOR3s and a NAND2 collect six flags. A last NAND2 adds the master enable
// from FF90. Reading FF92 clears the six IRQ flags, reading FF93 the six FIRQ flags. The clear is a short pulse just
// after the read, not the read itself: see gime87_irqclr.v, which both chips share. clr92 and clr93 are that pulse.
//
// Bits, as documented: 0 = EI0 (cartridge), 1 = EI1 (keyboard), 2 = EI2 (serial), 3 = vertical border,
// 4 = horizontal border, 5 = timer. Both borders are the levels that switch the border colour: 3 = the picture/border
// latch, 4 = the picture window latch. The flag takes their rising edge, so the end of the picture.
//
// Read: all six IRQ sources; on the FIRQ side the enables, the write gate, and the event gates of bits 2 and 5.
// By pattern: the other four FIRQ event gates.
// 1987 chip: the same gates, found cell by cell (NOTES.md, THE INTERRUPT LOGIC OF THE 1987). There both sides group
// the flags as 0-2 and 3-5. The clear circuit is the same too.
// `ev` is the wire at the AND2. The three input pins are inverted on the way (three inverters in a row, both chips):
// ev[0] = ~IL0, ev[1] = ~IL1, ev[2] = ~IL2. So a falling edge at the pin sets the flag.
// V 5201 and V 13519 (the read selects) only put the flags on the data bus; that bus driver is left out here.

module gime_irq (
    input  [5:0] ev,                    // V 12175, V 11469, V 12408, V 4221, V 7287, V 7608 = bits 5..0
    input  [5:0] en_irq, en_firq,       // FF92 latches 83 93 84 128 (column 16 7685) 133; FF93 latches 60 72 61 54 53 70
    input  ien, fen,                    // FF90 bits 5 and 4: column 16 6108, latch 110
    input  clr92, clr93,                // high clears; on the chip active low: V 7973 / V 9867 (IRQ), V 13611 (FIRQ)
    output [5:0] irq_f, firq_f,         // the flags
    output irq_n, firq_n                // the pins, active low
);
    wire [5:0] ci, cf;
    gime_irq_gates g (.ev(ev), .en_irq(en_irq), .en_firq(en_firq), .ien(ien), .fen(fen), .irq_f(irq_f), .firq_f(firq_f),
                      .clk_irq(ci), .clk_firq(cf), .irq_n(irq_n), .firq_n(firq_n));
    genvar i;
    generate for (i = 0; i < 6; i = i + 1) begin : src
        gime_iflag a (.clk(ci[i]), .clr(clr92), .q(irq_f[i]));
        gime_iflag b (.clk(cf[i]), .clr(clr93), .q(firq_f[i]));
    end endgenerate
endmodule

// Everything but the flip-flops, so that it can be proved.
module gime_irq_gates (
    input  [5:0] ev, en_irq, en_firq, input ien, fen, input [5:0] irq_f, firq_f,
    output [5:0] clk_irq, clk_firq, output irq_n, firq_n
);
    assign clk_irq  = ev & en_irq;      // bits 5..0: column 12 15486, 13 17263, 11 16397, 19 3842, 16 5339, 18 5577
    assign clk_firq = ev & en_firq;     // bit 5: column 11 17968, bit 2: column 10 14794
    gime_isum si (.f(irq_f),  .master(ien), .pin_n(irq_n));     // column 14 3892, driver 3121
    gime_isum sf (.f(firq_f), .master(fen), .pin_n(firq_n));    // column 14 7570, driver 3330
endmodule

module gime_iflag (input clk, clr, output reg q);
    always @(posedge clk or posedge clr) if (clr) q <= 1'b0; else q <= 1'b1;
endmodule

module gime_isum (input [5:0] f, input master, output pin_n);
    wire a = ~(f[0] | f[1] | f[2]);     // IRQ: column 17 4753
    wire b = ~(f[3] | f[4] | f[5]);     // IRQ: column 14 15655. FIRQ: columns 10 15270 and 11 18143, grouped differently
    wire any = ~(a & b);                // IRQ: column 15 8215. FIRQ: column 11 14687
    assign pin_n = ~(any & master);     // the driver (type 158) inverts once and works the pad's pull-down; the pull-up's gate is tied to the supply (open drain)
endmodule
