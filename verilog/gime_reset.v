// What the RESET pin does inside the 1986 GIME. All coordinates are in the 1986 picture; NOTES.md, "WHAT RESET CLEARS", has the routes.
//
// RESET pad (4375) -> V 25200 -> 8940 over column 0 -> pad buffer column 1 8940-9150 (the same cell as the R/W pin's) -> 9113 -> V 23487 ->
// 19825, the clear pin of a register latch. From there it is one wire over the whole chip, passed on from clear pin to clear pin.
// It is used in three forms:
//   rst_n   directly: every register latch (126 with a clear pin in use and the six in column 16), SAM bits, line and address counters, interrupts, timer.
//           Active high, for the video address counters and the vertical latches, it is the inverter column 8 11508.
//   div_n   column 4 9730-9850: NOR2 (9765 = TEST, 9799 = reset) and inverter, output 9836 = V 21914 = V 24443. The clock divider, its start-up ring and
//           the RAM's CAS loop. TEST rests high on the CoCo 3 board, so there RESET never stops the clocks.
//   line_n  two flip-flops, column 2 9390-9840 (data 9769 = reset, clock 9804 = NOT CK/16) and column 2 11130-11590 (data 11203 = the first one's
//           output, clock 11169), output 11549 = V 22835 -> V 8515, V 5599: the position in the line, sync, burst, picture and blanking latches.
//           The second one's clock is NOR2 column 2 10993 (10993 = CK/32, 11028 = NOT CK/16, output 11065).
// Both flip-flops take their data on the rising edge of the clock pin: read from the transistors, the clock inverter's output opens the first latch.
module gime_reset_div (input rst_n, test_pin, output div_n);
  assign div_n = ~(~(test_pin | rst_n));
endmodule

module gime_reset_line (input rst_n, ck16, ck32, output reg line_n);
  wire ck_n = ~ck16;
  wire c2 = ~(ck32 | ck_n);                    // rises once in 32 crystal clocks
  reg first;
  always @(posedge ck_n) first <= rst_n;
  always @(posedge c2) line_n <= first;
endmodule
