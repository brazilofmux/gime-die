// Where E and Q fall in the 32 crystal clocks, and whether every processor cycle gets its own byte. n = crystal clock.
// The speed bit may change at any rise of E (that is when a SAM bit changes), the address bit A0 after any fall of E.
module check_eq87 (input clk, input flip, input a0in, output ok);
    reg [4:0] n = 0; reg r1 = 0, a0 = 0, ep = 0, good = 0, chg = 0; reg [5:0] age = 0, same = 0; reg [4:0] len = 0;
    wire fast, q, e, st;
    gime87_eq x (.ck(clk), .c4(n[1]), .c8(n[2]), .c16(n[3]), .h0(n[4]), .r1(r1), .fast(fast), .q(q), .e(e));
    gime87_ramtake t (.c2(n[0]), .c4(n[1]), .c8(n[2]), .c16(n[3]), .late(a0), .strobe_n(st));
    wire open = ~st, own = r1 | ~n[4];                  // own: this slot is the processor's (gime87_ramctl: raw r1)
    wire rise = e & ~ep, fall = ~e & ep, warm = age == 63;
    always @(posedge clk) begin
        n <= n + 1; ep <= e; if (!warm) age <= age + 1;
        len <= (e != ep) ? 1 : (len == 31 ? 31 : len + 1);
        if (open) good <= own; else if (fall) good <= 0;
        if (rise & flip) begin r1 <= ~r1; same <= 0; end else if (same != 63) same <= same + 1;
        if (rise) chg <= flip; else if (fall) chg <= 0;
        if (fall) a0 <= a0in;
    end
    wire [3:0] k = n[3:0];
    // 1: steady speed: 1.79 MHz: E high clocks 2-9 of 16, Q high 14-5; 0.89 MHz: E high 26-9 of 32, Q high 18-1
    wire s1 = ~(warm & same == 63) | ((e == (r1 ? (k >= 2 & k <= 9) : (n >= 26 | n <= 9))) & (q == (r1 ? (k >= 14 | k <= 5) : (n >= 18 | n <= 1))));
    // 2: at every fall of E the latches hold the byte of the processor's own slot of this very cycle (not asked of the cycle that writes FFD8/FFD9)
    wire s2 = ~(warm & fall) | good | chg;
    // 3: no short pulse, whatever the speed bit does
    wire s3 = ~(warm & (e != ep)) | (len >= 8);
    assign ok = s1 & s2 & s3;
endmodule
