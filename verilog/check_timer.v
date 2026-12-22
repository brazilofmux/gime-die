// 1. The gates: load puts in the inverse, zero is "all ones", and the group clocks rise together with tck exactly
//    when everything below them is all ones.
module check_timer_gates (input [11:0] n, q, input reset, wr94, ev, output ok);
    wire load, zero, l2, z2; wire [11:0] s, c, ck0, ck1, s2, c2;
    gime_timer_gates a (.tck(1'b0), .reset(reset), .wr94(wr94), .event_q(ev), .n(n), .q(q),
                        .load(load), .zero(zero), .set_n(s), .clr_n(c), .ck(ck0));
    gime_timer_gates b (.tck(1'b1), .reset(reset), .wr94(wr94), .event_q(ev), .n(n), .q(q),
                        .load(l2), .zero(z2), .set_n(s2), .clr_n(c2), .ck(ck1));
    wire ripple_ok = ck0[3:1] == ~q[2:0] && ck0[7:5] == ~q[6:4] && ck0[11:9] == ~q[10:8];
    assign ok = load == (wr94 | ev) && zero == (q == 12'hfff) && ripple_ok
             && (reset || !load || (s == n && c == ~n)) && (!reset || c == 0) && (reset || load || (&s && &c))
             && ck1[0] && !ck0[0] && ck1[4] && ck0[4] == (q[3:0] != 15) && ck1[8] && ck0[8] == (q[7:0] != 255);
endmodule

// 2. One step per count clock, with the flip-flops settled: every value of n, any starting point inside a period.
//    age = clocks since the last event. The period must be n + 2; with n = 0 the event must never go away.
module check_timer_period (input [11:0] n, q, input ev, input [12:0] age, output ok);
    wire load, zero; wire [11:0] s, c, ck;
    gime_timer_gates g (.tck(1'b0), .reset(1'b0), .wr94(1'b0), .event_q(ev), .n(n), .q(q),
                        .load(load), .zero(zero), .set_n(s), .clr_n(c), .ck(ck));
    // An edge that finds load on, or turns it on, leaves the loaded value; any other edge adds one.
    wire inv = n == 0 ? (ev && q == 12'hfff)
                      : ev ? (age == 0 && q == ~n) : (age >= 1 && age <= n + 13'd1 && q == ~n + age[11:0] - 12'd1);
    wire start = ev && age == 0 && q == ~n;                         // just after an event
    wire period = !(zero && !(n == 0)) || age + 13'd1 == n + 13'd2; // the next event comes n + 2 clocks after the last
    wire inv_next;
    reg [11:0] q2; reg ev2; reg [12:0] age2;
    always @* begin
        ev2 = zero; q2 = (load || zero) ? ~n : q + 12'd1; age2 = zero ? 13'd0 : age + 13'd1;
    end
    assign inv_next = n == 0 ? (ev2 && q2 == 12'hfff)
                    : ev2 ? (age2 == 0 && q2 == ~n) : (age2 >= 1 && age2 <= n + 13'd1 && q2 == ~n + age2[11:0] - 12'd1);
    assign ok = (!start || inv) && (!inv || (inv_next && period));
endmodule

// 3. The ripple: one rising edge of tck, followed through the twelve stages in order, adds exactly 1 from every state.
//    A stage flips when its own clock goes from 0 (before, tck low) to 1 (after, with the lower stages already settled).
module check_timer_ripple (input [11:0] q, output ok);
    wire [11:0] before, after, qn;
    gime_timer_gates a (.tck(1'b0), .reset(1'b0), .wr94(1'b0), .event_q(1'b0), .n(12'd0), .q(q),  .ck(before));
    gime_timer_gates b (.tck(1'b1), .reset(1'b0), .wr94(1'b0), .event_q(1'b0), .n(12'd0), .q(qn), .ck(after));
    assign qn = q ^ (~before & after);
    assign ok = qn == q + 12'd1;
endmodule

// 4. FF91 bit 5: 1 = the 279 ns clock, 0 = the line clock.
module check_timer_clk (input clk8, line_clk, tins, output ok);
    wire tck; gime_timer_clk u (.clk8(clk8), .line_clk(line_clk), .tins(tins), .tck(tck));
    assign ok = tck == (tins ? clk8 : line_clk);
endmodule
