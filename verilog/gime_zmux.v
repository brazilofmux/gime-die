// The nine RAM address selectors, one per pin Z0-Z8 (columns 12, 14-17). 1986 GIME.
// Z0-Z7 carry A1-A8, then A9-A16; Z8 carries A17, then A18. So a machine with 8 address pins loses only the two top bits.
// READ:     which selector drives which pin; the shared s1 and s2; the order of the data inputs in the cell;
//           processor A5 -> Z4 (low), A11 -> Z2 (high), pad to selector; A8 -> Z7 (low), A12 -> Z3 (high) but for the pad end;
//           video A3 -> Z2, A4 -> Z3 (low); A9, A10, A11, A13, A14 -> Z0, Z1, Z2, Z4, Z5 (high); A17 on Z8.
//           s2 = 1 for the processor: read from the cell's transistors (tools/muxsim86.py).
// INFERRED: the other bits, from the pattern.
module gime_zmux(
    input  wire        s1,       // column 2 14660, gime_colsel in gime_ramctl.v: 0 = row, first; 1 = column, 1 clock after RAS falls
    input  wire        s2,       // column 3 15355: NOT CK/16
    input  wire [18:1] cpu,      // A1-A12 from the pins, A13-A18 from gime_mmu.v; A0 picks the byte
    input  wire [18:1] vid,      // gime_vsum.v
    output wire [8:0]  z);
    wire [8:0] c = s1 ? {cpu[18], cpu[16:9]} : {cpu[17], cpu[8:1]};   // inputs at +35 and +105
    wire [8:0] v = s1 ? {vid[18], vid[16:9]} : {vid[17], vid[8:1]};   // inputs at +140 and +175
    assign z = s2 ? c : v;
endmodule
