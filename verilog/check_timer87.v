// Seen from outside (r = ~q = clocks left): load n when at 0 or while FF94 is written, else count down; event = was at 0.
module check_timer87 (input wr94, input [11:0] n, q, input clk8, hsync, tins, output ok);
    wire [11:0] qn, r = ~q; wire ev, tck;
    gime87_timer_next t (wr94, n, q, qn, ev);
    gime87_timer_clk c (clk8, hsync, tins, wr94, tck);
    wire [11:0] want = (r == 0 | wr94) ? n : r - 12'd1;
    assign ok = ~qn == want && ev == (r == 0) && tck == ((tins | wr94) ? clk8 : hsync);
endmodule
