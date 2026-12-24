// A read of the register, step by step. One solver step = 1/4 of a ck period; E is high for one ck period here.
module sim_irqclr87 (input clk, output reg fail);
    reg [5:0] t = 0;
    always @(posedge clk) t <= t + 1;
    wire ck = t[1];                                 // rises at t = 2, 6, 10, 14, 18 ...
    wire rst_n = t > 3;
    wire e = t >= 12 && t < 16;                     // the read: one rising edge of ck, at 14, falls inside
    wire sel, clr_n;
    gime87_irqclr u (.ck(ck), .rst_n(rst_n), .e(e), .num_n(1'b0), .s1_n(1'b0), .s2_n(1'b0), .sel(sel), .clr_n(clr_n));
    wire a, b, c, d, f;
    gime87_iflag fa (.ev(t >= 8),             .en(1'b1), .clr_n(clr_n), .q(a));   // before the read
    gime87_iflag fb (.ev(t >= 16 && t < 18),  .en(1'b1), .clr_n(clr_n), .q(b));   // in the clear pulse: lost
    gime87_iflag fc (.ev(t >= 20),            .en(1'b1), .clr_n(clr_n), .q(c));   // after it: kept
    gime87_iflag fd (.ev(t >= 8),             .en(1'b0), .clr_n(clr_n), .q(d));   // not enabled
    gime87_iflag ff (.ev(t >= 14),            .en(1'b1), .clr_n(clr_n), .q(f));   // during the read: seen, then cleared
    initial fail = 0;
    always @(posedge clk) begin
        if (t > 5 && t < 16 && !clr_n) fail <= 1;                // no clear before or during the read
        if (t == 17 && clr_n) fail <= 1;                         // clear right after it
        if (t > 19 && !clr_n) fail <= 1;                         // over after the next rising edge of ck
        if (t > 9 && t < 16 && !a) fail <= 1;                    // the CPU sees the flag for the whole read
        if (t == 15 && !f) fail <= 1;
        if (t > 19 && (a || b || f)) fail <= 1;
        if (t > 22 && !c) fail <= 1;
        if (d && t > 5) fail <= 1;
    end
endmodule
