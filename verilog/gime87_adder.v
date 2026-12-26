// 1987 GIME: the full adder cell, columns 28 and 29 of the lower field (one single bit, 28 18912; two double cells, 28 19681 and 29 19401).
// READ on the averaged acid photo: every transistor (19 N, 19 P), how they group into gates, and which gates share a poly wire.
// Read on the single cell. The double cells have the same gates except for the carry stage in the middle, which is laid out differently and not read.
// INFERRED: the short metal links between the gates, marked (i). check_adder87.py shows that they can be completed to a full adder,
// and that every completion makes the first XOR this way. Carry between cells: READ since, see netlist/check_vadd87.py.
module gime87_adder(input a, b, c, output sum, carry);
  wire n1 = ~(a & b);              // 18953-18975
  wire k  = ~(a | b);              // 19000-19030
  wire o  = ~k;                    // 19060 (i)
  wire q  = ~(o & n1);             // 19128-19146 (i): XNOR of a and b
  wire g  = ~n1;                   // 19176
  wire p  = ~q;                    // 19410 (link from q READ: metal 1 strap at the left, 19097 to 19410)
  wire r  = ~(p & c);              // 19359-19388 (i)
  wire x  = ~(r & (p | c));        // 19270-19301, OAI21: XNOR
  assign sum = ~x;                 // 19239 (i), out on row +308
  wire cn = ~((c & o) | g);        // 19469-19519 (i). The P side uses c, g and o: up when c = g = 0, or when o = 0
  assign carry = ~cn;              // 19551
endmodule
