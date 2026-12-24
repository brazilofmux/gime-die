// Which side of a semigraphics block is on the screen: the half-character clock z and the gate behind it. The same on both chips.
// From the die photos, see NOTES.md, "THE LEFT AND RIGHT OF A BLOCK". Positions: 1986 / 1987, metal-photo column and row.
// z is a flip-flop that takes NOT crystal/32 on a pulse once every 8 crystal clocks:
//   1986: column 1 20669, D <- V 23596, clock <- column 2 NOR2, output 16821
//   1987: 6 9092, D 9182 <- V 14416 (NOT h0), clock 9147 <- V 14804 <- 10264 <- 10404 <- V 16288 <- 10787 <- V 17059 <- 11240 <- V 18221 <- 10681
module gime_semiside (
    input  wire pulse_n,     // the load pulse, NAND2 of the ring. 1986 14904 / 1987 12 11048 -> V 19577 -> 10612
    input  wire ring,        // true output of the ring's second latch. 1986 V 23331 / 1987 13 9908: 9914 -> V 20416 -> 10751 -> V 19050 -> 10646
    input  wire c32,         // crystal / 32
    input  wire text, hres2, z,
    output wire z_clk, z_next,
    output wire left         // 1986 column 3 19927 / 1987 5 7124 -> V 12788 -> 8519 -> V 12154 -> 8589
);
    assign z_clk  = ~(pulse_n | ring);        // NOR2, 1987 11 10600
    assign z_next = ~c32;
    assign left   = ~(text & ~hres2 & z);     // NAND3, 1987 5 7104
endmodule
