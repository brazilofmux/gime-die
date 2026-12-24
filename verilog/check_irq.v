// The documented rules for the gates around the interrupt flags (FF90 D5/D4, FF92, FF93).
module check_irq (input [5:0] ev, e92, e93, fi, ff, input ien, fen, output ok);
    wire [5:0] ci, cf; wire irq_n, firq_n;
    gime_irq_gates u (.ev(ev), .en_irq(e92), .en_firq(e93), .ien(ien), .fen(fen), .irq_f(fi), .firq_f(ff),
                      .clk_irq(ci), .clk_firq(cf), .irq_n(irq_n), .firq_n(firq_n));
    reg good; integer i;
    always @* begin
        good = irq_n == !(ien && fi != 0) && firq_n == !(fen && ff != 0);
        for (i = 0; i < 6; i = i + 1) begin
            if (ci[i] != (ev[i] && e92[i])) good = 0;
            if (cf[i] != (ev[i] && e93[i])) good = 0;
        end
    end
    assign ok = good;
endmodule

// The same with the flip-flops, stepped through a short script by the solver. fail must stay 0.
module sim_irq (input clk, output reg fail);
    reg [3:0] t = 0; reg [5:0] ev = 0, e92 = 6'b100100, e93 = 6'b000010; reg r92 = 0, r93 = 0, ien = 1, fen = 1;
    initial fail = 0;
    wire [5:0] fi, ff; wire irq_n, firq_n;
    gime_irq u (.ev(ev), .en_irq(e92), .en_firq(e93), .ien(ien), .fen(fen), .clr92(r92), .clr93(r93),
                .irq_f(fi), .firq_f(ff), .irq_n(irq_n), .firq_n(firq_n));
    always @(posedge clk) begin
        t <= t + 1;
        case (t)
            0: begin r92 <= 1; r93 <= 1; end
            1: begin r92 <= 0; r93 <= 0; end
            2: begin if (fi != 0 || ff != 0 || !irq_n || !firq_n) fail <= 1; ev <= 6'b100011; end   // timer, keyboard, cartridge
            3: begin if (fi != 6'b100000 || ff != 6'b000010 || irq_n || firq_n) fail <= 1; r92 <= 1; end
            4: begin if (fi != 0 || !irq_n || firq_n) fail <= 1; r92 <= 0; end                      // the FF92 clear acts on IRQ only
            5: begin if (fi != 0) fail <= 1; ev <= 0; end                                           // still high: no new edge
            6: begin if (fi != 0) fail <= 1; ev <= 6'b100000; end
            7: begin if (fi != 6'b100000 || irq_n) fail <= 1; ien <= 0; end
            8: if (!irq_n || fi != 6'b100000) fail <= 1;                                            // master enable off
        endcase
    end
endmodule
