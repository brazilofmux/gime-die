// 1987 GIME: when the graphics shift register loads a new byte, transcribed from the die photos. See NOTES.md.
// Names are 1987 metal-photo column and row. The start-up ring gives one short pulse every 8 crystal clocks; this picks which ones load.
module gime87_load (
    input  wire pulse_n,        // NAND2 12 11048, output 11099 -> 10995: low in counts 6 and 7 of every 8 crystal clocks (ring_taps.v); the dot clock edge in count 7 loads
    input  wire n1,             // crystal / 16; the gates see it inverted (V 19522 / V 20508)
    input  wire h0,             // crystal / 32, bit 0 of the count along the line (buffer 11 7766, output 7854, V 19221)
    input  wire h1,             // crystal / 64, bit 1 of that count; the gate sees it inverted (buffer 13 4346, V 20001 -> row 7016)
    input  wire [2:1] hres,     // [2] V 20137, inverse V 19024; [1] V 20480, inverse V 20190 / V 19164. HRES0 is not used here.
    input  wire       gfx,      // V 19107, V 20424
    input  wire       txt,      // V 19190, V 20223
    output wire       load      // buffer 12 10780, output 10788 -> V 19432 -> 11099 -> ... -> 8310 -> inverter 3 8256 -> V 12816 (1 = shift)
);
    wire g16  = ~(gfx & ~hres[2] & ~hres[1] & ~n1 & h0 & ~h1);      // NAND6 11 6814, output 7051 -> V 18971 -> 7330 -> 7364
    wire g32  = ~(gfx & ~hres[2] &  hres[1] & ~n1 & h0);            // NAND5 12 7862, output 7889 -> V 20024 -> 7401
    wire t32  = ~(txt & ~hres[2] & ~n1 & h0);                       // NAND4 12 7698, output 7714 -> V 20167 -> 7435
    wire g64  = ~(gfx &  hres[2] & ~hres[1] & ~n1);                 // NAND4 13 7208, output 7373
    wire t64  = ~(txt &  hres[2] & ~n1);                            // NAND3 13 7674, output 7784
    wire g128 = ~(gfx &  hres[2] &  hres[1]);                       // NAND3 13 7384, output 7505
    wire a = ~(g16 & g32 & t32);                                    // NAND3 12 7350, output 7470 -> V 20081 -> 7855
    wire b = ~(g64 & t64 & g128);                                   // NAND3 13 7524, output 7647 -> 7889
    wire en_n = ~(a | b);                                           // NOR2 13 7838, output 7924 -> 7889 -> V 20157 -> 10961
    assign load = ~(en_n | pulse_n);                                // NOR2 12 10944, output 11031, then the buffer
endmodule
