// Both GIMEs: one of the eight processor data pin slices (the same cell on the 1986 and the 1987).
// Read from the average of all eight slices of each chip; see NOTES.md "THE DATA PIN SLICE". Coordinates: 1987, first slice.
module gime_cpuport (
    input  wire s,          // high = drive the pin (V 3613 on the 1987, row 3675 on the 1986; gime_cpurd.v)
    input  wire pin,        // what the processor or the board puts on the pin
    input  wire bus,        // the inner data bus wire D
    output wire out_en,     // the output pair is on
    output wire out,        // and what it puts out
    output wire in_en,      // the slice drives the inner bus
    output wire in          // and what it puts there
);
    // out: two NAND2 with S on both, one with D and one with NOT D
    wire dn = ~bus;                 // inverter 8803 / 8832
    wire hi = ~(s & bus);           // NAND2 8866, 8897 / 8888: 0 = pull the pin high
    wire lo = ~(s & dn);            // NAND2 8740, 8771 / 8760: 0 = pull the pin low
    // Read on to the pad on both chips: lo, inverted once, is the gate of the pull-down; hi, inverted twice, the gate of the pull-up.
    assign out_en = ~(hi & lo);
    assign out = ~hi;
    // in: three inverters, then an inverter that can be switched off
    wire i1 = ~pin;                 // 8688
    wire i2 = ~i1;                  // 8757
    wire i3 = ~i2;                  // 8792
    wire sn = ~s;                   // 8940
    wire p_on = ~s  & ~i3;          // two transistors in line: S itself on 8878, data on 8858
    wire n_on =  sn &  i3;          // two in line: NOT S on 8846, data on 8825
    assign in_en = p_on | n_on;
    assign in = p_on;
endmodule
