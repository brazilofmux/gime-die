// Made by tools/extract86.py from hline86.cells: the wires as traced on the photos of the 1986 chip. Do not edit.
// Flip-flops (column first row: inverse Q clear D clock):
//   18 19994: H19994_2 V5687 V22837 V5324 V7507
//   17 17309: V5362 H17379_2 V22837 V5687 V7507
//   3 14730: H14485 H14800 V22837 V21762 V7507
module hline86(input H14485, H16648, H16713, H16717, H17068_2, H17275_2, H18329, V17536, V22535, V22837, V5205, V5362, V5572, V5628, V6186, V6517, V6758, V7507, V9150, V9596, V9931, output o_H17275_2, o_V5572, o_V6186, o_V6517, o_V9596, o_H17068_2, o_H16648, o_V9931, o_V8451b, o_H13404, o_V21762, o_V7507);
  assign o_H17275_2 = ~((V7507 | V5628) & V22837 & V5572);  // 17 17168
  assign o_V5572 = ~(H17275_2 & (V7507 | V5362));  // 17 17971
  assign o_V6186 = ~((V6758 | V7507) & V22837 & V6517);  // 16 17131
  assign o_V6517 = ~(V6186 & (V7507 | V5205));  // 17 18111
  assign o_V9596 = ~((V7507 | V17536) & V22837 & H17068_2);  // 14 16997
  assign o_H17068_2 = ~(V9596 & (V7507 | V9150));  // 14 17136
  assign o_H16648 = ~((V7507 | H16717) & V22837 & V9931);  // 14 16648
  assign o_V9931 = ~(H16648 & (V7507 | H16713));  // 14 16823
  assign o_V8451b = ~H18329;  // 14 17347
  assign o_H13404 = &{V22837, H14485};  // 3 14660
  assign o_V21762 = ~V17536;  // 4 16328
  assign o_V7507 = V22535;  // 3 15355
endmodule
