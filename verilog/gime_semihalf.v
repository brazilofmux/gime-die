// Which half of a semigraphics block a line belongs to: the latch beside the row counter. The same gates on both chips.
// From the die photos, see NOTES.md, "THE HALF OF A BLOCK". Positions: 1986 column and row / 1987 column and row.
// It only works in the 12-line setting (code 110), which the CoCo 1/2 text modes always use.
// d has no clock: `d_was` is the latch's own output fed back, so this is one pass round the loop.
module gime_semihalf (
    input  wire [2:0] lpr,   // lines-per-row code after the CoCo 1/2 selector
    input  wire [3:0] row,   // row counter
    input  wire d_was,
    output wire d            // 1 = lower half. 1986 V 17343 / 1987 17407 -> V 8209 -> V 8980 -> 8206, the block selector
);
    wire code110 = ~(~lpr[2] | ~lpr[1] | lpr[0]);            // 1986 column 16, 9147 / 1987 22 18644 NOR3: 18767, 18732, 18698 -> 18663
    wire not15 = ~&row;                                      // 1986 column 11 / 1987 20 19618 NAND4: 19642, 19677, 19712, 19746 -> 19781
    wire a = ~(row[0] & row[2] & code110 & not15);           // 1986 column 8 / 1987 20 18850 NAND4: 18943, 18908, 18873, 18978 -> 19012
    wire c = ~(code110 & not15 & d_was);                     // 1986 column 8, 9235 / 1987 21 17490 NAND3: 17512, 17547, 17582 -> 17617
    assign d = ~(a & c);                                     // 1986 column 7, 8890 / 1987 21 17350 NAND2: 17372, 17442 -> 17407
endmodule
