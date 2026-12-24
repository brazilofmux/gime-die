// 1986 GIME (TCC1014 / VC2645QC): when the graphics shift register loads a new byte, transcribed from the die photos. See NOTES.md.
// Positions are metal-photo column and row. The start-up ring gives one short pulse every 8 crystal clocks; this picks which ones load.
module gime_load (
    input  wire pulse_n,        // column 2 NAND2, output 14904 (V 22583): low in counts 6 and 7 of every 8 crystal clocks (ring_taps.v); the dot clock edge in count 7 loads
    input  wire n1,             // crystal / 16; the gates see it inverted (V 23560)
    input  wire c32,            // crystal / 32, buffered (V 22643 -> row 16437 -> V 23446)
    input  wire c64,            // crystal / 64: column 3 15700-16280, buffered (V 23258). It is the INVERSE: the buffer
                                // column 2 17521 takes V 22490 = row 16261, the flip-flop's inverse output. So c64 = NOT CK/64
    input  wire [2:1] hres,     // [2] V 23413, inverse V 24238; [1] V 23709, inverse V 23530. HRES0 is not used here.
    input  wire       gfx,      // V 23496
    input  wire       txt,      // V 23623
    output wire       load      // column 5 buffer, output 20378 -> V 17231 -> column 8 9100 (inverted to row 8988)
);
    wire g16  = ~(gfx & ~hres[2] & ~hres[1] & ~n1 & c32 & c64);     // column 2 NAND6, output 17837: 16 and 20 bytes
    wire g32  = ~(gfx & ~hres[2] &  hres[1] & ~n1 & c32);           // column 1 NAND5, output 17839: 32 and 40 bytes
    wire t32  = ~(txt & ~hres[2] & ~n1 & c32);                      // column 1 NAND4, output 18082: 32 and 40 columns
    wire g64  = ~(gfx &  hres[2] & ~hres[1] & ~n1);                 // column 1 NAND4, output 18921: 64 and 80 bytes
    wire t64  = ~(txt &  hres[2] & ~n1);                            // column 2 NAND3, output 18779: 64 and 80 columns
    wire g128 = ~(gfx &  hres[2] &  hres[1]);                       // column 2 NAND3, output 20452: 128 and 160 bytes, every pulse
    wire a = ~(g16 & g32 & t32);                                    // column 1 NAND3, output 18012
    wire b = ~(g64 & t64 & g128);                                   // column 1 NAND3, output 18781
    wire en_n = ~(a | b);                                           // column 1 NOR2, output 18744
    assign load = ~(en_n | pulse_n);                                // column 3 NOR2, output 18147, then the buffer
endmodule
