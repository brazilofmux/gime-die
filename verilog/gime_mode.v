// 1986 GIME (TCC1014 / VC2645QC): the mode wires that steer the colours and the dot rate, transcribed from the die photos. See NOTES.md.
// Inputs are register bits in true sense. The register names are inferred: the data bits and the use match the documents,
// but no address decoder has been read. Positions are metal-photo column and row.
// The 1987 has the same gates for graphics, cres1 and attr_en, followed from the latches to the dot rate gates (see NOTES.md).
module gime_mode (
    input  wire coco,        // latch 112: D7 of an 8-bit register, taken as FF90 bit 7 (1 = CoCo 1/2 mode)
    input  wire bp,          // latch 91: FF98 bit 7 (1 = graphics)
    input  wire [4:0] ff99,  // latches 49, 68, 52, 58, 67 = D4-D0: HRES2-0, CRES1-0. Bit 2 (HRES0) makes x5
    input  wire ag,          // latch 99: D7 of the chip's copy of FF22 (1 = graphics)
    input  wire [2:0] gm,    // latches 111, 100, 103 = D6-D4 of the same register, GM2-0
    input  wire v0,          // cross-coupled pair, column 15 rows 10231-10617: set and cleared like the old SAM's V0
                             // (1 = 16 bytes per row). Named from its use; its address decode is not read
    output wire coco3,       // V 13144 / V 13156, "G" in the notes
    output wire text,        // V 22366, "J" in the notes
    output wire attr_en,     // column 13 buffer, output 10762, "C" in the notes. Also the CRES0 wire of the dot rate gates
    output wire graphics,    // V 23494 / V 24391, "M" in the notes: gfx of gime_dotrate. Its txt is a second inverse of this
                             // (column 4 inverter 16401 -> 16435, V 21662, V 22635, V 23623)
    output wire [2:1] hres,  // to gime_dotrate
    output wire cres1,       // to gime_dotrate
    output wire x5           // V 4286 / V 5239 / V 6821: the wide picture (320 pixels, 40 columns), row length times 5/4
);
    assign coco3 = ~coco;                    // the latch's own inverse output

    // column 14 rows 4889-5029, column 15 row 5306
    wire g3   = ~(coco3 & bp);
    wire g12  = ~(coco & ag);
    assign graphics = ~(g3 & g12);
    assign text = ~graphics;                 // column 2 inverter, output 18810

    // Attributes (text) or four colours (graphics). column 11 NAND2, output 12579; column 14 NAND3, output 10025
    wire cres_n = ~(coco3 & ff99[0]);
    wire not7   = ~(gm[2] & gm[1] & gm[0]);                          // column 15 NAND3, output 9008
    wire old1_n = ~(not7 & ag & ~v0 & coco);                         // column 15 NAND4, output 9290
    wire old2_n = ~(coco & ~gm[2] & ag & ~gm[1] & v0 & ~gm[0]);      // column 15 NAND6, output 9568
    assign attr_en = ~(old1_n & old2_n & cres_n);

    // 32 bytes per row and up. column 14 NAND3, output 11561
    wire h1 = ~(coco3 & ff99[3]);                                    // column 14 NAND2, output 12087
    wire h2 = ~(coco & ~ag);                                         // column 14 NAND2, output 11493
    wire h3 = ~(coco & ag & ~v0);                                    // column 15 NAND3, output 10929
    assign hres[1] = ~(h1 & h2 & h3);

    assign hres[2] = ff99[4];                                        // latch 49's true output, row 14860; no CoCo 3 gate
    assign cres1   = coco3 & ff99[1];                                // column 11 NAND2 13838 and the inverter 13766 -> 13695

    // HRES0: latch 52 inverse, two column 9 NAND2s (outputs 16531, 18693), column 14 triple inverter 17365-17483 (17454 -> 17347)
    wire h0_a = ~(~ff99[2] & coco3);
    wire h0_n = ~(h0_a & coco3);
    assign x5 = ~h0_n;
endmodule
