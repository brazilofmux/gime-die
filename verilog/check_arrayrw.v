module check_arrayrw (input wire [15:0] a, input wire e, rw, e2, output wire ok);
    wire pr, pw, mr, mw; gime_arrayrw d (.a(a), .e(e), .rw(rw), .e2(e2), .pal_rd(pr), .pal_wr(pw), .mmu_rd(mr), .mmu_wr(mw));
    wire pal = a >= 16'hFFB0 && a <= 16'hFFBF, mmu = a >= 16'hFFA0 && a <= 16'hFFAF;
    assign ok = (pr == ((pal & e & rw) | e2)) & (pw == (pal & e & ~rw)) & (mr == (mmu & e & rw)) & (mw == (mmu & e & ~rw))
              & ((pw + mw + mr + (pr & ~e2)) <= 3'd1)             // never two at once
              & ((mmu | pal | e2) | ~(pr | mr));                  // neither drives the data bus for an empty register
endmodule
