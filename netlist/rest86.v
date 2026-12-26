// Made by tools/extract86.py from rest86.cells: the wires as traced on the photos of the 1986 chip. Do not edit.
// Flip-flops (column first row: inverse Q clear D clock):
//   4 21678: Wdead Wdeadn Wclr Winv Wload
module rest86(input Pck, Pr0, Pr1, Pr2, Pr3, Pr4, Pr5, Pr6, Pr7, Prst, Prw, Ptest, Wa5, Wa7, Wb7, Wd3, Wnd3, Wnt, Wt, output o_Wck, o_Wtest, o_Wrw, o_Wrst, o_Wr0, o_Wr1, o_Wr2, o_Wr3, o_Wr4, o_Wr5, o_Wr6, o_Wr7, o_Wnt, o_Wnd3, o_Wtestp, o_Wtestl, o_Wna7, o_Wna5, o_Wnb7);
  assign o_Wck = Pck;  // 0 10858
  assign o_Wtest = Ptest;  // 17 10645
  assign o_Wrw = Prw;  // 0 9040
  assign o_Wrst = Prst;  // 1 9113
  assign o_Wr0 = Pr0;  // 0 18329
  assign o_Wr1 = Pr1;  // 0 20426
  assign o_Wr2 = Pr2;  // 0 20986
  assign o_Wr3 = Pr3;  // 0 17909
  assign o_Wr4 = Pr4;  // 0 21510
  assign o_Wr5 = Pr5;  // 0 21266
  assign o_Wr6 = Pr6;  // 2 21534
  assign o_Wr7 = Pr7;  // 3 21532
  assign o_Wnt = ~Wt;  // 16 10823
  assign o_Wnd3 = ~Wd3;  // 16 10403
  assign o_Wtestp = ~|{Wnt, Wnd3};  // 16 10299
  assign o_Wtestl = ~|{Wd3, Wnt};  // 16 10718
  assign o_Wna7 = ~Wa7;  // 16 12429
  assign o_Wna5 = ~Wa5;  // 17 12252
  assign o_Wnb7 = ~Wb7;  // 3 16680
endmodule
