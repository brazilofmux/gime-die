// Test only, not chip logic. A row of 12 lines in the 12-line setting, for every start value in FF9C and every state left by the row before.
module check_semihalf (input wire [3:0] start, input wire before, input wire [2:0] lpr, output wire ok);
    wire [16:0] d; wire [16:0] bad; assign d[0] = before;
    wire [15:0] settled;
    genvar i;
    generate for (i = 0; i < 16; i = i + 1) begin : line
        wire [3:0] row = start + i[3:0]; wire once;
        gime_semihalf s1 (.lpr(3'b110), .row(row), .d_was(d[i]), .d(d[i+1]));
        gime_semihalf s2 (.lpr(3'b110), .row(row), .d_was(d[i+1]), .d(once));
        assign settled[i] = once == d[i+1];
        // start 15 (what BASIC writes): lines 0-5 upper, 6-11 lower
        assign bad[i] = start == 15 & i < 12 & d[i+1] != (i >= 6);
        // start 0 to 10 and a latch already set: every line up to the row end (count 10) is a lower half
    end endgenerate
    assign bad[16] = 1'b0;
    wire [15:0] stuck;
    generate for (i = 0; i < 11; i = i + 1) begin : low
        assign stuck[i] = before & start <= 10 & start + i <= 10 & ~d[i+1];
    end endgenerate
    assign stuck[15:11] = 0;
    wire off; gime_semihalf other (.lpr(lpr), .row(start), .d_was(before), .d(off));   // any other setting holds it at 0
    assign ok = &settled & bad == 0 & stuck == 0 & (lpr == 3'b110 | ~off);
endmodule
