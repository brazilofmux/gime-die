// The nine RAM address selectors, one per pin Z0-Z8 (columns 12, 14-17). 1986 GIME.
// READ:     which selector drives which pin; that all nine share s1 and s2; the order of the four data inputs in the cell;
//           processor address A5 on Z4 and A9 on Z8, pad to selector.
// PARTLY:   A4 -> Z3, A6 -> Z5, A7 -> Z6, A8 -> Z7 (at least one link of each path not seen).
// INFERRED: A1-A3 on Z0-Z2 and the whole high half (A10-A18), from the pattern: pin k takes A(k+1) and A(k+10).
//           s2 = 1 for the processor: the sense is NOT read, only that the inputs pair up this way.
//           The video half is given as two buses because its high bits pass through gates that are not read yet.
module gime_zmux(
    input  wire        s1,       // column 2 14660: picks the half of the address, tapped from the start-up ring
    input  wire        s2,       // column 3 15355: NOT CK/16
    input  wire [18:1] cpu,      // A1-A12 from the pins, A13-A18 from the memory mapper; A0 picks the byte, not an address pin
    input  wire [8:0]  vid_a,    // the input at +140
    input  wire [8:0]  vid_b,    // the input at +175
    output wire [8:0]  z);
    wire [8:0] c = s1 ? cpu[18:10] : cpu[9:1];   // inputs at +35 and +105
    wire [8:0] v = s1 ? vid_a : vid_b;
    assign z = s2 ? c : v;
endmodule
