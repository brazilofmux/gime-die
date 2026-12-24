// Test only: the start-up ring's outputs as they run after reset, in HALF crystal clocks (h = 2 x count + 1 in the half where CK is high;
// count = crystal/8, /4, /2 as bits 2, 1, 0). The same on both chips. check_ring.py compares this table with the ring's gates.
// The ring: NOT crystal/8 (cut short by the latch L) -> flip-flop t1 -> latch l1 (open while CK is high) -> latch l2 (open while CK is low)
// -> flip-flops t2, t3, t4. The two latches together add one whole clock.
module ring_taps (input [3:0] h, output t1, l1, l2, t2, t3, t4, pulse_n);
    assign t1 = h >= 2 && h <= 11;           // counts 1-5
    assign l1 = h >= 3 && h <= 12;           // 1.5 to 6.5
    assign l2 = h >= 4 && h <= 13;           // counts 2-6
    assign t2 = h >= 6;                      // counts 3-7
    assign t3 = h >= 8 || h <= 1;            // counts 4-7, 0
    assign t4 = h >= 10 || h <= 3;           // counts 5-7, 0, 1
    assign pulse_n = ~(t2 & ~t1);            // the load pulse: low in counts 6 and 7
endmodule
