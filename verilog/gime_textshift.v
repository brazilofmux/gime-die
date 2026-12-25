// Text shift register of the 1986 GIME, columns 6-8 y 9307-11929: what goes into its seven flip-flops at the next dot.
// Read from the die (NOTES: "1986: THE OLD-MODE LINES PER ROW AND THE TEXT SHIFT REGISTER ARE READ").
// p = dots of the character ROM, p[4] = the left one. q[6] = the dot shown. load = V 17108 = V 18875, the OR2 8 12134, high = load.
// The zeros are one wire, V 16344: a tie to ground in column 8 row 9935. It feeds the first cell and the load input of the last.
// All cells: clocks V 17135 and V 17761 (pair from the dot clock, 8 11995 and 12031), clear V 17328 / V 17337 (NOR2 8 11820).
module gime_textshift (input load, input [4:0] p, input [6:0] q, output [6:0] d);
    //                                          mux: load, other input -> output         flip-flop: data -> output
    assign d[0] = 1'b0;                        // none                                   8  9307 ->  9727
    assign d[1] = load ? p[0] : q[0];          // 8 10041, 10146 -> 10181                8 10215 -> 10635
    assign d[2] = load ? p[1] : q[1];          // 6 10220, 10325 -> 10361                7 10218 ->  9800
    assign d[3] = load ? p[2] : q[2];          // 6  9832,  9730 ->  9696                7  9589 ->  9174
    assign d[4] = load ? p[3] : q[3];          // 6  9972, 10078 -> 10113                7 11509 -> 11929
    assign d[5] = load ? p[4] : q[4];          // 7 10671, 10777 -> 10812                8 10879 -> 11298
    assign d[6] = load ? 1'b0 : q[5];          // 8 11752, 11646 -> 11612                7 11440 -> 11022
endmodule
