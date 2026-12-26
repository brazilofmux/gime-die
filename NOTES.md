# GIME die notes

## Layout
- `README.TXT` — Dropbox top-level readme (credits: Sean Riddle, Erik Gavriluk, Roger Taylor)
- `torrents/` — `1986 GIME`, `1987 GIME`, and `Tandy GIME Chip` (both together, 196 GB, 774 files). Trackerless (DHT only).
- `rom/` — `gimeraw.bin` (640 bytes, raw bits read off the 1987 die's ROM), `gimecharset.cs` (Sean Riddle's 2021-12-12 converter), `gimecharset.bin` (its output: 128 chars x 8 rows, 5 bits/row, bit 4 = leftmost), `87acid2rombits.jpg`
- `photos/1986`, `photos/1987` — 6240x4160 close-ups of die markings; `photos/misc` — whole-die shots next to a ruler, the MMU/palette RAM block, the designers' names
- `tools/` — `torrent_list.py <file.torrent>`, `fontcmp.py <vcc cc3font.h> <gimecharset.bin>`

## Die markings
- 1986: "2645 R", "TEQUILA", "TANDY", "1986", VTI logo, mask-work (M) mark
- 1987: "TORTILLA", "TANDY", "1987", VTI logo, (M) mark, "2030" + revision table (10, 20/21, 24/25, 40, 50, 60 A, 51 A, 61 A)
- Designer names on the die: J L BRUISTER, J M PRICKETT
- The dropbox `GIME86_4.JPG` was byte-identical to `GIME87_3.JPG` and shows the 1987 marking; it was dropped as a misfiled duplicate.
- Both dies are about 6 mm square. One has regular vertical stripes (looks like gate-array or standard-cell rows); the other looks less regular. Both have the same two-block structure top right: presumably the MMU and palette RAMs (`gime_mmu_pal.png`). Which die is which in `dies2.jpg`/`dies4.jpg` isn't confirmed yet.

## Font ROM (1987) vs VCC cc3font.h
123 of 128 glyphs match. VCC's table has 256 entries (12 bytes each); hi-res text looks glyphs up with the full byte (`GetFontRowCC3`), so bit 7 picks the second copy.
- 0x0D (sharp s): the ROM matches VCC's copy at 0x8D, not 0x0D
- 0x0E (A with dots): the ROM matches VCC's copy at 0x8E, not 0x0E
- 0x15 (o-slash): row 4 is `#.###` in the ROM, `#.#.#` in VCC
- 0x1C (pound): rows 5-6 are `..#.#`/`####.` in the ROM, `#.#..`/`.####` in VCC
- 0x1F (f-hook): rows 6-7 are `#.#..`/`.#...` in the ROM, `.#...`/`#....` in VCC
- VCC chars 0x00 (C-cedilla) and 0x12 draw a 9th row or a 7th column; the ROM has only 8 rows x 5 columns
Checked 2026-12-20:
- `87acid2rombits.jpg` is Sean's overlay of the bits he marked, not a die photo. It agrees with gimeraw.bin on all 64 x 80 cells (1587 ones), so it is no independent check. Layout: raw columns 0-47 on the left, 48-79 on the right, in groups of 8 columns about 33 px apart (`tools/dotmatch.py`).
- 0x0D/0x0E are settled: VCC commit 3712022 (Ed Jaquay, 2024-08-22, "to match real coco") changed only VCC's 0x8D/0x8E copies, and the ROM matches those exactly. That is independent agreement between a real machine and the transcription. VCC's 0x0D/0x0E are stale.
- 0x15, 0x1C, 0x1F: still open. VCC's 0-31 came from #147 (2023, source unknown). `tools/romcells.py` gives each pixel's raw ROM cell and its position on the overlay. Needed: `1987 GIME/ROM/87acid2romwithbits.jpg` (8 MB) or `87acid2.tif`.
Not settled for the rest: whether differences are transcription errors in gimeraw.bin or VCC errors. Check against the rombits photos, or a real 1987 CoCo 3 screen. All of this is the 1987 chip; the 1986 ROM hasn't been read yet.

## Side finding in VCC
`tcc1014graphics.cpp:604, 3697, 6876` (hi-res text, MasterMode cases 3-63) index `cc3Fontdata8x12[(ch&127)*8 + row]`, a stride of 8 into a table with 12 bytes per glyph, so they would draw the wrong glyphs. Not yet checked whether the GIME can reach those modes.

## 1986 font ROM, read from gime86acid1.tif (2026-12-20)
- Where it is: in the bottom-left memory block of the acid image (rotated 90 degrees from the metal image), the left of the two blocks; the block to its right is the SRAM (presumably the MMU and palette). The ROM spans about x 3950-8800, y 17160-19540 in acid1.
- Cell structure: 33 contact rows, 32 bright bands. Each contact has one cell above it and one below (except the top and bottom rows), giving 64 bit rows. There's a ground contact every 9th column. Left half has 57 contacts: columns 2-55 minus grounds 6, 15, 24, 33, 42, 51 = 48 bits. Right half: columns 1-36 minus 5, 14, 23, 32 = 32 bits. So 64 x 80, the same as Sean's 1987 layout.
- Bit = whether an implant box surrounds the cell. Classified by clustering each half's upper and lower cell patches separately (`tools/rom86_extract.py`); polarity and orientation were picked by best agreement with 1987 (natural orientation; the right half's upper cells have inverted polarity).
- Result: `rom/gime86raw.bin` / `rom/gime86charset.bin` (`tools/rom86_decode.py`). It agrees with 1987 `gimeraw.bin` in 5062 of 5120 bits. All 58 differences are 1986 = 1 where 1987 = 0; 28 are under a large piece of debris over the top rows (left half, columns about 38-48) and in another corner, and the rest are scattered (a cluster at rows 33-45, columns 0-6). They look like reading errors, not a font change. To confirm, re-read those cells from gime86acid2/acid3.
- So the 1986 and 1987 fonts look identical. That means 0x15, 0x1C and 0x1F now have two independent readings (Sean by hand on 1987, this machine reading of 1986) that agree with each other and not with VCC.

### Check against acid2 and acid3 (2026-12-20)
- `tools/rom86_register.py` aligns another 1986 image to acid1's ROM (rotation, flip and scale searched by FFT correlation): acid2 = 180 degrees, acid3 = 90 degrees, scale about 1.004. `tools/rom86_vote.py` trains a template on the cells where acid1 and 1987 agree and scores every cell.
- In acid2 and acid3 the debris over acid1's top rows is gone, and the cell feature is easy to see: a 1 is a dark implant edge just above (upper cell) or below (lower cell) the contact.
- Of the 58 disputed cells (acid1 = 1, 1987 = 0), acid3 sides with 1987 on all 58, every one by a clear margin; acid2 sides with 1987 on 50, and the other 8 score near zero.
- On the 4943 cells where all three 1986 readings agree, 0 differ from 1987. Every remaining cell has at least one 1986 reading that agrees with 1987. A repeated pattern (right-half column 8, lower cells) comes from the right half's grid sitting about 10 px off in acid2/acid3, on top of a divider line. It is not a real difference.
- Conclusion: no evidence of any difference between the 1986 and 1987 font ROMs. `rom/gime86raw_vote.bin` is the majority vote; given the above, gimeraw.bin (1987) is the best copy of both.

## 1986 die map (2026-12-20) — `maps/die86_map.png`, `maps/pads86.txt`
- Part number: VLSI VC2645QC ("2645 R TEQUILA" on the die), Tandy TCC1014.
- Orientations: gime86metal and gime86acid2 have the ROM and SRAM at the top right; gime86acid1 is turned 180 degrees from them; gime86acid3 is 90 degrees.
- Pinout source: Ty Sopko's revised CoCo 3 schematic (colorcomputerarchive.com, "Color Computer 3 Revised Schematic (Ty Sopko).pdf"), U6 TCC1014.
- Pads: there are 69 sites (`tools/pads86_scaled6.json`, numbered clockwise from the top-left corner of the metal image, coordinates at 1/6 scale). There are 68 pins because VDD (pin 35) is bonded to two adjacent pads (59 and 60); both are plain power cells and both carry a bond ball. VSS (pin 1) is a single pad (25).
- Pin order runs counterclockwise in the metal image: pad = 26 - pin for pins 1-26 (mod 69), 95 - pin for pins 27-35, 94 - pin for pins 36-68.
- Checks: the four video DAC cells (pads 26-29 = R, G, B, CVIDEO, pins 68-65) are unique in their layout. VSS has no I/O cell next to it. Grouping the cells by appearance (`tools/padcells86.py`) puts A4, TEST, A3 and A2 (inputs) together and apart from the Z/S outputs around them on the left side. The inputs A1/A0/IL on top look unlike IRQ/FIRQ. HSYNC/VSYNC look unlike the address inputs.
- Sides: top = A1, A0, IL2-0, IRQ, FIRQ, CPUD7-0, WE1, WE0. Right = RESET, R/W, Q, E, CAS, RAS, XTAL, EXTAL, VSS, R, G, B, CVIDEO, RAMD0-3. Bottom = RAMD4-7, HSYNC, VSYNC, A15-A5. Left = A4, Z8-6, TEST, Z5-3, VDD x2, Z2-0, S0-2, A3, A2.
- Blocks: the font ROM (64x80 = 128 x 5x8, see above) and the SRAM, two arrays each 16 words x 6 bits (8 row-decoder groups x 2 word lines; 6 columns at a 140 px pitch) = 16 MMU registers + 16 palette registers. Which array is the MMU and which the palette isn't settled yet. They sit at the top right, between the CPU data pads (top) and the video DACs (right).
- Logic: 20 vertical columns of standard cells (11 full height on the left, 9 under the ROM/SRAM on the right), with routing channels between them. This is standard cells, not a gate array: the column widths and spacing differ.
- MMU vs palette: SETTLED 2026-12-22, right = MMU, left = palette. Older text: (2026-12-20) not settled. Both arrays send their read outputs down into a shared horizontal bus (metal y about 8300-8450), and from there they cross each other. Following them by eye at full resolution of gime86metal.tif isn't reliable. Wires come in three brightness levels: bright horizontals about 180, gray horizontals about 100, verticals about 145, against a background of about 133. So separating the layers by a brightness threshold alone doesn't work (`tools/nets86.py` is a first attempt). Tracing the nets needs edge-based wire segmentation, preferably on the 50x tiles.

## 1986 50x metal frames (gime86metal50x1..15.7z)
- These are not stitched images. Each archive holds 285 raw Canon CR3 frames (6240x4160); macOS `sips` decodes them.
- The scan is a raster of 57 columns by 5 rows per archive. All 15 archives together make 75 rows, covering the whole die.
- Every row runs right to left in image coordinates, and the rows run bottom to top, so archive 1 is the bottom edge. The image orientation is the same as gime86metal.tif. Archive 1's pads match the bottom-edge pad row (A5 ... RAMD4).
- The grid is regular: at thumbnail scale (1/8 = 780x520) the column step is 604 px and the row step 408 px, so frames overlap by about 22% each way. Without fine registration, the seams in archive 1 are already clean.
- Scale: 1 metal-image px = 10.1 full-res 50x px. `tools/tiles86.py` maps (archive, frame) to metal coordinates and back.
- Thumbnails: `tiles86/thumbs/aN/`. Registration helpers: `tools/t50reg.py`. A median-image subtraction is needed before correlating frames, or the fixed pattern of the optics wins.
- The SRAM and its output routing (metal x 16300-19700, y 3000-9800) is in archives 9-14, columns 15-24 (about 200 frames).

## Open question for the die (from the ~/vcc session, 2026-12-20)
- VCC's stride-8 font lookups (tcc1014graphics.cpp:604, 3697, 6876) are dead code: they come after a return/break in the CoCo 3 text-mode cases 3-63. VCC draws nothing in those modes.
- What the die could answer: what a real GIME displays in the text-mode settings VCC doesn't cover. This means tracing the font-ROM row/column addressing and the video mode decode. The font-ROM address inputs come from the row counter and the character code. Look at the logic below the ROM in archives 9-13.

## "1987 GIME/ROM/gimeraw.bin" vs rom/gimeraw.bin (2026-12-20)
- They are not the same file. The ROM-folder copy is the top-level copy turned 180 degrees (the whole 5120-bit stream reversed), and after undoing that, 8 bits still differ. Those bits fall in chars 0x02, 0x17, 0x33, 0x34, 0x50, 0x59, 0x68 and 0x7E.
- On all 8, the top-level rom/gimeraw.bin agrees with Sean's `font.txt` and with the 1986 die (acid1 and the voted reading). The ROM-folder copy looks like an earlier, uncorrected reading.
- So the VCC font fix (vcc 0365277) is based on the right copy. `font.txt` decodes to the same 128 glyphs as rom/gimecharset.bin.

## 1987 die: the pictures fit each other (2026-12-22)
- Three metal pictures (gime87metal.jpg, gime87-8metal.jpg, gime87-9metal2a.tif) and five acid pictures. All the same way up and the same scale, about 24170 x 24110.
- `tools/reg87.py` measures each one against gime87metal.jpg on an 8 x 8 grid. 87-8: within 9 px in y and 18 in x. 87-9: within 7 and 21. acid1: within 13 and 21. The offsets change smoothly, so a smooth fit is enough. (The bottom row of 87-9 gave no fit.)
- acid1 still has its metal on. acid2, 3, 4 and 5 show the transistors. Against metal their match is weak (only the open parts fit), but the good points give the same small offsets.
- gime87-9metal2a.tif is cut short by 4460 bytes; only the last rows are lost.
- **Cell columns: 38.** Top field 14, x centres about 9517 to 20784; bottom field 24, about 3126 to 21422 (measured on acid5).
- **Vias (CORRECTED the same day):** the first list (about 3650 in the wiring channels) missed over a third: its one template came from vias whose wire leaves to one side. Now: the three pictures are merged into one (first scan viascan87.py with its one template is enough to line them up: viafit87.py, avg87.py, median after dividing by each picture's own metal level, so bare chip is 120-145 and metal 180-225 everywhere), twelve via shapes are learned from it (via87_learn.py) and scanned (viascan87b.py). Score 1.05 and up: all vias in the samples looked at; below 1.0 nearly none; about 5960 in the channels. List: maps/vias87.csv. In the cell columns, ROM and SRAM it also holds contacts, NOT checked.
- **Wires:** ridge87.py finds the centre lines, nets87.py makes the nets. Rules: a vertical wire must show bright metal between every two horizontal wires that cross it, else it is cut there; two vias close together with solid dark between them are two wires; a break is mended only over metal.
- **Self-check, channels only:** 5822 of 6046 vias (96%) join one wire on each layer. Of about 18060 wire ends outside the cells, 87% are explained (via, corner or mended break); 1721 stop at a crossing with no via and 700 are loose. Those are mostly wires broken under a crossing, corners beside a jog, and the small cell groups in the middle channel. Net and segment numbers live in the scratch folder, not in git; rerun the tools to get them.
- **THE 1987 CHIP USES THE 1986 CELL LIBRARY, at the same size.** 1986 cell pictures (cells86/templates) match the 1987 acid photos at scale 1.00 (seven types tried at five scales, all best at 1.00), and side by side the transistors, contacts and bends agree. So what is known of the 1986 pins carries over, type by type.
- **Cell map:** tools/cells87.py reads each of the 38 columns as a run of 1986 cells (acid2, 3 and 5 lined up and scored together, best sequence by dynamic programming), about a minute for all. List: maps/cells87.csv, 1996 entries, 1526 with a match of 0.5 or more, which cover 74% of the column length. Checked by eye in parts of columns 5, 7, 14 and 21 only. Tap cells (type 434) are over-counted. y is in 87acid3 pixels, up to 16 px off the metal.
- **Not in the 1986 set** (tools/newcells87.py; groups are by likeness, not read): a tall cell about 720 px high in columns 14 and 15, 8 or 9 copies; a dense gate block about 630 px high, 5 copies, columns 28 (18912, 19681-20940) and 29 (19401-20674), since read, see below; a gate block about 570 px, 4 copies, columns 19, 27, 31, 32; a cell about 610 px, 7 copies, columns 1, 5, 6, 7. Other gaps are still unsorted; one large group (117 strips) mixes different things.
- **1987 VIDEO ADDRESS PATH, READ SO FAR (2026-12-22, evening; replaces the leads further down where they differ):**
  - **The adder chain is A3 to A7, in this order:** A3 = column 29 19401, A4 = its second half, A5 = column 28 19681, A6 = its second half, A7 = the single cell, column 28 18912.
    - Carry into A3 = ground: row 19954 -> V 14869 -> row 19638 over column 28 -> supply strip; the strip has one contact missing where the tie sits (both photos).
    - Carry A4 -> A5: row 20057 of column 29 -> via (14725, 20057) -> down -> metal-1 jog to via (14690, 20232) -> column 28 20232 (photo). The tracer mixes this with the jog from row 20197 to 20232 beside it. Carry A6 -> A7: rows 20336 and 19463, V 14027 (traced).
    - The bit names come from this order plus the 1986 design (FF9F's counter gives A1-A7, the sum starts at A3); they are not followed to the pins.
  - **Pins in all five:** operand A at +25 (leaves left), operand B at +96 (leaves right), carry in at +551, sum at +307.
  - **Sums -> RAM selectors, low half, video (+175 in 1986, +188 to +197 here):** A3 row 19708 -> column 30 19130. A4 row 20370 -> V 15943 -> column 30 18676. A5 row 19990 -> V 14109 -> two-way switch column 28 18108 -> V 14195 -> column 27 20562. A6 row 20651 -> V 14052 -> switch column 27 19060 -> V 13384 -> column 27 20146. A7 row 19219 -> V 14959 -> 19671 over column 29 -> V 15579 -> switch column 30 18038 -> V 16728 -> column 31 19340.
  - **ONE SIGNAL ("E") SWITCHES SIX ADDRESS BITS (2026-12-22, night; joints looked at in the metal photo).** It enables the AND gates of A3 and A4 (column 29 20668, 20842) and is the select of four two-way switches between the adder and the RAM selectors: A5 column 28 18108, A6 column 27 19060, A7 column 30 18038, A8 column 30 17840 (A8 by elimination).
    - Its wire: V 15590 / 15604 -> bends right into the via (15628, 18241) -> V 15626 -> rows 18241 and 18031; and row 20790 over column 29 -> V 14812 / 14815 -> row 18311 -> V 13929 -> row 19255. Onward: rows 17997 and 17960 over columns 31 to 33 -> via (18627, 17960) -> V 18627 -> row 17402, an INPUT of column 34 17246 (type 126).
    - **DRIVER FOUND: a flip-flop in the TOP half, column 7 5934 (type 80) with its output inverter column 7 6262, row 6283.** So E is a clocked state, not a decode. The tracer had cut the wire at dirt marks; every joint below looked at in the photo:
      - (18627, 17960) -> up V 18627, contact to row 17402 on the way, straight on (marks at 17297, 16965 and 15797 taken for dirt: the wire is unbroken there) -> through the wide supply bus -> via (18623, 12812) -> row 12810 west -> via (17048, 12810) -> V 17053 -> via (17051, 11590): row 11590, an input of the AND2 column 10 11536; and on up, jog at 11310 to V 17005, jog at 9670 to V 16994 -> via (16994, 7191) -> row 7191 over column 9 -> V 16285 -> row 6283 over column 8 -> column 7.
      - The flip-flop: two mirrored halves, no clear seen. Clock through the inverter column 7 5846, input row 5900 -> column 8 7436 -> 9 7471 -> 10 8202 -> 11 6946, not followed further.
      - Its data (row 5937) joins row 5762 of the OAI21 column 7 5674, LIKELY that gate's output, and row 6807 of column 8 6648 (type 206), an input contact by the transistor photo. That cell's row 6772 is a wire with many latch and flip-flop clear pins, probably reset. The OAI21's other rows: 5726 -> column 7 3350, 5795 -> column 7 10299, 10473 and column 8 6737. Meaning still OPEN.
      - **CORRECTED: the NAND4 column 9 7454 does NOT drive E's clock.** I had its output at the wrong end (see the pin rule for NAND4 below); row 7471 is an input, on the same wire. The clock wire goes on to column 10 row 8202 (an input of a type 204) and column 11 row 6946, a pin of the NAND6 11 6814, where the wire on the other side goes to about eight wide gates in columns 12 and 13 (12 7226, 7819, 8029; 13 7121, 7226, 7747, 10612). Its driver is NOT FOUND.
      - The NAND4 9 7454 has inputs 7471 = E's clock wire, 7506 = the wire of column 11 7401 and 8379, 7541 = the counter's first clock, 7576 = NOT first stage; output row 7609, not followed.
      - **Rows over the flip-flop column 10 6718 (mean of 32 copies of type 40, plus photo):** 6946, 6982 and 7121 pass over it. Its pins there are 6771 (clock) and 6807 (data), reached from both sides.
    - **THE 1987 HORIZONTAL COUNTER AND CRYSTAL DIVIDER ARE FOUND (the line ends at count **113**; the "114" in the bullets below is WRONG, see "THE 1987 LINE ENDS AT 113").**
      - **Seven synchronous stages in one carry chain,** each stage's carry output (+578 of the 395 px flip-flop piece, made by an inverter) wired to the next one's +510 pin, all seven links traced: 13 4651 -> 12 6710 -> 13 6291 -> 13 5593 -> 12 5244 -> 12 4546 -> 12 3715. The first one's carry input comes from column 12 4250 (type 313, tap + inverter), probably a constant. By the position in the chain: crystal / 2, 4, 8, 16, then **h0, h1, h2**. A count is 16 crystal clocks, so four stages below h0 is right. The XOR and AND inside the cell are inferred from the chain, not read.
      - **Four ripple stages above:** h3 = column 10 6718, h4 = column 8 6004, h5 = column 7 5166, h6 = column 10 6212. h3 is clocked by NOT h2.
      - **Every bit is now traced to the wide gates:** h0 -> inverter column 11 7766 -> row 7853 -> column 10 row 7714. h1 -> inverter column 13 3964 (output 4051) -> V 20594 -> row 10856 over column 12 -> 11239 -> V 18480 / 18499 -> row 7749 over column 10 -> column 9. h2 -> an inverter at column 13 3369 that the cell map misses (output 3455) -> column 9 row 6037; NOT h2 through the inverter column 11 3088. Inferred: that h0-h2 are true and not inverted (all three use the same output and one inverter each).
      - **Decodes (CORRECTED 2026-12-23, see "THE 1987 LINE ENDS AT 113": 113, 109, 101; the low input is h0, not h1), old text:** column 9 5532 = h6 h5 h4 h1 = **114**; 9 5334 = **110**; 9 6158 = **102**; 9 6856 = **19**; 10 7628 = **15**. The 1986 jobs: 112, 109, 101, 19, 15.
      - **Withdrawn, WRONGLY (113, 109 and 101 were right):** 113, 109 and 101 for the first three, pushed earlier this night. I had taken row 7749 for h0 because that repeated the 1986 numbers. The trace says h1.
      - **End of line:** the 114 gate -> inverter 8 5498 -> flip-flop column 9 4696 -> its inverse, row 5272 -> over column 10 -> the clear ANDs column 10 5396 (h3-h6) and column 11 5218 (h1 and h2). h0 and the stages below get no clear from it and need none: 114 is even. That agrees with 114 and not with 113.
      - **Why the numbers differ from 1986:** there count 0 comes twice, so 1986 count n is step n + 1 of the line. In steps the closing gates are 102 and 110 on both chips; the end of the line is step 113 on the 1986 (112) and 114 on the 1987. The 19 and 15 gates are then one step earlier than on the 1986; a one-step delay behind them would hide that, not read.
      - **Luc Dion's scope:** picture end to sync start 6.15 / 6.71 us = 11 and 12 counts, sync 5.59 / 5.03 us = 10 and 9 counts, picture end to sync end 11.73 / 11.74 us = 21 counts on both. Those are differences: 101 -> 113 in 1986 numbering is 102 -> 114 here. The sync latch is read since, see the next bullet; one count is not explained.
      - Not settled: n77667 (column 9 6067, 6381), and with it 9 5846 (92 or later). n73380 and n77421 in the 19 gate are probably mode bits.
      - 48 copies of that flip-flop piece now: the 35 counter cells, these seven, and six in columns 0 to 3 (use not read).
      - At (17154, 6946) two wires cross and do not join: NOT h3 = rows 6807, 6946, 7300 and V 17274; the other, row 6912 and V 17154, is an output of 12 6710.
      - **E's clock is the crystal / 16 stage, 13 5593:** its output row 6003 -> V 20965 -> row 10543 -> inverter column 13 10526 -> row 10613 -> ... -> column 7 5900. So E can change once per count; WHEN depends on its data (OAI21 column 7 5674), not read.
    - **FOUR SET/CLEAR LATCHES OF THE LINE LOGIC (tools/latch87.py).** Each is an OAI21 and an OAI211 whose outputs feed each other, the 1986 design and pin map (OAI21: a +13, b +48, out +83, s +117; OAI211: s +13, reset +47, out +83, b +118, a +152). b is a strobe. Joints looked at in the photo where the tracer stopped.
      - **SYNC LATCH = column 9 5706 + column 8 5322.** Set by the 114 gate (column 9 5532, row 5550 -> column 8 rows 5549 and 5341). Cleared by the NAND4 column 8 5568 = NOT h6, NOT h5, NOT h4, h3 = **8** (row 5585 -> V 16300 -> row 5830). Output row 5411 / 5725 -> data of the flip-flop column 10 4678 (type 80), so sync is clocked once more on its way out.
      - **(SOLVED, see "THE 1987 LINE ENDS AT 113")** **OPEN, one count:** set at 114 and cleared at 8 gives 8 counts, Luc measures 9.0 (and 21, not 20, from picture end to sync end). Sync start fits. 113 and h0 in place of 114 and h1 would fit without more, but the wires say otherwise: h1's buffer (column 13 3964, output via at (20595, 4050)) is clear in the photo, the carry chain puts 5244 before 4546, and h0 having no clear needs an even line end. My earlier guess (the gate for 8 comes too late for the strobe of count 8) is **RULED OUT**, see the strobe below.
      - **THE STROBE b IS READ TO ITS SOURCE (mostly on the photos; its gates are small ones in the middle channel, not in cells87.csv).** Net V 15711 = rows 8 7227, 8 5376, 9 5796, 10 5165; -> V 16424 -> jog 12388 -> row 12542. Drivers, from the end: inverter (x 16630-16950, y 12530-12615, input row 12612) <- V 16598 <- NAND2 with both inputs tied (y 12430-12510, input row 12436) <- **NAND4 with inputs tied in pairs (x 17320-17640, y 12285-12445)**: pair 1 = row 12305 <- NOR3 with tied inputs (x 18590-18920, y 12300-12420) <- V 18930 <- NOR2 with tied inputs (y 12010-12100) <- row 12054 <- V 19516 <- row 9739 over column 12 <- **column 13 6703 = crystal/8 stage, its -18 pin**; pair 2 = V 19078 <- row 9948 over column 12 <- **column 13 6037 = crystal/16 stage, its -48 pin**.
        - So the strobe is low for ONE QUARTER OF EVERY COUNT, the second or the third quarter (which one depends on the pins' senses, inferred only), never the first. The ripple bit h3 has at least 4 crystal clocks (140 ns) to settle, so count 8 is seen in count 8.
        - The inverter column 10 5114 makes the clock of the end-of-line flip-flop (row 5133 -> 9 4746) from the strobe (row 5165).
        - Trap: the dark spots under a wide row are contacts of the layer below showing through, not joints.
      - **AFTER THE LATCH, nothing found that changes the width:** latch -> flip-flop column 10 4678 -> row 5027 -> V 17446 -> flip-flop 10 5656 (data row 5655), both clocked by row 4640 = 5618 = column 11 4818 (its source not read) -> row 6003 -> V 17930 -> row 4503 over column 11 -> V 19544 -> column 12 11658, a cell that looks like an XOR (composite sync, as in the 1986) and -> row 12054 -> V 20173 -> switch column 35 13910. A shared clock delays both edges alike.
        - Tracer error: V 19516 (crystal/8) and V 19544 (this sync wire) are TWO wires, wrongly joined at (19540, 12054). Photo.
      - **WHAT IS LEFT, narrowed (tools/hline87.py).** The two doubts named here before are checked, and the reading holds:
        - Stage order: in the mean picture of the counter cell (7 copies in metal, 21 in acid) row +578 has transistor (drain) contacts = output, row +510 has gate contacts = input. So 5244 is h0 and 4546 is h1, and the end gate is 114, not 113.
        - Gate for 8: its fourth input n75533 passes over column 9 (row 7332) to column 10 row 7225 = the true output of the h3 flip-flop, and to row 7644 of the "15" gate. So h3, and the gate first fires at 8. (h3 had been named by fit only.)
        - The model as read gives line 114, picture end to sync start 12, sync **8**. Luc: 114, 12, **9**.
        - 192 combinations of the points that are inferred (senses of h0-h2, value and moment of the clear, the clock edge of h3, set or clear seen a count late) were tried. Only 4 give 114 / 12 / 9, and all 4 have the sync latch CLEARED ONE COUNT LATE; the sense of h0 and the moment of the clear make no difference. No choice of senses alone does it.
        - So look for one count of delay on the CLEAR side only: row 5585 -> V 16300 -> row 5830 -> OAI21 column 9 5706. Not found yet. The model takes the strobe as one moment per count.
        - **Gate for 8, all four inputs now traced to flip-flops:** 5723 = V 16083 = row 6562 over column 9 -> column 10 6632, the data pin of h6 = NOT h6 (tested as a possible h0, which would have made the gate 9: it is not). 5688 = column 7 5584, data pin of h5 = NOT h5. 5654 = column 7 5623, clock of h5 = NOT h4. 5619 = h3.
        - The sync latch's OAI21 (column 9 5706) read from its transistors: a (5829) and b (5796) in series on the wide side, s (5726) alone beside them. The pin map holds; no storage or delay in the cell.
        - **(WRONG, see "THE 1987 DOT CLOCK IS READ": V 21798 is RAMD6.)** The sync flip-flops' clock, further back: column 11 4818 <- 4851 <- column 12 3560 (type 117, a driver) <- row 3385 <- row 3420 over column 13 -> row 3424 -> V 21798, right of the last column. Not followed to its source; by its neighbours part of the crystal clock's drivers.
      - **PICTURE WINDOW LATCH = column 8 4172 + 4310.** Its output n73380 is 1 outside the picture. Set at picture end by the AND2 column 8 5742 of the gates 9 6158 (102) and 9 5846. Cleared through column 7 3877. The start gates 9 6546 and 6856 (19) join in the NAND2 column 8 6824 and go on to the data pin of a flip-flop beside column 8 5234; the way from there to 7 3877 is not followed. At least one clocked step, so the start comes later than 19. That can be the missing step against the 1986 (step 20).
      - **(SOLVED 2026-12-23: this is the HORIZONTAL BLANKING latch. V 15712 is the strobe, not "picture window opens"; it is visible from 16 to 110. See "THE THIRD WIRE IS BLANKING".)** **TAKEOVER LATCH = column 7 5674 + column 8 6648; its output 5762 is the data of E's flip-flop.** Set by the NAND3 column 8 6510 = NOT h6, NOT h5, h4 = **counts 16 to 31**; row 6631 = NOT h6 by photo. Cleared when the picture window opens (n73380 = 0); while the NAND3 is still low the set side wins, so 5762 is 1 for 16 counts, 16 to 31.
        - For refresh: 16 counts a line, and A5-A8 from outside the adder with line counter bits 1 and 3 among them, is what a refresh of 16 rows per line would need. Against it: 16 to 31 overlaps the picture window. So the MEANING STAYS OPEN. (Closed 2026-12-24: it is refresh, on both chips.) The sense of E after its flip-flop is not read either.
      - **BURST WINDOW LATCH = column 8 7138 + 6928, read.** Opened by the NAND6 column 9 7208 (output 7227 -> row 7262 -> column 8 7261): NOT h6 (7436), h1 (7401), h3 (7332), NOT h2 (7295), n2185 (7366, a level from the buffer column 10 9548, not named), and 7262 -> V 16602 -> row 6737 = the takeover latch's other output, 1 when it is off (photo). First fires at **10**. Closed by column 10 7628 at **15**. So 5 counts = 10 cycles of the colour clock, the same numbers as the 1986 (10 and 15).
      - **PICTURE WINDOW, more:**
        - End gates: 9 6158 = 102 and 9 5846 = h6 NOTh5 h4 h3 h2 and row 6106, read as h1 = **94** (1986: 101 and 93). Start gates: 9 6856 = 19 and 9 6546 (h4, h1, NOT h6; three inputs unread; by the 1986 pattern 27).
        - n77667 (rows 6067, 6381), in both end gates: V 17210 -> straight on under a crossing wire at y 8390 (photo) -> V 17205 -> row 9285 over column 10 -> the inverter column 9 8500 (row 8516; input 8517 <- column 8 8832). It also feeds about eight gates in columns 11 and 12. By its place a mode bit; not named.
        - **n77667 followed further:** inverter column 9 8500 <- row 8832 over column 8 <- column 7 row 8896 = an output of **a very large cell, column 7 8050-9160** (about 1100 px, not in the 1986 set, missing in cells87.csv). A second copy: **column 8 7283-8383** (likeness 0.85 and 0.87 for its two halves). About ten rows leave it on the right (8098, 8203, 8553, 8657, 8832, 8873, 8896, 8975, 9004 ...), most of them into a bank of inverters in columns 8 and 9 (8400-9200) and from there to the mode-dependent gates of columns 10 to 12. Rows with wires on the left: 8170, 8203, 8239, 8274, 8310, 8554, 8587, 8728, 8866. The guess "decoder of mode bits" is WITHDRAWN, see next.
          - **Pins, from both copies side by side in metal** (a pin row has its own strip with a round end where no wire is attached; a wire that only passes has none). Copy 2 = copy 1 - 767. Seen so: 8064, 8587, 8694, 8728, 8834, 8866, 8900, 8975, 9004, 9148. No round end seen, so open: 8169, 8203, 8239, 8273, 8310, 8413, 8554, 8657; at least 8203 of copy 2 is a wire passing over (7436 = E's clock).
          - **It looks CLOCKED:** metal-1 verticals run down both sides inside the cell over hundreds of px (left 8140-8380 and from 8415 on, right 8215-8440 and 8480-8620), with contacts at many stages. That is how clock and enable lines look in a flip-flop or latch, not in a decoder. Two or more storage stages, not read.
          - Wires at the sure pins, copy 1 / copy 2: 8064 -> 8 7890 -> 9 7995 / none; 8587 = n70556, a wire to about eight type 56 cells in column 6 / 7 7714 and 8 9215; 8694 -> 7 7542 / 7 7786; 8728 = 7 7961 and 6 8030 / 7 7960; 8834 -> 8 8795 / none; 8866 = 6 8481 / 7 8275 and **n2185** (the level in the burst gate); 8900 -> inverter 9 8500 -> **n77667** (the picture end gates) / inverter 9 8866; 8975 -> 8 9600 / 8 8414; 9004 -> 8 8481 / 8 8762; 9148 = n72619, a line to several type 340 clock inverters in column 7 / none.
          - **READ FROM ITS TRANSISTORS: AN 8-TO-1 SELECTOR (tools/mux87.py).** Not clocked and not a mode decoder; both guesses above are withdrawn. Mean of 2 copies x 3 photos. Four selectors on s0, two on s1, one on s2, each an inverting "A or B" gate, then an output inverter; the two selects and their inverses run down inside the cell, which is what looked like clocks. Simulated transistor by transistor: over all 2048 input states no node floats or shorts and the output equals the selected input. Some joins through metal are inferred (listed in the tool); the order of the two halves under s2 is open.
          - **Pins (copy 1 rows; copy 2 = minus 767):** output 8064. Data in cell order: 8587, 8694, 8728, 8834 (one half), 8900, 8975, 9004, 9148 (other half). s0 = 9111, s1 = 8309, s2 = 8239. 8866 is NOT a pin, so the line "8866 = n2185" above falls.
          - **DIRECTION CORRECTED:** n77667 is an INPUT here (8900), not driven by this cell. It is driven by the latch with a strong inverter at **column 9 8310-8592** (inverter input is a poly wire from the latch above it; its outputs are the end contacts, row 8516, which leaves on both sides). So n77667 = the output of a latch (not a register bit, see the delay line below).
          - That latch cell has at least nine copies (likeness 0.66-1): column 9 8031, 8310, 8589; column 8 8408, 8687, 8938; column 7 7466, 7752; column 25 14787. Eight of them form the delay line below.
          - **"REGISTER BITS" IS WITHDRAWN: THE LATCHES ARE A DELAY LINE OF EIGHT.** Cell (offsets from its top): data +33, enable for N +68, enable for P +102, output +207 and +277. Neighbours have the two enables swapped, and each one's output is the next one's data, so the signal moves on by half a clock per latch:
            - T1 = 8 8687 -> T2 = 8 8938 -> T3 = 7 7466 -> T4 = 7 7752 -> T5 = 9 8031 -> T6 = 9 8310 -> T7 = 9 8589 -> T8 = 8 8408. All seven links seen: 8693 -> 8972; 9215 -> 7820 -> 7714; 7471 -> V 14887 -> 7785; 8026 -> 7959 -> V 16597 -> 8063; 8308 = 8343 (one piece of metal); 8586 = 8622 (same); 8866 -> V 16163 -> 8656.
            - Enables: V 16597 joins 8098, 8412, 8657 and 8900, i.e. T5 N, T6 P, T7 N and the driver, as an alternating chain needs.
            - Clock: **column 9 8894-9250 is ONE large two-phase driver,** not three type 365 cells. Outputs rows 8900 and 9250, input row 9111 -> over column 10 (9112) -> column 11 3560, output side of a type 117 clock driver. Which clock is not read; the crystal clock uses drivers of this type. **(READ since: the crystal's input buffer, see "THE FIRST LATCH OF THE COLOUR PHASE LINE".)**
            - Input: T1's data 8936 -> jog -> row 8964 over column 9 -> V 17230. Source not read.
            - **(WRONG: n77667 = NOT h1, see "THE 1987 LINE ENDS AT 113". The metal between the two is a dead stub.)** So **n77667 = T6**, a timing signal and not a mode. The picture end gates 102 and 94 are then open only in a part of their count. To be used when the sync count is taken up again.
            - The ninth copy, column 25 14787, is not part of the chain as far as seen.
          - **What the selectors pick, in cell order:** copy 1 = (8587 not placed), T3, T4, T5, T6, T7, T8, T1 (the last by its row only). Copy 2 = T2, T3, T4, T5, T7, T8, T1, T2. So each selector picks one of the eight delays by a 3-bit number.
          - **(THIS ENTRY IS WRONG, 2026-12-23: the selects ARE colour bits D0, D1, D2; the first guess, hue, was right. See "THE 1987 COMPOSITE IS READ".)** ~~THE SELECTS ARE NOT COLOUR BITS~~ The old text:
            - **s2 = NOT h2:** V 18275 -> jog at y 8050 -> V 18300 -> via (18302, 7645) -> row 7645 = the output net of the inverter column 11 3088.
            - s0: V 18202 -> via (18203, 5932) -> row 5932 over column 11 -> via (19445, 5933) -> V 19448 -> jog at y 7225 (in lower metal, the row above it is another wire) -> V 19466 -> via (19458, 8134) -> column 12 8133, and on down to 8471.
            - s1: row 6807 over column 11 -> via (19593, 6807) -> V 19600 -> via (19600, 8205) -> column 12 8203, and on down to about 8440.
            - So s0, s2, s1 are three neighbouring inputs (8133, 8168, 8203) of column 12 8068 (type 258), and s0 and s2 (s1 likely) meet again at column 12 8278 (type 124). LIKELY the three low bits of the horizontal count in one sense, h0 h1 h2; the drivers of s0 and s1 are not read.
            - If so, the chosen tap changes with every count and repeats every 8 counts. What that is for is open.
            - Two traps on the way: the via (19422, 7225) belongs to V 19422 (net of column 11 4083), and the via (19437, 7295) starts a wire that only goes down. Neither is s0.
          - **CHAIN INPUT FOLLOWED TO A CLEAR LINE. (WRONG: the driver's input is row 9669, not 9737, and the line is crystal/8. See "THE PHASE LINE TAKES CRYSTAL/8".)** From the end:
            - T1 data <- row 8964 <- V 17230 (a long wire, y 8249 to 12165) <- row 9808 = output of the large driver column 10 9650-9808 (its three output vias seen; same style as the clock driver in column 9). Column 25 19989 looked like a second driver in the net data; on the photo the row ends at a via before the cell.
            - Driver input: row 9737 -> V 17509 -> row 10124 = net n75778 / n80609. The same net is on the clear pins of the flip-flops column 9 9914 and 10630, column 8 9236, column 11 10072, column 12 10212, and is the second input of the clear gate of h1 and h2 (column 11 5218; the first is the inverse of end-of-line).
            - n75778 = **OR2 column 9 11258** (output 11275) of two wires:
              - row 11345 = n83419: goes to select pins of two-way switches in columns 34 and 35, one of them the composite sync switch 35 13756. LIKELY the test mode line.
              - row 11310 = V 16968 = **n77010**, the clear line of the line logic (second input of the h3-h6 clear gate column 10 5396, clear pins in columns 6 to 9).
            - (CORRECTED: n77010 is TWO wires, see the false join below. The inverter column 9 6474 does not drive the clear line; what drives V 16968 is open again.) **(SOLVED: the chip's reset, see "FROM THE COLOUR BITS TO THE PALETTE".)**
          - So the line carries NOT(clear OR test), LIKELY a reset, active high.
          - **LATCH PINS PROVED (tools/latch85.py).** Types 85 and 90 are one latch, mirror images (mean pictures of 47 and 78 copies), and the circuit is the 1986 one. Simulated over all 16 cases: no shorts, Q = D while C = 0, holds while C = 1, clear is active LOW. Two joints through metal are inferred.
            - Rows in type 85: **D 14, clear 120, NOT Q 222, Q 292 (CORRECTED 2026-12-23: 292 was recorded as a second NOT Q)**, inner Q node 188. In type 90 the row is 298 - y.
            - **Rows 48, 84, 154 and 188 are passing tracks:** a wire there nearly always leaves on both sides (`tools/occ87.py`, 125 cells), and copies with no wire show no strip in the cell. So a wire on row 188 is NOT the latch output, only passing over.
          - **The wire on several data pins is a CPU DATA BIT (LIKELY):** n77411 = n80200 = n80969 = row 14993 = n87851 goes to D of column 31 17746, column 32 16898, column 34 14044 and 14978, column 37 15536, in groups with three different clear wires (n75804, n79383, n83300). It only PASSES over column 33 17087 and column 35 14993. It has nothing to do with n77421.
          - **n77421 IS NOT A RESET. IT IS x5, "320 PIXELS WIDE", and its driver is found.** Three independent uses agree:
            - It is V 19563, the wire already named x5 in the row step adder (columns 35-37) by the arithmetic and by the ROW32 test on real chips.
            - Start gate 19 (column 9 6856, wide picture) takes it directly, row 7124.
            - Its inverse (inverter column 9 6474 -> row 6528 -> V 17012) goes to row 6597 of the start gate column 9 6546 and row 6142 of the end gate column 9 5846 = 94, the two gates of the NARROW picture. So 9 6546 has one unread input less.
          - **FALSE JOIN behind the reset reading:** at (16968, 6143) row 6143 only CROSSES V 16968. The mark there is dirt: no dark hole and no ringed pad as at (17010, 6145), (17010, 6528), (17010, 6597). V 17012 (NOT x5) and V 16968 (the clear line) are two wires.
          - **Driver of x5 = AND:** NAND2 column 35 14838-14938 (inputs rows 14853 and 14922, output 14887) -> row 14957 -> double inverter 14942-15044 -> row 15030 -> V 19558. (The cell map calls these 256 and 361.)
            - Row 14922 = **the TRUE output, Q (corrected; was "inverse output")**, of the latch column 36 14988 (cleared by n83300). By use it is the 320-pixel bit, FF99 D2: LIKELY. **CONFIRMED as D2 by the data bus, next entry.**
            - Row 14853 = **the CoCo 3 mode bit, VERY LIKELY (FF90 D7).** Route, joints looked at: -> V 19648 -> 15481 -> 15516 over V 18653 -> 14189 over column 33 -> V 18118 -> 14050 over column 32 -> V 17481 -> 13666 over column 31 -> V 16516 -> 13387 over column 30 -> V 15907 -> 16879 over column 29 -> V 14756 -> 13563 over column 28 -> 13598 -> V 13878 -> row 13773 = the inverse output of the **latch column 27 13686**. (Corrected: row 13703 is Q, on its own wire V 13776; the two are not joined, seen in the photo.)
              - It is the select of exactly SEVEN two-way switches: column 28 13554, 29 16872, 30 13370, 30 15256, 34 15280, 34 15490, 34 15838. At four of them one input is the inverse output of a register latch; 34 15280's output goes to a gate beside a start address flip-flop. The 1986 has seven such switches for SAM F0-F6.
              - Data of the latch 27 13686: row 13983 -> V 13145 -> 14018 = n68397, shared with the latches 27 14104 and 27 16174: one CPU data bit. **CONFIRMED as D7 by the data bus, next entry.**
            - **Polarity SOLVED (2026-12-23):** mode = NOT Q, width = Q, and with a TRUE data bus both fit the documented bits (FF90 D7 = 0 in CoCo 3 mode, FF99 D2 = 1 for the 320 widths). What follows is the old, wrong reading: both levels come from INVERSE outputs. With a true data bus that fits the mode bit but not the width bit, with an inverted bus the other way round. Each may have its own inverter before the latch.
          - (Withdrawn: "n83139 also drives column 37 15222 ... may pulse". It is a steady register level. Also false: row 15342 / 15377 is not part of it; it steps down at (19645, 15360) and is another wire.)
          - **THE CPU DATA BUS OF THE 1987, FROM THE PINS TO THE LATCHES (2026-12-23).**
            - **Pads (`maps/pads87.txt`):** the order round the die is the 1986 one. Anchors: the four large analog pads at the top (R G B composite), two VDD pads side by side at the bottom, eight pads on the left with three wires each (CPU data, D0 at y 5860 to D7 at y 13650), below them two open drain outputs with one wire (FIRQ, IRQ), above them WE1 and WE0 with two. All 68 pins fit. New against the 1986: a second VSS pad, and two extra pads in corners.
            - **Data port block, x 3000-3600, y 8650-11700** (not in the cell map): eight equal slices, 380 px each, D0 at the top. Exit rows 8840, 9217, 9598, 9975, 10355, 10738, 11118, 11495 to one vertical each: **D0 V 3842, D1 V 3814, D2 V 3787, D3 V 3759, D4 V 3730, D5 V 3702, D6 V 3673, D7 V 3645.** They pass the palette and mapper memories on the way.
            - Middle channel, left part / after the staircase at x 5400-5950 (all vias and bends seen): D0 12367 / 12712, D1 12002 / 12063, D2 12223 / 12455, D3 12037 / 12159, D4 12107 / 12224, D5 12144 / 12295, D6 12333 / 12685, D7 12260 / 12487.
            - **D7** -> V 7727 -> 13702 -> latches 20 13416 and 21 14114 -> 14404 -> 14158 over 22 -> 14123 over 23, 24 -> 14088 over 25 -> 14016 over 26 -> **27 13686 (mode bit: FF90 D7)**, 27 14104, 27 16174. From the net data, joints at the steps looked at.
            - **D2** -> V 16390 -> latches 30 13590, 31 13346, 31 13766 -> V 17156 -> 32 17840 -> V 17886 -> 33 17352 -> 17367 over 34, 35 -> V 20048 -> **36 14988 (width bit: FF99 D2)** and column 36 15516. All joints seen from column 31 on.
            - D6 -> V 12191 -> 26 13336 and 25 14288. D4 -> V 11526 / 11534 -> 25 13336 and 24 19700 (net data, not all looked at).
            - **FALSE JOIN: net n30652 is D1, D3 and D4 together, plus the delay line's driver.** Nothing said earlier about n30652 feeding "many cells in c0, c24, c25" holds for the delay line.
            - The strobe pairs: type 340 is two inverters in a row (input row +36), one beside nearly every latch, making both phases. Latches on one strobe form registers of up to eight (columns 2-3; column 4; columns 32-33). FF numbers still to be read.
          - **DATA BUS, PART TWO: branches up into columns 0-8, and a new cell (2026-12-23).**
            - The net data missed several branches off the middle channel. Seen on photos: D1 (9268, 12063) up to row 10755; D3 (9299, 12159) up to 11627; D4 (10086, 12225) up to 11627; D5 (10818, 12291) up to 11627; D6 (11508, 12683) up to 10475; D2 (14656, 12451) up to 11580; D7 (15706, 12484) up to 11340, its row 12487 runs on under the bends at x 9200-9490; D0 (15492, 12712) up to 11381, over columns 7 and 6, then up at V 13817, row 11235.
            - **(WRONG, corrected in "ALL SEVEN F BITS": row 12162 IS D3, the via at x 9296 is a branch in the middle of the row.)** Row 12162 from x 9312 on is NOT D3 (D3 ends at 9296). **D5 going down:** V 12156 / 12167 ends at the via (12163, 16742) and goes left on row 16742. The via (12133, 16703) and V 12141, row 17126 (an OR2 output, column 25 17104) are another wire.
            - **New cell, 680 px, exactly six copies** (`tools/bigcell87.py`; next best match on the whole die 0.50 against 0.67-0.95): column 0 10090 and 10960, column 1 9910 and 10960, column 2 10960, column 3 10468 flipped. The flip-flop piece at the top is the one the counters use; the end with the data wire (+665) has the widest transistors. By form a register bit with a bus driver: LIKELY, not proved from transistors.
            - **Data bits of the six:** column 0 10090 = D1, column 0 10960 = D3, column 1 10960 = D4, column 2 10960 = D5, column 3 10468 = D6. **Column 1 9910 is OPEN (SOLVED: D2, see "D1 AND D2 SORTED OUT"):** row 10580 over column 2 -> V 11470 -> 10685 over column 3 -> V 12325 -> 11272 over column 4 -> V 13005 -> 11417 over 5 and 6 -> V 14596 -> 11025, ending on the column 7 cell below. Not joined to D0, D2 or D7 anywhere seen.
            - Because of D6 these are not simply the six interrupt bits of FF92/FF93. **SOLVED in the next entry: the text dot shift register.**
            - **Cells of about 180-200 px not in the map** look like the driver end alone, wire at about +150: column 7 11432 (D2) and 10874 (the open bit), column 8 11190 (D7). More gaps of that size in columns 7 and 9.
            - Most latches of columns 27-37 and 2-4 are NOT yet tied to a data bit. A least-cost search over the wire graph (`tools/graph87.py`) gives no clear winner for them, so nothing is claimed.
          - **THE SIX NEW CELLS ARE THE TEXT DOT SHIFT REGISTER, WITH DRIVERS ONTO THE CPU DATA BUS (2026-12-23).**
            - **Cell, read from transistors (six copies averaged, `tools/textcell87.py`), offsets from the starts given above:** starts at about -50. Two-way selector of two switchable inverters: select row -35, load input row +4, shift input row +73. Flip-flop: clock phases +178 and +248, +387 one more shared wire (by position the clear, not proved). +527 = output to the next cell. Last 90 px = tristate driver: enable +631, bus +666. NAND2(A, B) gates the P output transistor; B and NOT A gate two N transistors in series. B = 1: bus = A. B = 0: both off. PROVED. A comes from the flip-flop; its polarity is not worked out.
            - Shared by all six (wires followed): select, both clock phases, +387, enable.
            - **Chain:** column 0 10090 -> column 1 9910 -> column 0 10960 -> column 1 10960 -> column 2 10960 -> column 3 10468 -> NAND column 4 10350.
            - **The block x 3200-8000, y 3000-8300 is the font ROM. Exactly five wires leave its left side** (rows 3872, 4151, 5017, 7017, 7923; the sixth candidate, 6391, stays inside). Followed round the ROM's lower edge, through column 0 to the load inputs: 7923 -> column 0 10090 (D1), 7017 -> column 1 9910, 5017 -> column 0 10960 (D3), 4151 -> column 1 10960 (D4), 3872 -> column 2 10960 (D5). Five dots, five cells in chain order: PROVED as the text dot register.
            - Column 3 10468 (D6) loads from column 2 10862, not from the ROM; meaning not read. The flip-flop column 2 10266 is on the same clocks and clear; use not read. **(It is the D0 cell, first in the chain.)**
            - Column 1 9910 must be bit 2 by its place, but its bus wire has not been seen to join D2: OPEN. **(SOLVED: it is D2, see "D1 AND D2 SORTED OUT".)**
            - **What it means:** the 1987 can put the text dots on the CPU data bus. The 1986 notes on this register have no such drivers (not searched for there). A factory test of the font ROM would be a natural use: GUESS.
            - **Enable wire:** V 11421 -> row 12255 -> V 20321 -> row 15761 over column 35, then an INPUT of the NOR3 column 34 15712 (WRONG: 15830 is an input, the output is 15726; see the twin enable entry below). Its driver: next entry.
          - **WHAT SWITCHES THE TEXT DOT DRIVERS ON (2026-12-23).**
            - **Driver = AND2 column 36 14662** (inputs 14679 and 14749, output 14783; two-stage output seen in the acid photo). 14783 -> via (20324, 14783) on V 20321 = the enable wire. Other loads: NOR3 column 34 15712, and a branch at the top, row 10370, to columns 2 and 3 (not read).
            - **Input 14749 = Q (CORRECTED, was NOT Q; every "NOT Q of latch 37 16026" below is the same mistake) of latch column 37 16026** (row 16040 -> V 21014). This level also goes to rows over columns 33-36 with many NAND/NOR gates (35 14732, 35 14242, 36 14208, 36 14034, 33 13440; which are pins and which only pass is not checked). **(CORRECTED 2026-12-26: this input is the RESET, not FF91 D1, see "Modes, row end and the letters".)**
              - Latch data = AND2 column 37 15850 of row 15935 (V 21200, the data wire shared with latches 37 15536, 34 14978, 34 14044, called a likely CPU data bit above) and row 15866 (V 20989, a level with many loads). Clear row 16215 = V 21081, shared with latches 37 15536 and 37 16536. So by its wiring a REGISTER BIT THE CPU WRITES: LIKELY. Which register: OPEN.
            - **(WRONG for the enables, see "THE R/W WIRE IS JOINED TO ITS PIN, 1987": rows 14679 and 14887 are R/W, not PH.)** **Input 14679 (WRONG: "Q of flip-flop column 22 17892", +73 is a clock input there; the source is the AOI21 column 24 16792, next entry):** 14679 -> V 20179 -> 16250 over 35 and 34 -> bend at x 18901 -> 16320 over 33, 32, 31, 30, 29, 28 -> V 14112 -> 15833 over 27 -> V 13247 -> 15973 over 26 and 25 -> V 11140 -> 16916 over 24 -> V 10138 -> 17685 over 23 -> V 9390 -> 17965. Vias seen at 14112, 13247, 11148 and 11140; the rest net data. 
            - **So the TEST pin does not switch the drivers directly.** What it is for: OPEN, see the next entry. A register bit in the path speaks against a factory-only feature; the guess in the entry above is weaker now.
            - **Traps met:** the tracer joined V 14112 and V 14113 (two vias, 15798 and 15833, 35 px apart); "column 27 15758 type 313" in the cell map is really two supply taps with passing rows, no inverter; the counter stage at column 30 15645 has nothing to do with this.
            - Pins from averages: NOR3 type 259 upright, inputs +9, +42, +78, output +112. Counter stage = 300 px of carry logic + the 416 px flip-flop; about 30 copies of the carry part found, not in the cell map.
          - **(WRONG for the enables, see "THE R/W WIRE IS JOINED TO ITS PIN, 1987": rows 14679 and 14887 are R/W, not PH.)** **SECOND INPUT OF THE TEXT DOT ENABLE, CORRECTED (2026-12-23): called PH here. PH IS THE PICTURE/BORDER SWITCH, see the next entry.**
            - **PH = output of AOI21 column 24 16792** (row 16916, +124; type 252 averaged from its 3 copies): PH = NOT(A AND B OR C). A = +19, B = +54, C = +89.
            - A = row 16811 -> V 10140 -> 16462 (over the tap in column 23) -> V 9168 -> 17057 = output of NAND6 column 22 16816. NAND6 upright: inputs +31, +66, +101, +136, +171, +206, output +241 (agrees with the flipped copy 9 7208, output +19). At least two of its six inputs end at +90 of NAND2s (column 23 15954 and 16198), so it does not look like a plain address decoder; not proved either way.
            - B and C = rows 15869 and 15939 of the cell column 25 15850-16020 (not in the map; two gates, its two outputs or inputs not sorted).
            - Loads of PH: AND2 column 36 14662 (the enable), a clock phase of flip-flop column 22 17892, an input of NAND8 column 23 17666.
            - **So: text dot drivers on = PH AND NOT Q of latch column 37 16026.** Neither the TEST pin nor a stored test flag is seen directly in it.
            - **The switchable driver is a library part, not something special to the text register.** Flip-flop column 22 17892 (type 19) has the same last 200 px, read in the photo. Pins there: clock phase +73, output +422, driver enable +527, driver output about +596. Its enable is the wire V 7644, which is also the clear of latches 20 18050, 20 17222, 21 17736, 21 18234, 21 20180: high whenever the chip is not in reset, so there the driver is simply always on. **A switchable driver alone does NOT show that the CPU can read something.** Type 19's 13 copies are a mixed lot in the cell map.
            - What still speaks for the CPU data bus: the wires on +666 of five of the six cells lead to the data port block at the pads (D1, D3, D4, D5, D6).
            - **Clock of the text register** = V 10027 -> inverters column 1 10736 / 10808 -> both phases. The same wire is on the clock pins of the flip-flops 0 7940, 0 8568, 1 8726, 1 9232, 2 9110. Not joined to the enable or to PH.
          - **(The latch reading stands; that it feeds the text dot enable is WRONG.)** **PH = THE 1987's PICTURE/BORDER LATCH, HIGH OUTSIDE THE PICTURE (2026-12-23). The text dot enable does not depend on a CPU read.**
            - Same circuit as the 1986 one ("The three frame latches"): two cross-coupled AND-OR-INVERT gates with one strobe.
              - PH = NOT(q OR strobe AND first), column 24 16792 (AOI21).
              - q = NOT(PH OR strobe AND end OR row 16009), column 25 15850 (AOI211, read from the photo; not in the cell map, 170 px). Its rows: 15869 strobe, 15904 end, 15939 output q, 15973 PH, 16009 not followed (reset in the 1986).
              - Strobe = V 11508, shared by both; its source not followed.
            - first = NAND6 column 22 16816, end = NAND6 column 25 16024 (flipped, output row 16043). Each is fed by gated NAND2s as in 1986.
            - **Which is which, from two decodes followed gate by gate:**
              - 4 (column 22 14870, row 15032 -> V 9306 -> 16113) -> NOR2 column 23 16094 -> 16183 -> V 9412 -> NAND2 column 23 16198 -> V 9381 -> column 22 16816. In 1986 high part 4 occurs only in first lines (64 and 68).
              - 14 (column 24 16232, row 16253 -> V 11003 -> 15939) -> NOR2 column 24 15884 -> 15973 -> V 10418 -> NAND2 column 24 16094 -> 16183 -> column 25 16024. In 1986 low part 14 occurs only in an end line (238).
              - The other paths were not all followed, so the 1987 line numbers themselves are NOT checked against the 1986 table.
            - Earlier doubt resolved: the six inputs of column 22 16816 are the per-setting NAND2s. The tracer's links from them to counter bits (rows 16045, 16114, 16533, 16917) run on through neighbouring cells and are not trusted.
            - **So the text dot drivers are on = outside the picture AND NOT Q of latch column 37 16026: for whole stretches of lines, with no address and no read in it. A deliberate "read the font" port is RULED OUT by that.**
            - **CONTRADICTION, OPEN:** drivers on through the border would fight the CPU on its own data wires. So one of these is wrong or incomplete: that +666 really joins the CPU data wires, which pin is the enable, or what the latch bit does. Recheck +666 first. Do not publish any readback claim.
          - **THE TEST LINE IS FOUND, AND THE BUS WIRES OF THE TEXT DOT CELLS ARE RIGHT (2026-12-23).**
            - **+666 rechecked on the photo for D3 and D4:** pad-side row 12159 / 12224 -> vias (9285, 12155) / (10070, 12220) -> straight up over the supply bus -> row 11627 -> the cell. Clean joints, no misjoin. Both wires pass through the cells and go on. D4 -> V 10761 -> 11312 -> V 11395 -> row 11557 = data pin (+287) of latch column 3 11270; D5 -> V 11480 -> 11522 -> V 12326 -> 11452 -> V 12796 -> row 11556 = data pin of latch column 5 11260. So this is the bus registers are written from. That suspect is cleared.
            - **TEST pad (17388, 22820) -> V 17090 -> row 21745 -> V 18890 -> via (18890, 20885) -> row 20889 = input of a buffer, column 34 20656 (type 117). Its row 20718 -> via (19490, 20707) -> V 19490 -> jog at y 20045 -> V 19478 / 19473 / 19477.** All seen on photos except the inside of the buffer. This is the wire called n83419, "LIKELY the test mode line", above: CONFIRMED.
              - Known loads: select pins of the output switches in columns 34 and 35, the composite sync switch 35 13756, the OR2 column 9 11258 ahead of the delay line.
              - (**CORRECTED 2026-12-24: the line rests HIGH in normal use, test = low; see "THE TEST PIN RESTS HIGH".**) Sense: high = test. INFERRED from that OR2 (if it rested high, the flip-flops cleared by it could never run), not from the buffer's transistors.
            - (**CORRECTED 2026-12-24: the line rests HIGH in normal use, test = low; see "THE TEST PIN RESTS HIGH".**) **L = NOT(test)** = inverter column 35 15046 (input row 15098 <- via (19470, 15092) on the test line; output row 15063; read from the photo). L is the wide level on V 20989.
            - **So the latch column 37 16026 stores (data wire 14993 AND NOT test).** AND2 column 36 15430 does the same for latch column 37 16536 with another data wire (V 20958; CORRECTED: it is D2, row 15514). Latch column 37 15536 takes 14993 without the gate. In test mode both gated bits are forced to 0. (WITHDRAWN: that this turns the text dot drivers on and fits a factory test. The enable uses Q, so test mode turns them OFF.)
            - **STILL OPEN:** in normal use the bit is whatever is written, and 0 would also turn the drivers on. Then they would fight the CPU in the border. So either the bit's meaning or strobe is not what it seems, or the enable pin / the AND2's inputs are misread. Next: strobes of latches 37 15536, 16026 and 16536 (type 340 pairs 37 15430, 16352, 16442) -> register number; then the +631 pin again on one single cell instead of the average.
          - **THE DATA WIRE OF THE TEXT DOT ENABLE'S LATCH, FOLLOWED WEST: IT MAY NOT BE A CPU DATA BIT (2026-12-23).** Unfinished.
            - **Strobes:** latches column 37 16026 and 16536 share one: V 21134 <- row 16180 (passes the inverter 36 16152) <- V 20210 <- 16493 over column 35 <- V 19389 <- 16423 over column 34, column 33 not looked at; west of it the row may go on as 16424 over column 32 (not checked) -> V 17886 -> 16285 over 31 -> V 16667 (16297-16911). Latch 37 15536 is on another, V 21156 / 21158. So 15536 belongs to a different register. Neither strobe followed to a decoder.
            - **(CORRECTED 2026-12-23: this route contains TWO FALSE JOINS, at row 17087 and row 10821. It is three wires. 14993 is CPU data bit 1, see "14993 IS D1" below.)** **Wire 14993 / V 18858 (called d here):** same-layer bend at (18858, 15552) to V 18821 (the net data stopped there) -> 17087 over 33 and 34 -> V 19421 -> 12905 -> V 17910 -> 10821 over 10 and 9 -> V 16483 -> 10439 over 8 -> same-layer bend at x 15560 up to 10404 -> over 7 -> V 14468 -> jog at y 9600 -> V 14442 -> 9357 over 6 -> V 13705 -> 9148 over 5 -> V 13080 -> 9078, the select pin (+10) of the two-way switch column 4 9068 -> V 11993 -> V 12015 -> 9393, a row at the NAND5 column 3 9244. Also row 9078 back over 5 -> V 13552 up to y 6956, where it probably bends on (not settled). Branches seen: 13526 at column 35 13348, 11065 at the AND2 column 10 11050. The bends were seen on photos, the other joints mostly net data.
            - It meets none of the eight CPU data verticals on this way. A switch select and gate inputs are odd company for a data line. So "CPU DATA BIT (LIKELY)" for 14993 and "a register bit the CPU writes" for latch 37 16026 are both **WITHDRAWN to OPEN**. If d is an internal state, the latch may hold a sampled copy of it, and the bit need not be under program control at all.
            - (CORRECTED: V 20958 is address pin A13 and only passes over the AND2; the latch holds D2, see the twin enable entry.) The other gated wire (latch 37 16536): V 20958 -> 15482 -> V 20154 -> 15621 over 35 and 34 -> V 18685 -> 15866 over 33 -> further west, not settled.
            - **Enable pin +631 checked on one single cell (column 1 10960), photo:** row 11591 meets the contact whose poly is the upper gate of the N driver pair. Same as the average: high = driver on.
            - **OPEN, unchanged:** why the drivers do not fight the CPU in the border. Next: d's driver (from V 13552 upward), then what this latch samples.
          - **WIRE d IS A TIMING SIGNAL OF THE CHIP, NOT A CPU DATA BIT. ITS DRIVER IS FOUND (2026-12-23).**
            - **(CORRECTED: the wire called d here is not driven by 3 9244 and is not NOT K; V 13552 / V 13671 / 6041 is yet another wire. See "PALETTE SELECT SOLVED". The E pad result stands.)** **d = NOT K.** Rest of d: V 13552 -> jog hidden under row 6949 -> V 13671 -> 6041 = input of the large inverter column 5 5858. Driver of d: the large inverter column 3 9244, output row 9393, input row 9427.
            - **Type 156 is a LARGE INVERTER, not a NAND5** (photos of column 5 5858 and column 3 9244): five gate fingers tied to one wide poly plate. Input row +182 (contact to the plate), outputs +5, +78, +145. It repeats d at column 5 5858 (out 5936) and column 35 13348 (out 13422). Earlier entries that call a type 156 a NAND need a recheck.
            - **K** = row 9427, across columns 4 to 6 (CORRECTED: west of column 3 row 9427 is neither K nor NOT K but the palette select, see "PALETTE SELECT SOLVED"). West: via (9963, 9424) and a corner to row 9390 -> select pins of three two-way switches in column 0 (9186, 9396, 9606). East: 9461 over 6 -> V 14664 -> 9776 over 7 -> V 15711 -> 9985 over 8 -> V 16314 -> 11659, and 12388 down into the lower columns (**CORRECTED: not at V 11114, there is no via there**; see the strobe generator entry below).
            - **Driver of K = large driver column 9 11500-11660:** output row 11659 (three vias side by side), input row 11519 <- via (16598, 11519) <- V 16602 <- row 11136 = Q of **flip-flop column 9 10630** (upside down; Q by the pin rule, 70 px inside the inverse output at about 11205). Two inversions in the driver are read from its shape, not simulated.
            - That flip-flop: data row 10718 = V 16344 = Q (row 9740) of flip-flop column 8 9236, so it is one stage of a shift chain; clock row 10682 <- V 17061 <- NOR2 column 9 10422; clear row 10926 = output of the OR2 column 9 11258 (clear OR test). What the chain counts and how often K changes: READ 2026-12-24, see "WHERE E AND Q FALL".
            - **(This withdrawal was itself wrong: 14993 IS a CPU data bit, D1.)** **WITHDRAWN:** 14993 as a CPU data bit; latch column 37 16026 (and by the same wire 37 15536, 34 14044, 34 14978, 32 16898, 31 17746) as register bits written by the CPU on the strength of that wire. These latches take a sample of a timing signal.
            - **For the text dot enable:** on = outside the picture AND NOT(sample of d, forced to 0 by test). In normal running the second term follows a timing signal, so the drivers need not be on for the whole border. Whether they are off when the CPU uses the bus is OPEN: see the pin E entry below (strobe V 21134).
            - Nothing in the path is under program control so far.
          - **THE CPU CLOCKS E AND Q ARE FOUND, FLIP-FLOP TO PAD (2026-12-23).** (Pin E here, not the row-start signal called E elsewhere in these notes.)
            - **Q pad:** row 2231 -> V 5015 -> row 2766 -> V 8842 / 8848 -> row 9969 -> jog -> row 9918 = output (+80) of the large inverter column 0 9838. Its input row 10022 -> corner (11555, 10022), hidden as it runs down over V 11561 to row 10299 -> over column 3 -> V 11994 -> 10370 over column 4 -> V 12909 -> 10754 -> V 13791 -> 10824 -> jog -> (15452, 10853) -> row 10858 = output of the large driver column 8 10700-10860, input row 10718 = Q of the flip-flop **column 8 9236**. Every corner looked at in the photo.
            - **E pad:** row 2228 -> V 8601 -> 2280 -> V 8877 -> row 9290 -> V 10000 -> row 9393 -> jog at 10815 -> 9357 over column 2 -> jog at 11545 -> row 9322 = second output (+78) of the large inverter column 3 9244. So **the western part of wire d (NOT 14993, which is another wire) is the E pad's input**, K is its inverse = Q of the flip-flop **column 9 10630**.
            - In both pad cells one wire goes to the gates of both output transistors, so the pad inverts: **pin Q = flip-flop 8 9236, pin E = flip-flop 9 10630 = K.** The second takes its data from the first, so E follows Q, as the 6809E wants.
            - **What feeds them:** data of 8 9236 (row 9321) = output of the two-way switch column 9 9572 (row 9600 -> V 16601 -> 9355; photo). Select = Q of flip-flop 9 9914 (row 9775). Inputs: crystal/16 (V 19078, the -48 pin of 13 6037) and row 9635 = output of the four-input gate column 7 10048 (inputs 10090, 10125, 10160, 10195, not followed), which is also the clock of 9 9914. LIKELY the processor speed choice (FFD8/FFD9), 1.79 or 0.89 MHz; the data pin of 9 9914 is not read.
            - Clocks: each flip-flop has its own NOR2 (9 9338 and 9 10422) of a crystal/4 clock (V 17144) and a gate signal. First gate signal = output of the NOR2 9 9442. Second = row 10089, output of column 10 9992 (inputs 10019 and Q of 9 9914). READ 2026-12-24, see "WHERE E AND Q FALL" (there also: row 9635 is h0, not the output of 7 10048).
            - **Trap:** left of column 9, rows 9355, 9391 and 9460 end in vias just before the cell, and the cell's own pins on the same rows are other wires (photo).
            - **For the text dot enable:** (WRONG, it holds D1 AND NOT test) latch 37 16026 holds NOT E, sampled at strobe V 21134. Drivers on = outside the picture and the sample was taken while E was high (normal running). E high is the CPU's half of the cycle, so the border clash is OPEN again, not explained away. Decides it: the strobe. V 21134 -> 16180 -> V 20210 -> 16493 -> V 19389 -> 16423 -> V 17886 -> 16285 -> V 16667 -> jog 16911 -> V 16610 -> row 18311 (column 30 18236).
          - **STROBE OF THE TEXT DOT ENABLE'S LATCH, TRACED TO ONE UNREAD CELL (2026-12-23).**
            - **Net V 21134** = 16180 -> V 20210 -> 16493 -> V 19389 -> 16423 -> V 17886 -> 16285 -> V 16667 -> jog 16911 -> V 16610 -> 18311 over column 30 (two bare supply strips, NOT a type 313) -> hidden corner at (15797, 18311-18346) -> row 18346 -> (15660, 18345) -> V 15660 -> jog under row 19637 -> V 15645 -> 20301 -> V 14569 -> 19184 over column 27 -> corner x 13385 -> 19220 -> V 12050 -> 20024 -> V 9841 -> (9861, 17300) = input of the strobe pair column 23 17156 / 17244. Loads only on that end.
            - **Driver = a large folded inverter column 31 16205-16300** (not in cells87.csv; the "313" at 16242 and "434" at 16198 are parts of it): input row 16215, output row 16285. Input <- V 16338 <- row 15553 = output of the NOR2 column 30 15466. So **strobe = A OR X.**
            - **X** (row 15518) <- V 16669 / 16668 <- row 15029 = output of the NOR2 column 30 15012, inputs 15064 = NOT test (the wire of inverter column 35 15046) (**WRONG: false join, see SPEED BIT entry; X = 0 is withdrawn**) and 15099 (V 16394, -> 17091 at column 26, source not read). In normal running NOT test = 1, so **X = 0 and strobe = A**. X is also an input of the NOR2s column 33 14800 and 14696, and crosses column 32 at the clear row of a flip-flop there (not confirmed).
            - **A** (row 15483) <- V 15879 <- 13981 -> steps down to 14052 over columns 29 and 28 -> V 14018 -> row 15170 = a pin at column 27, in a part missing from cells87.csv. (**CORRECTED: not a flip-flop**, it is a strobe generator with an AND3 above it; see the next entry.) A is also an input of the two set/clear latches column 28 13928 / 13754 and column 30 14870 / 14696.
            - The latch is open while the strobe is LOW, so it is open while A is low and holds when A rises. **OPEN: how A lies against E.** That needs the column 27 cell read. The border clash stays open until then.
            - **Traps:** (15769, 18311) is another net's via; V 9841 does not touch row 17336; V 16785 (16207-16293) is metal inside the cell column 31, not a wire.
            - **Speed side:** the gate column 7 10048 takes 10125 = V 15279 (loads: 7 5674, 8 6648, 9 6546, 8 7138), 10160 = output side of NAND3 column 6 10458, 10195 = output side of NAND3 column 6 10318, 10090 a short stub with no wire found. Clock of 9 9914 is row 9635 = that gate's output; its data pin is still not read.
          - **A NEW LIBRARY CELL: STROBE GENERATOR, FOUR COPIES (2026-12-23).** (**CORRECTED: it is a 2-to-4 number decoder, 135 px taller, and +85 is not a pin; see "1987: V1 FOUND".**) Column 27 y 15045-15460, column 31 14630, column 19 20495, column 32 14387 (acid match 0.77 to 0.86, next best 0.45). Not in cells87.csv. Offsets from those starts.
            - **Read from the mean of the four copies:** three NAND3 and two inverters. N chains: gates +64, +84, +103 (output +122); +190, +211, +231 (output +174); +263, +283, +302 (output +320), the last two share the supply at +246. Inverters at +15 and +400 (both only half read).
            - **One poly line is common to the second and third NAND (contact +250), and a metal strip ties it to the +92 gate of the first,** whose pin row is +85 (WRONG: row +85 only passes over; the common line is the enable, pin -120). So +85 is common to all three. A second strip joins the +137 gate of the first to the +215 gate of the second. The third strip and the inverters' wiring are NOT read, so the full logic is OPEN.
            - **Row +120 is an OUTPUT (the first NAND).** LIKELY, from use: its wire in the column 19 copy goes only to strobe and input pins of the set/clear latches column 18 20564 / 20736 and 19 20176; in the column 27 copy it is A, which has only input pins on it otherwise (28 13928, 30 14870, 30 15466). It fits the three output contacts at that height.
            - Row +15 only passes over. Row +50 is wired in all four copies.
            - **In column 27:** common input +85 = row 15135 = V 12918 -> 15415 -> V 11509 -> 14752 -> V 10001 -> 14648 -> column 22 (source not found). +50 = row 15100 = V 13780 = output (row 14926) of the AND3 above it, **column 27 14910-15040**, inputs 14961, 14996 and 15030 = NOT test (**WRONG: 15030 is this cell's OUTPUT and not NOT test, see SPEED BIT entry**). So A can only go low when the common input is high.
            - Not found yet: any link from this cell's inputs to E.
          - **E IN THE LOWER HALF (corrected).** K = pin E: row 12388 passes over V 11114 (the mark there is no via: not in vias87.csv) -> via (10908, 12387) -> V 10907 -> jog under row 13529 -> V 10927 -> 17266 = NAND3 column 24 17210; V 10935 -> 17440 = NAND3 column 24 17386; 17650 -> NOR3 column 24 17808, column 26 17550, NAND2 row 17545, two-way switch column 28 18108. All joints seen; pins by the maps.
            - **V 11114 is another wire:** output (+90) of the buffer column 24 14242 (type 314: two inverters, input +21, output +87/90) -> 14332 -> V 11114 -> 12131 -> V 12045 -> columns 4 10176 and 10350, 5 9652. Those are NOT loads of K. How the wrong joint showed: two strong outputs on one wire.
          - **LATCH OUTPUTS CORRECTED, AND THE STROBE GENERATOR'S COMMON INPUT IS TIED TO E (2026-12-23).**
            - **Found by a contradiction:** the NOR3 column 25 16584 takes the clear wire and the row 292 output of latch column 27 16618. With clear active low and row 292 = NOT Q its output could never rise.
            - **Latch, types 85 / 90 (mean of 78 copies):** the gate of the row 292 output is the same poly as the gate of the inner inverter, so row 292 = Q. The gate of the row 222 output has its own pad on the inner inverter's output, so row 222 = NOT Q (that joint inferred). `tools/latch85.py` corrected; 16 cases, no shorts. In 107 latches both rows are wired and none has them tied together.
            - **Independent support:** the width and mode bits, see "Polarity SOLVED" above.
            - NOR3 type 259 checked on 13 copies: output +112, inputs +9, +42, +78, as recorded.
            - **C = NOT E.** Large inverter column 24 17668-17800 (three fingers, one gate; the map splits it into 361 + 365): input row 17685 bends in the same layer into K's contact (10939, 17651), output row 17790 -> V 11367 / 11365 / 11364 -> 16671 -> V 13093. **(HALF WRONG: the latch clears are on another wire, a reset; see "C" WAS TWO WIRES.)** It is the clear of the latches 27 16618 and 27 17038, and goes to the NOR3s 25 16584, 26 16896 and 24 17808. So C is NOT a reset.
            - **(WRONG from 14752 on: two false joins, see "COMMON INPUT" GATE IS A WRITE STROBE.)** **Common input (+85) of the strobe generator column 27** <- 15135 <- V 12918 <- 15415 <- V 11509 <- 14752 -> (12130, 14752) -> V 12131, jog at y 15230 -> V 12140 -> (12140, 16602) = output of the NOR3 column 25 16584 = NOT(C OR Q of latch 27 16618 OR row 16706). The latch is held at 0 while E is high, so **common = E high AND row 16706 low.** Row 16706 = output of the OR2 column 25 16756, inputs 16811 (V 11171 and V 12167) and 16846 (V 11508, V 12058): not followed.
            - **(WITHDRAWN with the line above.)** **So A can only be low, and the text dot enable's latch only open, while E is HIGH.** Its data is d AND NOT test with d = NOT E, so it takes in 0 and **the text dot drivers would normally be OFF: no clash.** NOT PROVED:
              - at the end of E high the data rises through fewer gates than the strobe closes, so a late 1 could be caught; not decided by the wiring alone;
              - a latch that can only store 0 makes no sense as a design. The same d goes to five more latches. So d as NOT E is itself under suspicion (the E pad route, or a wrong joint between 14993 and V 18858). **Recheck d first.**
          - **14993 IS D1: THE TEXT DOT ENABLE'S LATCH IS A REGISTER BIT THE CPU WRITES (2026-12-23).**
            - **Two false joins in the old route to E.** The tracer joins two rows on one line across a column of cells even when they end before it. Seen in the photos: row 17087 ends in a rounded end at the via (18823, 17087) and starts again at x 18937, bare chip between; row 10821 ends at the via (17507, 10821) and starts again at 17555. So "d" was three wires:
              - west: inverter column 3 9244 = NOT K -> ... -> V 16483 -> 10821 -> (17507, 10821) -> V 17506 -> 11065 = AND2 column 10 11050. The E pad result stands.
              - middle: row 10821 at column 10 10656 -> V 17910 -> 12905 -> V 19421 -> 13526 (large inverter column 35 13348) and row 17087 at column 34 17026 (select of a two-way switch). Not named.
              - east: 14993, next line.
            - **Route of 14993, every joint and every run looked at end to end (`tools/strips87.py`):** 14993 -> V 18858 -> hidden step at y 15552 -> V 18821 -> (18823, 17087) -> LEFT on 17087 over 33 -> step at x 18200 -> 17191 -> (17124, 17193) -> V 17120 -> 18031 -> V 16666 -> 18589 over 30, 29 -> V 14576 -> 18033 over 28 -> step at x 13785 -> 17998 over 27 -> step at x 12885 -> 17963 over 26 -> V 12048 -> 17615 over 25 -> V 11510 -> 19465 over 24 -> step at x 10525 -> 19605 over 23 -> step at x 9475 -> 19640 over 22 -> step at x 8400 -> (8311, 19606) -> V 8312 -> 18070 over 21, 20 -> V 6802 -> 14789 over 19 -> V 5903 -> 13777 over 18 -> V 5425 -> (5418, 12004) = row 12002 = **D1**. Inside columns 22 and 23 the row could only be seen going in and coming out.
            - **Latch data pins on it:** 19 14756, 20 18050, 25 17596, 31 17746, 32 16898, 34 14978, 37 15536; and through AND2 37 15850 (with NOT test) 37 16026.
            - **(The "needs E high" part is withdrawn; the register write itself stands, by FF91's decoding.)** **So latch 37 16026 = (D1 AND NOT test), taken in by a strobe that needs E high: an ordinary register write.** That also removes the puzzle of a latch that can only hold 0.
            - **Text dot drivers on = outside the picture AND that bit = 1 AND not in test mode.** Which register: OPEN, now a normal decoder question (strobe generator column 27 15050). The clash with the CPU in the border is again possible whenever the bit is 1, and the drivers' purpose is OPEN. No readback claim.
            - Other results that rest only on the tracer's joins across a column of cells deserve the same look.
          - **THE TEXT DOT ENABLE HAS A TWIN: ONE REGISTER, BITS D1 AND D2, TWO ENABLES (2026-12-23).** The register's address is still OPEN.
            - **Sibling latch column 37 16536 holds D2, not the wire V 20958 (CORRECTED).** Its AND2 column 36 15430 has inputs +15 (row 15445 = NOT test) and +84 (row 15514); row 15482 = V 20958 on +52 only passes over the cell (contacts seen in metal and acid). 15514 -> via (20049, 15517) -> V 20048 = D2, the wire already followed to the width bit's latch.
            - So latches 37 16026 = (D1 AND NOT test) and 37 16536 = (D2 AND NOT test), same strobe V 21134.
            - **(WRONG for the enables, see "THE R/W WIRE IS JOINED TO ITS PIN, 1987": rows 14679 and 14887 are R/W, not PH.)** **D2's use:** Q row 16843 -> V 20860 -> 14958 = input of AND2 column 36 14838. Other input 14887, joined by V 20179 to 14679 = PH (high outside the picture), the same wire the D1 gate 36 14662 takes. Outputs: **E1 = 14783 = PH AND D1 bit** (text dot drivers), **E2 = 14853 = PH AND D2 bit.**
            - **NOR3 column 34 15712 (CORRECTED: row 15830 is an input, 15726 is the output).** Flipped copy: inputs 15830, 15796, 15761, output 15726. 15761 = E1. 15830 = E2, by V 20210 -> 15656 over column 35 -> V 19652 -> 15831; inside column 35 the row was only seen going in and coming out. **(WRONG: 15796 is V 19533, not V 20357; two vias on one track, see "THE PICTURE/BORDER WIRE AND THE DATA PIN CONDITION, 1987".)** 15796 = V 20357, a third wire, which goes up to y 12148 and to row 15657 at the inverter pair column 36 15570; source not read.
            - **Reading, INFERRED:** three select lines and "none of the three" is the usual way to put one of several sources on a shared bus. What the third line switches is not read. (E2 followed to its end: see FF91 D2 below.)
            - FALSE JOIN: row 15726 ends at the via (18574, 15726) and goes down V 18566. It does not cross column 33.
            - **Strobe route from the generator column 27 15050 to V 21134 looked at end to end: holds.** V 14018 has only small sideways steps.
            - **Generator input 14961 is not a pin of flip-flop 26 14610 (CORRECTED):** row 14682 passes over that cell -> via (12125, 14682) -> V 12131 (upper run) -> 14438 over column 25 -> V 11312 -> 14088 (net data from there). Follow it next; also 16811 and 16846.
          - **ADDRESS PINS A13, A14, A15 COME IN BESIDE COLUMN 37 (2026-12-23).** Photo, bends and vias looked at. Pad wires A15 10125, A14 11273, A13 12380 go down x 21750-21800, partly one on top of the other. Buffers (type 117): **A14 -> 37 13346 -> row 13526 -> V 21128; A13 -> 37 13590 -> row 13771 -> V 20958; A15 -> 37 13834 -> row 14016 -> V 20986.** Buffer polarity not read. A12 (row 13488) goes further down on V 21805. These are the wires for the address decoders and the mapper.
          - **THE STROBE OF THE D1 / D2 REGISTER TAKES ADDRESS LINE A15 (2026-12-23).** Register number still OPEN.
            - **Generator input 14961 = A15**, followed on the photo: V 20986 (buffer column 37 13834) -> via (20985, 15305) -> row 15302 over column 36 -> bend at x 20465 -> 15377 over column 35 -> bend at x 19645 -> 15342 -> via (19291, 15342) -> V 19291 -> 15412 over column 34 -> via (18889, 15412) -> V 18889 -> via (18880, 15761) -> 15761 over column 33 -> bend at x 18018 -> 15796 over column 32 -> V 17421 -> 15936 over column 31 -> bend at x 16543 -> 15971 over column 30 -> V 15713 -> 16251 over 29, 28 -> V 14055 -> 14961. Inside the cell columns the row is mostly seen only going in and coming out; the entry at column 32 also has a poly contact (17525, 15802), so whether the counter cell there loads it is OPEN.
            - So the AND3 column 27 14910 = A15 AND row 14996 (flip-flop column 28 14470) AND NOT test (**the NOT test part is WRONG, see SPEED BIT entry**). Loads of A15 further west: an input of the two-way switch column 23 13882.
            - **Not a plain FFxx decode as far as read.** The generator's common input also depends on 16811 and 16846, which are the "first line" decode and the strobe V 11508 of the picture/border latch. For a CPU register both are odd. Recheck the OR2 column 25 16756 -> 16706 joint and read the generator's third input before naming anything.
            - **Clock and data of flip-flop 28 14470 may be the other way round:** 14541 also feeds the strobe pair column 29 14572, 14506 also reaches a latch data pin (29 16408). OPEN.
            - **FALSE JOINS:** row 15761 left of column 34 (A15) and the NOR3 pin on the same row (E1) are two wires, bare chip between x 18895 and 18940. Row 15936 / 15935 at column 32 are two wires.
          - **HIGH ADDRESS DECODERS: NAND8 COLUMN 28 16000 AND 16338, LIKELY FFxx AND FExx (2026-12-23).** (Corrects "column 28 16000 is not a decoder" below.) Input 16251 / 16391 = A15; 16146 is joined to A13's V 20958 in the net data. Seven inputs are common to both (V 14055, 14899, 14785, 14197, 14813, 14646, 14140); one differs: 16007 against 16635, so by use A8 and its inverse, INFERRED. Outputs 16286 (-> V 14846 -> column 29 17104, 17866, 18398) and 16355. Next: name the other address wires from the pads, then the decoders on V 14846 give the register numbers directly.
          - **ADDRESS PINS A8 TO A12 FOLLOWED IN; THE HIGH ADDRESS DECODER HAS ITS A10, A11, A12 (2026-12-23).** Bends, vias and stacked wires looked at in the photo beside column 37.
            - Stacked wires at x 21760: A11 is metal 1 below, A10 metal 2 above it from 15703 down. A10 goes on to 17230, A11 turns off at 16915.
            - **A10** (pad row 15703) -> row 17228, passes column 37 and 36 -> V 20407 -> 17541 -> steps down at x 19450 -> buffer 34 17502 -> 17681 -> V 18680 -> 16598 -> steps to 16564 at x 18040 -> **V 14646**.
            - **A11** (14600) -> buffer 37 16906 -> 17087 -> V 20863 -> 18309 -> V 20133 -> 18484 -> bends at x 19300 to 18618 -> V 17286 -> hidden step at 18745 -> V 17258 -> 18834 -> V 16466 -> 19183 -> V 15796 -> 16530 -> **V 14813**.
            - **A12** (13488, V 21785) -> buffer 37 17152 -> 17333 -> V 21007 -> 17960 -> steps to 18100 -> V 18598 -> 18240 -> V 17970 -> 18310 -> V 17367 -> 18729 -> V 15851 -> 16739 -> **V 14785**.
            - **(CORRECTED: row 20195 is A7, not A6; the two cross at (21818, 20139), see "A6 AND A7 WERE SWAPPED".)** A6 (20135) -> row 20195 -> buffer 37 19956. A8 (17945) -> 20230 over 37 -> 20194 -> V 20272 -> 19915 -> V 17991 -> 20718 -> V 17141 -> 20544 -> 20685 -> V 15814 -> 20895: passes the AND2 at +53, end not found. A9 (16425) -> 20127 over 37 -> V 20216 -> 19670 -> steps to 19566 -> V 18142 -> **(WRONG FROM HERE, 2026-12-23: V 18142 comes from V 18117 by the jog at y 18205, not from the via (18143,18170); see "THE TWIN TERM IS NOT A9")** 18171 -> V 14698 -> 18486 -> staircase left of column 25 -> 18592 over column 24 -> via (9910, 18592), not followed. A14 (V 21128) -> 15447 -> 15587 -> V 15626 -> 15378 -> steps to 15343 -> V 13890 -> 17300 -> V 13357, not followed further. Buffer polarity still not read.
            - (WITHDRAWN: that 28 16338 has only seven different inputs. Pin 16600 ends at x 14540, short of the stub at x 14670. See the next entry.)
            - False joins: row 18487 left of column 25 (two wires); row 20720 across column 31 (two wires).
          - **HIGH ADDRESS DECODERS: THE SEVEN SHARED INPUTS ARE A9 TO A15 (2026-12-23).** Every wire followed from its pad; hidden steps and vias looked at in the photo.
            - **V 14899 = A13:** 16216 -> steps up to 16180 at x 15935, over column 30 -> (16725, 16122-16169) -> 16110 over column 31 -> V 17362 -> 15901 over column 32 -> steps to 15866 at x 18045 -> V 18685 -> 15621 -> V 20958. NOT the wire V 16338 / 16215 (the text dot register's strobe); that join across column 30 was false.
            - **V 14197 = A14 (it was called A13):** 16146 -> via (16663, 16146) -> V 16669 -> 16041 -> V 17243 -> 15862 -> steps to 15831 at x 18018 -> V 18713 -> 15586 -> A14's row. The via beside it at x 16700 is another wire.
            - **V 14140 = A9:** output of buffer 25 19804; its input 19814 steps to 19849 at x 12470 (never touches V 12918), under 26, up to 19814 at x 13380, over 27 to 29, down to 19849 at x 15935, over 30 and 31, down to 19880 at x 17480, over 32, up to 19845 at x 18110 = A9 (V 18598, 19566).
            - With A10 (14646), A11 (14813), A12 (14785), A15 (14055) from before, that is all seven.
            - **The eighth inputs are a signal s and its inverse.** s = row 16635 of 28 16338 -> via (14670, 16635) -> V 14672 -> hidden jog under row 16111 -> V 14705 -> 15937 = input of the inverter 28 15920, whose output 15972 loops at x 15120 to row 16007 = eighth pin of 28 16000. (The row 16007 west of column 27, V 13356 and V 12006, is another wire.)
            - s also runs 16600 -> V 14901 -> 16669 -> V 16453 -> 16529 -> V 17184 -> 15831 and V 17956 -> V 17939 -> 18762 into column 33. **(TWO WIRES, see "THE 1987 TAKES THE START ADDRESS DURING VERTICAL SYNC": A8 is only the part west of column 30; V 16453, V 17184, V 17956, V 17939 and 18762 are the border signal.)** **Source not found.** By use it must be A8. If s = A8, then **28 16338 = FF00-FFFF and 28 16000 = FE00-FEFF**; if s = NOT A8, the other way round. INFERRED.
            - A8 itself: 19915 -> V 18626 -> 20124 over 33 -> steps to 20090 at x 18150, over 32 -> down to 20196 at x 17485 -> buffer 31 19956 -> 20021 -> V 16502 / 16493 -> steps at y 16900 -> V 16541 -> 12722 -> (20480, 12757). No joint to s seen. (18570, 19915) and (18628, 19915) are two wires, so V 17991, V 17141 and 20895 are not A8.
            - **Cell column 31 16205-16300:** the row with the extra well contact (16215) is the input, the other (16285) the output, as noted under the strobe. Same type at 31 15187-15290: input 15272, output 15204.
          - **1986 coverage, recounted (2026-12-23); REPLACED, see "COVERAGE RECOUNTED, BOTH CHIPS":** 628 of 1630 logic cells taller than 30 px have at least two of their rows named in these notes: 39% of cells, 51% by area. Mentioned, not proved. Memories and font ROM not counted.
          - **BEHIND THE HIGH ADDRESS DECODERS: DIRECT LOADS AND ONE INVERTER EACH (2026-12-23).** Both decoder outputs are low when active.
            - **Output of 16338** (row 16355): via x 13997 -> V 13997 -> NAND8 28 17138 row 17300; on down V 13989 -> NAND5 27 17980 row 18173, cell 27 18572 row 18660, and row 18590 = the input of the folded inverter 28 18505-18605.
            - **That inverter's output** (row 18520, high for the page): V 14762, sideways under row 18625 to x 14730, V 14738 -> row 19253 -> NAND5 29 19200. Followed on the photo through all the steps.
            - **Output of 16000** (row 16286): V 14846, one wire from 16286 to via 19182. Between y 18750 and 18900 it and its neighbours step half a track to the right; they do not change places. Loads: 29 17104 row 17229, 29 17866 row 17997, 29 18398 row 18450, NAND5 29 19200 row 19288, and row 19184 = input of the folded inverter 29 19096-19195.
            - **That inverter's output** (row 19112): V 14959 -> row 18939 -> NAND5 29 18816.
            - **NAND5 type 151, pins from the transistors** (upright): output +18; inputs +53, +88, +123, +158, +193.
            - So 19200 needs page 16338 AND NOT page 16000, and 18816 needs page 16000. Their outputs (19218 -> V 15556 -> 18764; 18834 -> V 15909 -> 18799) both enter 29 18596 (type 157): a sum of products, LIKELY a select that treats the two pages differently. Their other inputs (19323, 19358, 19393; 18869, 18904, 18974, 19009) are not named.
            - (SETTLED in the next entry: 16338 = FFxx, 16000 = FExx.) No register strobe has been reached yet. The right-hand branch of row 17229 over column 30 is not checked.
          - **THE TWO EXTRA CORNER PADS (1190,1190) AND (22778,22848), LOOKED AT (2026-12-23).** Both carry a bond ball. Both sit in the wide metal of the outer ring, with no pad cell and no signal wire beside them: LIKELY extra supply connections, not signals. Which supply is not traced. The 1987 count is 72 sites for 68 pins (VDD x2, VSS x2, two corners); 1986: 69 for 68 (VDD x2).
          - **SETTLED: COLUMN 28 16338 = FF00-FFFF, 16000 = FE00-FEFF; THE UNNAMED INPUT IS A8, FOLLOWED FROM THE PAD (2026-12-23).**
            - A8: buffer 31 19956 -> V 16502 -> row 19008 -> V 16493 up to 16886 -> sideways under row 16875 to x 16513 -> via (16505,16738) -> row 16739 over column 30 -> via (15877,16738) -> via (15877,16668) -> row 16668/16669 -> V 14901 -> row 16600 -> V 14672 -> row 16635, the eighth input of 16338. The inverter 28 15920 gives NOT A8 to 16000.
            - The earlier trace of this wire (row 16669 over column 30 to V 16453 -> 16529 -> V 17184 ...) was a FALSE JOIN: row 16668 ends at x 15877.
          - **ADDRESS BITS A3 TO A8 NAMED AT THE RAM SELECTORS (2026-12-23).** The 1986 slot +105 (processor address, low half) is +121/+124 here. Checked on A8: selector 31 18886 (video A8) has row 19008 there, the wire traced from the A8 pad.
            - A3 = 30 19130 row 19253 -> V 16267 -> row 19357 -> V 15940 -> row 19393; also V 16476, V 17338. A4 = 30 18676 row 18799 (right side only) -> V 16267 -> row 18904. A5 = 27 20562 row 20861 -> V 13710 -> V 13954. A6 = 27 20146 row 20267 -> V 13710 (another piece) -> row 20372 -> V 12948. A7 = 31 19340 row 19462 -> V 17452, and V 16670 -> row 19603 -> V 15796 -> row 19323.
            - A3 to A7 come from the slot rule, not from their pads (A6's pad buffer meets at row 20369-20372, not looked at).
            - **NAND5 29 19200 = NOT (FFxx, NOT FExx, A7, A3, W)**; W = row 19358 -> V 15826 -> row 19497 -> via (16525,19497) -> row 19567 over column 31 -> V 17482 = A6, see below. **NAND5 29 18816 = NOT (FExx, A4, 18869, 18974, 19009)**, the last three not named.
            - Row 18799/18834 left of x 15910 is a closed loop of its own (output of 18816) and does not touch row 18799 of column 30.
          - **(WITHDRAWN: "column 32 18326 and 18640 are cross-coupled, a set/reset latch". They are two plain decoders, next entry.)**
          - **COLUMN 32 18326 AND 18640: PAGE DECODERS FOR THE SAM REGISTERS, ALMOST CERTAINLY FFD0-FFDF AND FFC0-FFCF (2026-12-23).**
            - **From the transistors:** each is a seven-input NAND, one mirrored. Outputs: 18345 (upper) and 18903 (lower), the rows beside the single N drain contact. Inputs: 18380 to 18589, and 18659 to 18867.
            - **Shared inputs named:** A7 (18554, 18763), A6 (18484, 18798), FFxx (18589, 18728).
            - **Own inputs:** upper 18415 = A4, lower 18867 = NOT A4 (inverter 33 19454: 19496 in, 19461 out -> V 18051).
            - So: upper = FFxx, A7, A6, A4; lower = the same without A4. That is FFDx/FFFx and FFCx/FFEx until NOT A5 is found; the 1986 has exactly this pair (V 8204 and the FFC0-FFCF strobe).
            - **(NAMED since: P = write, Q = NOT A5, Y = pin E. See "THE SAM WRITE TIMING IS READ". The row 18485 route given for Q is another wire.)** **Shared inputs not named:** P = 18519/18694 -> V 17422 -> 16006 -> V 16516 -> 15797 -> V 14646/14591 -> row 16740, a pin of the inverter 28 16690-16755, and V 14112 -> 27 16492. Q = 18448/18832 -> row 18485 over column 30 -> V 15520 -> 20127 -> V 14699 -> 19673 -> 19707 over column 27 -> V 13187 -> 20407 -> V 11538 -> 20512 -> jogs to 20478 over column 22, going west. Y = V 17203, which joins 18380 and 18659 and has no other end found; as both are inputs, a driver is missing. One of the three should be NOT A5.
            - **Outputs:** 18345 -> V 18024 -> 16284 -> inverter 33 16242. 18903 -> V 17397 -> 19776 -> inverter 31 19758, and V 18018 -> 19216.
            - **W = A6**: row 19358 -> V 14840 -> row 20267 -> A6's slot of selector 27 20146. NOT A6 = inverter 29 20304, row 20301 -> V 15645 and V 14568. So **NAND5 29 19200 = NOT (FFxx, NOT FExx, A7, A6, A3)**.
            - **FFxx reaches column 32:** row 19253 -> via (15493,19253) -> V 15496 -> via (15495,18450) -> row 18450 over column 30 -> jog up at x 16400 -> row 18415 over column 31 -> V 17120 -> row 18589. The right half of row 18450 is NOT the output of 16000 that enters 29 18398 from the left.
            - **Joints looked at:** at x 16400-16430 rows 18450 and 18485 each step up one track. At (17200-17230, 18700) V 17230 jogs left under the end of row 18694 and becomes V 17200 -> 18799 = A4; V 17203 stops at its via (where row 18694's metal 2 bends up to it, seen later).
          - **THE SAM BITS ARE FOUND ON THE 1987: ELEVEN SET/CLEAR PAIRS, THE SAME CELLS AS THE 1986 (2026-12-23).** Each is an OAI21 (set) cross-coupled with an OAI211 (clear, with reset). The 1986 has twelve; the twelfth is not found. (Found since: V1, 27 15466.)
            - Cells (OAI21 / OAI211): 18 20564 / 20736; 19 20176 / 19966; 26 17072 / 17244; 27 15852 / 15988; 28 13928 / 13754; 30 14870 / 14696; 31 14346 / 14172; 33 14908 / 15080; 33 15502 / 15290; 35 14348 / 14486; 36 14314 / 14486.
            - **One wire of each pair enters both halves = the page strobe; one wire enters each half on its own = the odd (set) and even (clear) number.** As on the 1986. Cross-coupling seen in the traces for 27, 28, 30, 33 15502 and 36.
            - **Strobe wires:** S1 = 28 and 31 (V 14172, V 16634); S2 = 27 and 30 (V 13139, V 16309); 33 15502 = V 18109; 36 = V 20293 -> 15168; 26 = V 13120; 18 and 19 = V 6245 / V 6784. LIKELY 33 14908 shares V 18109's wire through V 18061; not followed.
            - **Same even number, different strobe:** 28 and 30 share row 13912 -> V 15589, so S1 and S2 are the two pages, FFCx and FFDx (which is which: not settled). 35 and 36 share row 14504.
              - In the documented map only these numbers have a bit in both pages: 0 (V0 / F5), 2 (V1 / F6), 8 (F1 / R1), E (F4 / TY). So 28/30 is one of these and 35/36 another. INFERRED.
            - **(CORRECTED: row 19811 / 19812 only passes over 31 19758; it is the palette select's address term, see "PALETTE SELECT SOLVED".)** **The two page signals, true:** FFCx high = inverter 31 19758 out, row 19811 -> V 17286 -> 19532 -> V 18794 -> 20159 (34 20144 and on); also V 16476 (the piece at 19742-19800) -> 19742. (WRONG for FFDx, see the next entry: row 16249 only passes over that cell.)
            - Row 15587's left half ends at a via at x 18199; it does not enter the SAM cell at 33 15502, whose own output is the right half -> V 18680 -> 15447.
            - (Strobe groups and names: corrected and extended in the next entry.)
          - **THE SPEED BIT (FFD8/FFD9) FOUND ON THE 1987, AND FOUR MORE SAM BITS NAMED (2026-12-23).**
            - **Speed bit R1 = pair 36 14314 / 14486.** Output V 20391 -> via (20391, 12460) -> row 12456 -> V 17980 -> 11518 over column 10 -> V 17331 -> row 10333 = DATA pin of flip-flop 9 9914, whose Q selects the CPU clock rate. That was the open data pin. All vias seen; inside column 10 only in and out. It is also on the FFDx strobe, as it must be.
            - **FFDx strobe (S2), low when selected:** NAND7 32 18326 -> V 18024 -> 16284 -> buffer 33 16135-16300 (a small inverter driving a three-finger one, read from the acid photo; NOT a single inverter; the link between the two stages is inferred). Output rows 16145 and 16215 are one wire. -> V 18766 -> step at y 15480 -> V 18804 -> 15168 -> V 20293 = pair 36; and -> V 18023 -> hidden step under row 15552 -> staircase of eight wires (y 15150-15340) -> V 17996 -> 15099 -> step inside column 32 -> 15064 -> V 16308 = pair 30, and -> 14959 -> V 15653 -> 15308 -> V 14000 -> 15903 = pair 27.
            - **FFCx strobe (S1):** pairs 28, 31 (V 16634); 14435 -> step at x 17440 -> 14470 over column 32 -> V 18052 = 33 14908 and, by the staircase, V 18109 = 33 15502; 14959 over columns 33, 34 -> V 19682 = 35. That S1 is FFCx is by elimination: its way back to NAND7 32 18640 is not followed.
            - **Six of the seven SAM switches matched to their bit:** 28 13554 <- 27; 30 15256 <- 30; 30 13370 <- 31; 34 15280 <- 33 14908; 34 15490 <- 33 15502; 34 15838 <- 35. Not found: the bit of 29 16872 (one is still missing from the list of pairs).
            - **Names.** The switch's other input is an FF9D / FF9E latch, and its data bit gives the address line:
              - 33 14908 = **F3** (FFCC/FFCD, A12): latch 34 14978 is on D1.
              - 31 14346 = **F4** (FFCE/FFCF, A13): latch 31 13766 is on D2 (CORRECTED, was 31 13346, which is FF22's D2): 13770 -> V 16688 -> 13423 = the switch's input.
              - 35 14348 = **F1** (FFC8/FFC9, A10): shares its even number (row 14504) with the speed bit, 8. The latch 33 15770 should then be on D7; its data wire (row 16634) is not followed that far.
              - 27 15852 and 30 14870 = **F5 and F6**, order open (the only F bits in FFDx). 28 13928 shares both numbers with 30, so it is V0 or V1; it has no switch, which fits.
              - 33 15502 = **F2** (see "ALL SEVEN F BITS"). 18, 19 and 26: not named (V bits or all-RAM).
            - **CORRECTIONS to older entries:**
              - Row 15064 is NOT one wire. West of column 32 it is S2; the NOT test wire starts at the via (17849, 15063). West of x 16290 the piece ending at (15976, 15064) is a third wire, the shared even number of pairs 28 and 30.
              - So the cell 27 14910 does not have NOT test as an input. Row 15030 is its NAND output and drives that shared even number (28, 30, NOR2 30 15012). Its inputs and row 15100 have to be read again, and with them the claims "X = 0" and "strobe = A" for the D1 / D2 text dot register. The A15 route is not touched by this, but whether 14961 left and right of the cell are one wire is open.
              - The other folded inverters (31 16205, 31 19758, 28 18505) may be two-stage buffers as well. Their polarity is OPEN until looked at. For 31 16205 that changes the sense of V 21134.
          - **ADDRESS PINS A0 TO A3 AND THEIR BUFFERS; A1 FOLLOWED TO THE NUMBER DECODERS; V0, F5, F6 NAMED (2026-12-23).**
            - **Pad -> buffer (type 117):** A0 -> 20372 -> 21107 -> V 4048 -> **16 19852**. A1 -> 21140 -> V 2675 -> 19785 -> **14 19538**. A2 -> V 2755 -> **15 19210**. A3 -> V 3909 -> 21646 -> V 6897 -> **20 19048**. Seen on the photo.
            - **A1 ("z"):** 19610 -> step at x 3550 -> 19645 -> step at 4030 -> 19715 over 16, 17 -> step at 5455 -> 19817 over 18 -> V 6097 -> 20550 over 19, 20 -> step at x 7790 -> 20514 over 21 -> V 8604 -> 20199 over 22 -> V 9328 -> 13704 over 23, 24 -> V 11255 -> 13879 over 25 -> V 12248 / 12244 -> 20163 over 26 -> V 12976 -> hidden step under row 16217 -> V 13000 -> step at y 15835 -> V 12983 -> 15101 -> V 13780 -> 14926 -> V 15561 -> 14680 -> column 32.
              - Cross-checks: it is pin +50 of all four strobe generators (27, 31, 19, and 32 where row 14679 arrives at x 17462, pin not seen), and the low processor slot (+125) of the RAM selector 26 20038, which makes that the A1 selector.
              - Trap: V 13026 runs beside it and is a different wire (it becomes V 13001 -> 20931).
            - **A0:** 19924 -> step at 4550 -> 20030 -> V 6125 -> 20865 -> step at 7620 -> 20795 over 21, 22, 23 -> V 10212 up to 17169; from there not followed. **A2:** 19400 -> V 4644 -> 19224 -> V 7519 -> 18489 over 21 -> via (8157, 18488) -> V 8157 -> 18244 over 22, 23 -> V 10496; not followed further. (CORRECTED: the via (8197, 18488) beside it starts another wire, D0, which is the one that goes on to V 9187 and 17126.) **A3:** 19117 -> V 7491 -> 18454 -> (8590, 18450).
            - **Number decoder column 27 14910-15040, reread:** a NAND3 with an inverter in front of one gate: row 15030 = NOT(14961 AND 14996 AND NOT A1). The inverter (gate contact (13560, 14938), fed by row 14926 through its via; output down x 13593 to the third gate) is read from the acid and metal photos together. (WRONG before: AND3 with output 14926; row 14926 is an INPUT.) What 14961 and 14996 are is open; the old "A15" label on 14961 sits oddly in a number decoder and should be rechecked.
            - **So the number shared by pairs 28 and 30 has A1 = 0.** Of the four numbers used in both pages (0, 2, 8, E) that leaves 0 and 8, and 8 belongs to 35 and 36. Hence, INFERRED:
              - 28 13928 = **V0** (FFC0/FFC1); 30 14870 = **F5** (FFD0/FFD1); so 27 15852 = **F6** (FFD2/FFD3).
            - **Inverters:** 31 16205 and 28 18505 are single inverters (both gates on one contact, acid photo): FFxx / FExx polarity and the last stage before V 21134 stand. 31 19758 is a two-stage buffer like 33 16135: the FFCx wire is LOW when selected.
            - **Text dot register (D1 / D2), where it stands:** strobe V 21134 = A OR X. A = the shared SET number of pairs 28 and 30, so number 1 if the names above are right. X must then carry the page (FF9x), but X = NOR of the number wire 15030 and V 16394 as read, which makes no sense as a page signal: one of those two joints is suspect. Number 1 in page FF9x would be FF91, whose D1 and D2 are undocumented. NOT PROVED; read X next. (**SETTLED in the next entry: it is FF91.**)
          - **THE TEXT DOT REGISTER IS FF91 (2026-12-23).** Its D1 switches the text dot drivers on outside the picture; D1 and D2 of FF91 are not documented.
            - **What was misread:** in the flipped NOR2 30 15012 the OUTPUT is row 15099 (left, via (15824, 15099)), and row 15029 is an input that passes through. V 16394 ends at its own via on row 15099 further right and does not touch this cell. So X (row 15029 / V 16668 / V 14900 / V 17883) is not made there.
            - **X = page FF9x, low when selected.** It is one input of a set of NOR2s, each with one number wire as the other input: 30 15012 (number 0), 30 15466 (number 1), 28 14278 (E, the clear number of F4), 31 15082 (F, the set number of F4), 33 14800 and 33 14696 (numbers not read). X's own driver is not found.
            - **Check with a known register:** number 0: 15099 -> V 15824 -> 15169 = input of the inverter 30 15106 (it goes on to y 15240, output row 15239) -> V 15712 -> 15099 -> V 14673 -> 14891 -> V 13884 -> 14053 = the strobe pair beside latch 27 13686, which is FF90 D7 (mode bit). So number 0 with X is FF90. This also confirms the shared numbers 0 and 1 of pairs 28 and 30 (V0, F5).
            - **Number 1 with X = FF91:** NOR2 30 15466 -> inverter 31 16205 -> V 21134, low when written. (Row 15553 is this flipped cell's output, as recorded.)
            - **All four latches on that strobe, with their data wires:**
              - 23 17350 = **D5**: V 10818 row 12295 -> via (12156, 12290) -> V 12156 -> 13809 -> V 12167 -> (12167, 16742) -> 16742 over column 25 -> step at x 11445 -> 16776 over 24 -> (10363, 16776) -> V 10354 -> 17371 = data pin. The documented timer clock bit.
              - 23 16836 = **D0**: V 8553 -> 13427 -> V 8206 (one strip of metal, two bends) -> 13775 -> V 7756 -> 18524 over 21 -> V 8197 -> 18488 over 22 -> V 9187 -> V 9199 -> 17126 = data pin. The documented task bit.
              - 37 16026 = D1 AND NOT test, 37 16536 = D2 AND NOT test: undocumented.
              - The documented FF91 has exactly D0 and D5. Outputs of the two latches in column 23 not followed yet (would check it a third way).
            - **(WRONG for the enables, see "THE R/W WIRE IS JOINED TO ITS PIN, 1987": rows 14679 and 14887 are R/W, not PH.)** **Meaning, as read:** a program that sets FF91 bit 1 turns the text dot drivers onto CPU data wires (five of six cells seen: D1, D3 to D6) whenever the beam is outside the picture. What that is for is OPEN, and so is what D2 does. On a real machine it could fight the CPU for the bus: do not suggest trying it.
            - **NOR2 type 311, upright copies, pins corrected:** output +17 (top row), inputs +52 and +88, from the acid photo of 28 14278. Flipped: output +87, inputs +17 and +52. Older entries that use "+87..+93 = output" for upright copies (9 9442 among them) need a recheck.
          - **(The condition is CPU READ, not outside the picture; see "THE R/W WIRE IS JOINED TO ITS PIN, 1987".)** **FF91 D2 FOLLOWED TO ITS END: IT TURNS ON THE PALETTE'S READ CONTROL OUTSIDE THE PICTURE (2026-12-23, CORRECTED the same day; the first version said it forces a palette address bit, WRONG).** Undocumented. Photo looked at for the bends, vias and doubtful joins; plain straight runs from the tracer.
            - **One use only:** latch 37 16536, Q row 16843 -> V 20860 -> AND2 36 14838 (acid photo: two inputs 14887, 14958, output 14853). The NAND3 36 16792 beside it is NOT fed: its pin ends at x 20810, the D2 wire's via is at 20855. So E2 = PH AND D2.
            - **E2's route:** 14853 -> V 20210 -> 15656 over 35 -> V 19652 -> 15831 over 34 (input of NOR3 34 15712) -> V 18890 -> 16179 over 33 -> V 17888 / 17902 -> 15378 over 32 -> bend x 17477 -> 15308 over 31 -> V 16336 -> 15204 over 30 and 29 -> V 14899 -> 15065 -> V 14844 -> 15170 over 28 -> V 14113 -> 15065 over 27 -> V 13123 -> 15519 over 26 -> bend x 12460 -> 15450 over 25 -> V 11006 -> 13424 over 24 -> V 10238 -> 14473 over 23 -> V 9038 -> 13949 over 22 -> metal 2 bend x 8365 (on top of another wire, V 8367) -> 13740 over 21, 20 -> bend x 6900 -> 13567 = input of OR2 19 13474.
            - **False joins on the way:** 16179 across column 34 (bare chip x 18900-19320); 15308 left of column 30 is another wire; 15450 across column 26; 14473 across column 22. Row 15204 only passes the FF90 strobe inverter 30 15106.
            - **OR2 19 13474 (acid photo):** inputs 13532 and 13567, output 13497 -> V 6738 -> 12587 -> V 8717 -> 8973 -> via (8395, 8970) -> bend up at x 8395 -> row 8773 along the top of the upper memory array.
            - **The upper array (x 4900-8400, y 9200-10100) is the PALETTE, by use:** its six outputs (9345, 9485, 9625, 9765, 9905, 10043) all go into columns 0 to 2 at the top, among flip-flops near the R G B pads; none was seen going down to the RAM selectors. So the lower array is the memory mapper (by elimination, not traced). **(Both read since: "THE 1987's MEMORIES: WHICH DATA LINE IS WHICH ROW".)**
            - **TWO STACKED WIRES AT x 8395, y 8740-8970 (the mistake):** the acid photo shows the metal 1 strip as an L: from the via at row 8739 down to y 8820 and right into row 8816. The metal 2 row 8773 bends down on top of it and goes on to the via (8395, 8970). So **8739 = 8816 = switch 0 9186, and 8773 = the OR2 output.**
            - **The array's four address inputs** are the rows 8640, 8676, 8705, 8739; at the left end (x 4300-4700) each comes down to a double buffer that makes true and inverse. The stubs at x 3860-4300 end free. 8739 = switch 0 9186, 8705 = switch 0 9606, 8676 = switch 0 9396 (one input = A1: 9568 -> V 9173 -> 12621 -> V 10300 -> 13704), 8640 = row 9009, source not read. Which is which bit: only A1 checked.
            - **Row 8773 is a control, not an address bit:** at x 4765 it turns down to an inverter (4740-4840, 8980) -> row 8990 -> via (4147, 8990) -> V 4150 -> gates at the lower left corner, towards the side of the CPU data port. The data drivers themselves were not followed.
            - **S = THE R/W PIN, SETTLED.** Pad 8 -> V 4158 -> 2801 -> V 17467 -> 4364 = input of the big buffer 10 4356 (type 117) -> 4538 -> V 19229 -> 6317 over 12 -> bend x 20595 -> 6283 over 13 -> V 21191 -> 12194 over 13 -> V 20618 -> 12650 -> V 6843 -> 13776, 13882, 13950 ... -> 14857 -> 15066 -> 16811. High = read, by the pin's definition. (So the old name "first line" for row 16811 at 25 16756 is WRONG there: the strobe generators need R/W low, a write, as they should.)
            - **So the OR2's other input, NOR2 17 13858 = R/W high AND M low = the CPU reads from one page.** M = V 9379 / 15067 / 17231 (CORRECTED: V 10438 / 20268 is another wire, the FF98 strobe; the tracer joins them at x 9395 on row 13634) = output of NAND3 24 17210 (inputs 17266 = V 10927, 17301 = V 10953, 17335 = V 11083). A twin NAND3 24 17386 (output 17405 -> V 10471) shares V 10927. By use M = the palette's page FFB0-FFBF, low when selected, INFERRED; its inputs are not named.
            - **Twin:** NOR2 17 13754 = R/W high AND 13847 low -> 13778 -> V 4831 -> V 4121, going to the lower array: by use the same read control for the mapper (FFA0-FFAF), without an E2 input. INFERRED.
            - **Meaning, as read: palette read control = (CPU reads the palette page) OR (outside the picture AND FF91 D2).** FF91 D1 does the matching thing for the text dots, whose cells sit on CPU data wires. So both bits look like test features that put internal video data on the CPU data pins while the screen is idle: INFERRED, not proved. With either bit set the chip might drive the data bus against the CPU or RAM. Not tried on hardware; do not suggest it.
          - **DATA PIN DRIVE CONTROL: ONLY DURING A CPU READ (2026-12-23).**
            - **One wire, V 3613, enters all eight slices of the data port block** (stubs at 8800, 9187, 9562 ... 11460, one per slice). Taken as the output enable from that use; the transistors of the slice were not read.
            - Down V 3613 -> 12297 -> V 4096 -> 13360 = output of the two-stage buffer column 16 13348 (same cell as the FFDx strobe buffer; input row 13497, same sense) <- V 4103 <- 13952 = output of **NOR2 column 16 13928**, inputs 13987 and 14022.
            - 13987 = output of the inverter column 16 14032 <- 14092 <- step at x 4837 <- 14022 east of x 4842 = R/W (V 5426). One strip in the photo.
            - **So drive = R/W high AND wire Z low. During a CPU write the pins cannot be driven, whatever FF91 holds.**
            - **Z = OUTPUT OF NOR3 COLUMN 34 15712 = NOT (E1 OR E2 OR V 20357). SOURCE FOUND (corrects the first version, which ended at a latch column 26 18755; that cell is only passed over, its output 18763 feeds a RAM address selector).** Route from the pins back:
              - 14022 -> V 4632 -> 14231 over 17, 18, 19 (none of the flip-flop's known pins is at that height, columns 17 14184 and 19 14084 are the same cell) -> bend x 6920 -> 14440 over 20 -> V 7605 up -> 14369 over 21 -> V 8509 -> 13984 over 22 -> V 9060 -> **hidden sidestep under row 14510 to x 9028 (acid photo)** -> 14997 -> 14962 -> 14927 over 23 -> V 10025 -> 18871 over 24 -> bend to 18836 over 25 -> bend to 18800 over 26 (dodges that latch's pin on 18835) -> via (13005, 18800) -> V 13013 -> 17405 -> **hidden sidestep (13320, 17405) to (13350, 17300) (acid photo)** -> 17300 over 27 -> V 13890 -> 15343 over 28 and 29 -> 15378 -> V 15626 -> 15587 over 30, 31, 32 -> via (18183, 15587) -> V 18199 -> 16249 over 33 (passes over the FFDx buffer) -> V 18566 -> 15726.
              - FALSE JOINS avoided: via (9063, 14543) is a line counter bit; (13395, 17405) is a stub of 27 17366, not this wire. **Line above that calls 15587 -> 15378 -> 15343 -> 17300 "A14" is WRONG: that stretch is Z.** A14 goes by V 18713 (entry "V 14197 = A14").
            - **RESULT: data pins driven = R/W high AND (E1 OR E2 OR V 20357)**, with E1 = outside the picture AND FF91 D1, E2 = outside the picture AND FF91 D2.
            - **So either bit turns the data pins on for EVERY read cycle outside the picture, whatever the address.** No address and no E in that path. Together with E1 on the text dot drivers and E2 on the palette's read control: D1 = font dots to the CPU data pins, D2 = palette contents to the CPU data pins. Read from the gates, not tried.
            - **Consequence:** in a running machine every instruction fetch and data read during the border would meet RAM or ROM driving the same wires. (**Only with the TEST pin low; on a CoCo 3 the bits cannot be set, see "THE TEST PIN RESTS HIGH".**) Expect a crash; two outputs fight each other. FF91 D1 and D2 must stay 0. It makes sense only as a chip test feature, with no CPU system around it (purpose INFERRED).
            - **(CORRECTED: the third input is V 19533, and it is read, see "THE PICTURE/BORDER WIRE AND THE DATA PIN CONDITION, 1987".)** V 20357 = by elimination the normal case, "the CPU reads one of the chip's own registers". Not read.
            - Polarity of V 3613 (high = drive) is taken from the logic; the slice's transistors were not read.
            - **M and its twin contain E:** their shared input V 10927 is K = pin E. M's other two inputs are not named; this does not touch the result above.
            - Not checked: whether the 1986 chip has the same two bits.
          - **THE 1986 CHIP HAS THE SAME TWO FF91 BITS (2026-12-23).** 1986 coordinates. Read on the 50x photos; the tracer had missed the outputs.
            - FF91's clock pair drives four latches: 80 = D0, 101 = D5, **92 = D1, 102 = D2**. (92 and 102 were on the "not labelled" list.)
            - Four AND2 cells (NAND2 + inverter, middle row passes) in column 13:
              - 10133 AND 10202 -> 10097 -> 10063 = D of latch 92. 10133 = V 11357 = CPU data bit 1 (the wire list of the data bus section).
              - 10866 AND 10935 -> 10830 -> V 9825 -> 9500 = D of latch 102. 10866 = V 10093 / 10716 -> 14183 -> V 12733 = CPU data bit 2.
              - latch 92 Q (9782 -> V 10250 -> 9678) AND 9607 -> 9712 -> V 10742 -> 10445 going right.
              - latch 102's second output (9780 -> V 9945 -> 10271) AND 10342 -> 10377 -> V 11270 -> 10515, and 10341 going right.
            - (**The inverse of the TEST pin, so LOW in normal use; see "THE TEST PIN RESTS HIGH".**) **Shared input 10202 = 10935 = V 10250 = NOT test:** output 11110 of the inverter column 13 11100-11150 <- 11146 <- V 9607 <- 10268 over column 14 -> 10232 -> 10196 over column 15 -> V 7246 -> 10089 over column 16 -> V 6496 <- 10646 = output of the buffer column 17 10620-10830, input 10820 = the TEST pad (pad y 17238).
            - **Shared input 9607 = 10342 = V 11065 = THE R/W PIN (high = read), NOT "outside the picture" as on the 1987.** 8634 over column 12 -> V 13304 -> 9334 over 10 -> V 14357 -> 10210 over 9 -> V 15919 -> 14127 over 8 and 7 -> V 18583 -> 13922 -> V 19717 -> 13712 over 5 and 4 -> V 21851 -> 12707 over 3 and 2 -> V 24166 -> 9040 = output of the pad input buffer column 0 8878-9080. Its input 8878 -> x 25060 -> 8977 -> V 25230 -> 5205 -> the second pad down the right edge (pad 18 of maps/pads86.txt, R/W). The first pad (RESET, 4375 -> V 25200) is the row 8940 beside it and only passes column 0. Buffer sense taken from use.
            - **(The 1987 is the same after all.)** So on the 1986: **E1 = CPU read AND D1, E2 = CPU read AND D2, at any time, picture or border.** On the 1987 the same place takes the picture/border latch (PH), which was read from its own gates.
            - **What E1 does:** 9712 -> V 10742 -> 10445 over 12, 11 -> bend x 13870 -> 10416 over 10 -> via (14943, 10421) -> 10244 over 9 -> V 16040 / 16046 -> four gates in column 8:
              - three copies of one driver cell with a middle enable, 9720-9890, 10630-10790, 11295-11450. Enables 9795, 10703, 11366. Outer rows 9866, 10773, 11434 = **CPU data bits 0, 1 and 5** (wires of the data bus section). Other outer rows 9727, 10635, 11298 go to the text shift register. Transistors not read one by one.
              - OR2 12130-12250: 12169 OR 12204 (V 17231, the load signal) -> 12134 = V 17108, the select of the text shift register. So the register keeps loading while E1 is on.
              - Drivers for the other font dots not looked for.
            - **What E2 does:** 10377 -> V 11270 -> 10341 over 12 -> V 12603 -> 9646 = input of OR2 column 11 9576 (other input 9610 = 9334 = output of the NOR2 beside it, inputs 9262 = V 12720 and 9298 = NOT R/W (first written V 10743, a false join); CORRECTED, first written as "NOT 9368", which is the attributes wire C of another gate) -> 9576 -> V 14239 -> 9510 -> V 15796 -> 11123 over 8 -> V 16988 -> 8597 -> x 16710 -> 8440 -> x 16594, up the left side of the left array (the palette) -> row 4670, a control buffer, not one of the four address buffers. By use the palette's read control, as on the 1987.
            - **Data pins:** NOR3 column 13 10413: inputs 10445 (E1), 10517 (E2), 10483 (V 10291 <- 17488 = RAM or FF80-FFDF, READ 2026-12-24, see "THE 1986'S DATA PINS"; first taken for register reads by elimination) -> 10376 over 12 -> V 12633 -> 7796 = input of NOR2 column 11 7726. Its other input 7762 = V 13185 = 8738 = NOT 8774, and 8774 is V 13304 = R/W. **Output 7726 = CPU read AND (E1 OR E2 OR V 10291)** -> V 13873 -> 3996 (column 10). The last stretch to row 3675, which has a stub into all eight data port slices, is READ since (see "THE BOARD HOLDS THE BYTE").
            - **RESULT: with D1 or D2 set, a 1986 drives the data bus on every CPU read, at any address and at any time.** Worse than the 1987 (border only). From the gates, not tried. Keep both bits 0.
            - **False join on the way:** 10412 over column 10 does not cross column 9; the row 10423 west of it is another wire. Found because it led to a selector's output (column 6 16188).
          - **LUC DION'S VERSION 1.2 (2026-12-23) AGAINST THE GATES.** github.com/Frozenbeefpie/gime-measurements, doi 10.5281/zenodo.25545154, CC BY 4.0.
            - **Lines per field changed inside the frame: all eight cases of his section 13 come out of `gime_vcount.v` line for line** (`verilog/check_lpfmix.py`, 1986 gates; he measured the same on both chips). Includes the odd ones: picture everywhere, border everywhere, and a first line of 70 borrowed from the 50 Hz setting.
            - FF9C in CoCo 1/2 graphics: his table is the end-of-row rule (3-line row ends when bit 1 is set, 2-line row when bit 0 is set) starting from FF9C + 1; checked by hand for all 16 values.
            - **Palette mark: 1 CPU cycle on the 1986, about 3/4 on the 1987. EXPLAINED SINCE, both chips: see "THE 1986 PALETTE SELECT" and "THE 1987 PALETTE SELECT" below.** Known: the 1987's palette page gate M (24 17210) contains pin E, but its other two inputs are not named. E alone would give 1/2, E OR Q would give 3/4. (V 5220 = NOT A4 and V 6523 = NOT R/W, named since.) The 1986 page gates share timing inputs V 5220 / V 6523, not named; (named since; and row 9298 is NOT R/W, see "READ AND WRITE GATES OF THE PALETTE") row 9298 (palette read NOR2, column 11 9334) leads back to column 16 about 13219.
            - **A CONTRADICTION IN THE 1987 NOTES:** the select of the switches 0 9186, 9396, 9606 (address inputs of the upper array) is joined to K = pin E. The corner at (9955-9963, 9393-9427) was looked at on both layers and the join is real; so is the crossing of column 1. But if the upper array is the palette and its address followed E alone, the picture would be disturbed on every CPU cycle. So one of these is wrong or incomplete: the name "palette" for the upper array, what the switches' other inputs are, or K = E. OPEN, decides the mark question too.
            - **(WRONG WIRE: V 17123 is processor A0, not the select. See "THE 1986 PALETTE SELECT".)** 1986 palette select, part of the way: V 17123 -> 14271 -> V 19841 -> 14131 over column 5 -> 14168 over 4 -> V 21851 -> 14031 -> x 23008. Source not reached.
          - **1987 PALETTE ADDRESS SWITCHES: WHAT IS SETTLED, AND WHAT STILL DOES NOT FIT (2026-12-23).**
            - **The upper array IS the palette, now from its outputs.** 9485 -> x 9085 -> 9533 over 0 -> V 10060 -> 9707 = data pin of flip-flop 2 9616; 9625 -> 9705 over 0 -> V 9764 -> 9323 = data pin of flip-flop 1 9232. Clock of 1 9232 = V 10027, the text register's clock. The other four outputs not followed to a pin. **(FOLLOWED since, see "THE 1987's PALETTE OUTPUTS".)**
            - **Address inputs = four two-way switches:** 0 9186, 0 9396, 0 9606 and, new, **4 9068** (out 9241 -> V 11535 -> 9148 -> V 10671 -> 9009 -> V 9169 -> 8640).
            - **Their register side:** 0 9396 takes 9463 <- V 9704 <- 8520 = inverter pair 0 8448, 0 9606 takes 9673 <- V 9937 <- 9148 = inverter pair 0 9076, whose gate is poly from flip-flop 0 8568 above it (acid photo). 0 7940 and 0 8568 are on V 10027 too. So pixel colour bits, by use; their data wires (8031, 7927) not followed.
            - **Their CPU side:** 9568 = A1 (same net as 13704, checked again). 9359 (V 9189) and 9778 (V 9206) not named. **(Named since: A3 and A2.)**
            - **(WRONG, see "PALETTE SELECT SOLVED" below: row 9392 only passes over the inverter.)** **SELECT, CORRECTED: it is d = NOT K, not K.** Row 9427 west of column 3 bends up at x 11557 to 9392 = an output of the big inverter 3 9244 (both photo layers; the inverter's own input row 9427 starts with a rounded end at x 11578). 4 9068 gets the same output on the other side: 9392 -> (12005, 9392) -> V 11993 -> 9078. So the tracer's "over" join of 9427 across column 3 is false.
            - **(SOLVED, see "PALETTE SELECT SOLVED" below.)** **STILL OPEN:** d is also what drives the E pad (row 9322, the inverter's other output). Taken at face value the palette would be addressed by the CPU in half of every cycle, and the picture does not show that. Tested and NOT the cause: the corner at x 9963, the crossings of columns 1 and 2, the array's name, A1 being a raw pin. Left to check: the E pad's route (9357 / 9393 over columns 1 and 2), the unnamed switch inputs 9359, 9778, 9110, 9215, and the reading of flip-flop 9 10630 as E.
            - So no explanation yet for Luc Dion's palette mark of about 3/4 cycle.
          - **1987 PALETTE SELECT SOLVED: IT IS (ADDRESS TERM T) AND (E OR Q), WHICH IS 3/4 OF A CPU CYCLE (2026-12-23).** The contradiction above is gone: the select never was E or NOT E.
            - **What was wrong:** row 9392 at the big inverter 3 9244 was taken as its output. The E pad's row 9322 has vias inside the cell, 9392 has none: it passes over. The E pad's own route was looked at again (columns 0, 1, 2) and stands.
            - **Route of the select, from the switches:** 9393 / 9603 / 9813 -> V 9963 -> 9427 -> bend x 11557 -> 9392 -> (12015, 9393) -> V 11993 -> 9078 (also switch 4 9068) -> via (13067, 9078) -> V 13080 -> 9148 over 5 -> V 13705 -> 9357 over 6 -> V 14442 -> jog y 9600 -> V 14468 -> 10404 over 7 -> bend x 15560 -> 10439 over 8 -> V 16483 -> 10821 over 9 -> V 17506 -> 11065. The part from 10404 to V 17506 is the older route of "d", not looked at again today.
            - **Driver = AND2 10 11050 (acid photo):** the inverter half is at the TOP, so 11065 is the OUTPUT and 11101 and 11170 are the inputs.
            - **Input 11170** bends down to 11205 = output of the two-finger inverter 10 11195-11290; its input 11275 -> V 17202 -> 10612 = output of **NOR2 9 10526** (acid photo: two N in parallel, two P in series). Inputs: 10543 = V 16344 = flip-flop 8 9236 = **pin Q**; 10578 = V 16602 = flip-flop 9 10630 = **pin E**. So 11170 = E OR Q.
            - E follows Q by a quarter cycle, each high for half: E OR Q is high for 3/4 of the cycle. **That is the length of the palette mark Luc Dion measured on the 1987 (about 3/4).**
            - **Input 11101 = T** -> V 17505 -> 12058 -> V 11083 = input +125 of M (NAND3 24 17210), so M = NOT(E AND V 10953 AND T). T -> 17580 -> V 12159 -> 18243 -> V 12949 -> 18417 -> V 13784 -> 18556 -> V 14680 -> 19463 over 29 -> V 15742 -> 19742 -> V 16476 -> 19812 -> V 17286 -> 19532 -> V 18794 -> 20159 -> V 19648 -> 19810 -> V 21054 -> 19496 = output of NAND2 37 19450 (acid photo; inputs 19461, 19531).
            - **(CORRECTED, see the next entry: T very likely stops at column 29; everything after "18556 -> V 14680 -> 19463" in the route of T is then another wire.)** **NOT PROVED:** which addresses T covers. It must include the palette page by use, but its gate sits among the row length logic and both inputs go to many other gates there, so one of the passes over columns 28 to 35 may still be a false join. Which level of the select means "CPU" was not read from the switch. The 1986 select (mark of 1 cycle) was not read; expected there: no E OR Q term.
            - **False joins found on the way:** 9078 across column 5 (gap x 13078-13095, 9078 on the right is the output of an AND-OR gate); 18556 across column 27 (gap x 13727-13780).
            - **Cells missing from the map:** AND-OR gate + inverter, twice: column 5 9056-9250 and 9823-10020.
            - **(DONE, see the next entry: no older reading changes.)** **RECHECK: TYPE 260 PINS.** In the copies seen (10 11050, 26 18154 not flipped; 27 18432 flipped) the output is at +15 when the map says NOT flipped and at +120 when flipped, the opposite of the pin list used so far. Older AND2 readings of type 260 may have output and input swapped.
          - **TYPE 260 RECHECKED, AND THE PALETTE'S ADDRESS TERM T NARROWED DOWN (2026-12-23).**
            - **AND2 types 260 and 266 are one cell, drawn upside down to each other.** Acid pictures of all 44 copies compared with 10 11050 both ways up; every copy is clear. Type 260: output +15 when the map says not flipped, +121 when flipped. Type 266: the other way round (+121 / +15).
            - **No older reading changes.** The type 260 gates used in these notes (8 5742, 10 11536, 11 5218, 30 18538, 36 14662, 37 15850) were read with the right output, or only named as a load.
            - **(SETTLED: it is not on T at all, false join at column 36, see "T COMES FROM A FIVE-INPUT ADDRESS GATE".)** **NAND2 37 19450 (output 19496) does not look like an address gate:** its inputs 19461 and 19531 also go to many row length gates in columns 36 and 37.
            - **(CORRECTED, see the next entry: the twin leaves at x 14187, before column 28. It never reaches column 29.)** **The twin page term** (17510, NAND3 24 17386) -> V 11394 -> 18173 -> V 12191 -> 18383 -> V 13094 -> 19010 over 27, 28 -> (15129, 19009) -> V 15129 / 15130 down to about 19556. FALSE JOIN: this row ends there; the row 19009 of NAND5 29 18816 starts with its own rounded end at x 15145.
            - **(WITHDRAWN for the twin, see the next entry.)** **Both page terms arrive at one cell missing from the map: column 29, 19410 to 19590** (T at 19463 from the left, the twin at about 19565). The row 19463 on its right side starts at x 15455 with what looks like a rounded corner, so it is LIKELY another wire. Not proved: the end is partly hidden.
            - **Seen in the acid photo:** four gates in a row (two of them narrow on the N side) and a fifth, single gate next to the 19565 contact. (WITHDRAWN: the twin does not come here.) INFERRED: the fifth is an inverter, so the twin = NOT T. That would fit one address bit, A4, telling FFB0-FFBF from FFA0-FFAF, with V 10953 as the common part.
            - **BUT** a select of A4 AND (E OR Q) alone would disturb the picture on every access with A4 = 1. So the cell must hold more than plain A4, or one more link is wrong. OPEN. Next: read that cell transistor by transistor with its metal 1.
            - V 10953 goes up to a via at (10969, 12813) -> row 12813 to the right, not followed.
          - **THE TWIN TERM (17510) ENDS AT COLUMN 28, NOT 29; MOST LIKELY ITS DRIVER FOUND (2026-12-23).**
            - **FALSE JOIN:** row 19010 right of column 27 bends down at x 14187 to y about 19080, then right to a contact at (14238,19097). The row 19009 inside column 28 has its own rounded end at x 14210 and is another wire. So V 15129/15130, V 15547, 20022, 19986, 20963, 19356 and the row length gates of columns 34/35 are NOT the twin.
            - **27 18956 and 28 18505 are the same folded inverter:** gate contact and output diffusion in the middle, supplies at both ends. Read from the photos: the ring via on the bottom row (19045 / 18591) is the input, the top row (18975 / 18521) the output. The middle row (19010 / 18556) only passes. For 28 18505 this agrees with the older reading. So these inverters drive neither the twin nor T.
            - **(WITHDRAWN, see the next entry: the cell is the FULL ADDER 28 18912, the contact is its own inner wiring, and the twin only passes over it.)** **The cell:** column 28, about 18930 to 19205, missing from the cell map. The contact (14238,19097) leads to a poly strip that crosses no transistor and ends at a second contact (14345,19107): a jumper, not a gate. So the twin is LIKELY an OUTPUT of this cell. Not proved: the metal 1 from there to a drain is not read.
            - **Rows that reach the cell:** 18940 from the left (V 14084 -> 19324 -> V 11993 -> 19605); 19009 (shared with NAND5 29 18816 input +193, V 15129 and V 15770); 19079 on the right (x 14497 to 14775). Which are its inputs is not read. 19149 and 19184 run on across it.
            - **(WITHDRAWN, see the next entry: column 29 19401 is a full adder too, and T's row is not one of its pins.)** **T:** column 29 19410 to 19590 looks like the same kind of cell (same upper part in the acid photo), so T may be an output there in the same way. T's rows next to columns 27, 28 and 30 were looked at again: no bend. Whether T stops at column 29 is still OPEN.
            - **V 10953** = via (10969,12813) -> row 12817 -> V 12282 / 12281 -> row 10754 = input +194 of NAND5 4 10560, and V 12784 -> row 10265 of NAND4 4 10176 (+89). Only loads so far; its driver is not found. **(WRONG: these loads belong to V 10978 next to it. V 10953 = pin Q, see "THE PALETTE'S WRITE SIGNAL".)**
            - So "T = palette addresses" and "twin = mapper addresses" remain UNPROVED. The (E OR Q) part does not depend on them.
          - **(WRONG about A9: it is FFA0-FFAF, false join at column 33.)** **THE TWIN TERM IS NOT A9, FOLLOWED FROM GATE TO ADDRESS WIRE; THE TWO "UNMAPPED CELLS" ARE FULL ADDERS (2026-12-23).**
            - **The two cells** at column 28 18912 and column 29 19401 are the video address adder cells found on 2026-12-22 (read further down in these notes). They are only missing from maps/cells87.csv. SEARCH THE NOTES before calling a cell unknown.
            - **Bonus for the adder:** the contact at +185 joins a metal 1 strap down the left side to a second contact at +498 (28: x 14238, y 19097 to 19410). That is the link from the XNOR node q to the inverter p, marked (i) in `verilog/gime87_adder.v`: now seen, not inferred.
            - **The twin's route:** 19010 -> bend at x 14187 -> 19079 over the adder 28 18912 -> via (14765,19078) -> V 14756 -> 20197 over the adder's second half in column 29 (map: "361 at 20144", wrong) -> bend at x 15840 to 20232 (stacked bends: 20196 -> 20232, 20232 -> 20268) -> over 30 20122 -> V 16559 -> 18764.
            - **Driver: 31 18746 to 18882, one strong inverter with three fingers** (map: two type 365). Acid photo: outputs at 18767 and 18834, supplies at 18800 and 18868, one gate contact at (16883,18863). Its input is row 18868.
            - **Input:** 18868 -> V 17278 -> one track right at y 18800 -> V 17312 -> 17821 over 32 -> V 18117 -> one track right at y 18205 -> V 18142 -> 19566.
            - **19566 is on the route followed earlier from the A9 pad** (16425 -> 20127 -> V 20216 -> 19670 -> 19566). So the twin = NOT A9, as far as that pad route holds; it was not looked at again.
            - **TRAP, three stacked jogs at x 18075-18145, y 18205-18275:** V 18110 (above) -> V 18142 (below), V 18075 (above) -> V 18110 (below). So rows 18309 and 19182 are not this wire, and the upper via (18143,18170) is not A9: the old A9 route beyond that point (18171, V 14698, 18486, 18592) belongs to another wire.
            - **What it means:** NAND3 24 17386 = NOT(V 10927, V 10953, NOT A9). One plain address bit is not a page decode, so the names "mapper term" and "palette term" for this pair have no support now. The rest of the address would have to be in V 10953.
            - **(DONE, see the next entry: T comes from NAND5 36 20272.)** **T:** 19463 (+62) is no pin of the adder in column 29, so T passes there as well and its route to the east is open again, with NAND2 37 19450 as the end not yet explained. Look for stacked bends along it as here.
          - **T COMES FROM A FIVE-INPUT ADDRESS GATE, BUT AS TRACED IT IS NOT THE PALETTE PAGE (2026-12-23).**
            - **Route, every corner looked at in the photo:** 19463 -> V 15740 -> jog left at y 19708 -> via (15725,19742) -> 19742 -> V 16470 -> 19812 -> V 17280 -> 19530 -> V 18790 -> 20159 over 34 -> via (19640,20158) -> V 19645 -> 19810 over 35 -> via (20430,19810).
            - **FALSE JOIN AT COLUMN 36:** from that via T goes in metal 1 under the metal 2 strip at x 20460, turns down in its shadow (V 20466, 19800 to 20148) and comes up at (20466,20159). It does not go on along row 19810.
            - **FALSE JOIN AT COLUMN 35:** row 20159 right of x 19680 is another wire (row 20124, bends down at x 19680). So V 20216, 20439, 20613 and the inverter 36 20530 are not T.
            - **Driver of T = 36 20145 to 20275, the same strong three-finger inverter as 31 18746** (output 20159, input 20264).
            - **Its input:** 20264 -> U-turn at x 21145 -> 20299 = output of **NAND5 36 20272** (acid photo: five N in series, five P). So **T = AND of rows 20334, 20369, 20404, 20439, 20474.** Left row 20299 is not the output: it bends down at x 20470 and is input 20334.
              - 20369 = buffer 37 19956 = **A7, corrected, not A6** (V 20948 -> 20019; input 20195, see next entry).
              - 20439 = buffer 37 20448 = **A5** (bend at x 21210 to 20505; input 20683, the A5 pad by V 21800).
              - 20474 = buffer 36 20622 = **A4, LIKELY** (V 20188 -> 20683; input 20857 -> V 21126 -> V 21244 followed down to y 21778, toward the A4 pad at the bottom).
              - 20334 = 20299 -> bend at x 19500 -> 20332 -> V 19364 -> 20683 -> V 18177 -> 20753 -> V 18677 -> 20648 = output of **NAND4 33 20492**: rows 20509, 20543 (the same A4 wire), 20578, 20613. Three inputs not named.
              - 20404 = V 20466 -> 20648 -> V 18706 -> top end about y 19693, not followed.
            - **(SOLVED in the next entry: A6 and A7 were swapped, and NOT A6 is the unnamed input 20404.)** **All three address buffers are the same cell (type 117), so A4, A5 and A6 enter with the SAME level.** FFB0-FFBF needs A6 = 0 with A5 = A4 = 1. So T cannot be the palette page as traced. Either a link further west (between NAND5 and the palette select AND2 10 11050) is still wrong, or T is another address range. OPEN. The (E OR Q) input is not touched by this.
            - **Row length logic, by the way:** NAND2 37 19410 (inputs 19461, 19531 = m64; output 19496 -> V 21048 -> 19810 from the RIGHT) drives an input of the wide NAND at column 36 19656-19895 (six P gates; missing from the cell map). LIKELY the "x5 m64 for A4" term noted as not followed, if 19461 is x5.
            - Next: name 20404 and the inputs of 33 20492; then walk T's western half (10 11050 to 26 18154) again corner by corner.
          - **A6 AND A7 WERE SWAPPED AT THE PADS; T CARRIES THE xxB0-xxBF PATTERN (2026-12-23).**
            - **The swap (metal and acid photo):** A7's pad row 19038 goes up to metal 2 by the via (21815, 19038), runs down V 21818, bends at y 20195 -> buffer 37 19956 (20195 -> 20019). A6's pad row 20139 STAYS in metal 1: no via at (21818, 20139). It turns down exactly under A7's wire (the acid photo shows this rounded corner), runs on under A5's metal 2 and comes out at y 20963.
            - **A6:** 20963 -> buffer 37 20785-20975 (same layout as type 117; the map shows t220u + t434) -> 20787 -> V 21145 -> 20963 left of column 37 -> **inverter 36 20922** -> 20928 = NOT A6 -> V 20466 -> 20403 = input 20404 of NAND5 36 20272. NOT A6 also goes 20648 -> V 18706 -> via (18706, 19671) (missed by the tracer) -> 33 19548, V 17967, 32 19190 and 32 18946, a bank of five-input gates.
            - A5 (V 21818 below 21270, via (21805, 21275)) and A4 (V 21244 -> 21800 -> x 20700 -> A4 pad) are now followed to their pads.
            - **So T = A7 AND NOT A6 AND A5 AND A4 AND X.** The first four are exactly xxB0-xxBF. PROVED as wiring; that the buffers do not invert is by use (the same cell type feeds the FFxx decoder).
            - **X (row 20334) = output of NAND4 33 20492, NOT IDENTIFIED.** It should be FFxx or contain it. X also feeds 35 20178, 35 19934, and data inputs of the switches 32 20598 and 33 20712. **(CORRECTED in the next entry: the other input of 33 20712 is NOT A4's wire; 20543 is not A4 either.)** Inputs of 33 20492: 20509 = NOT of 34 19168's output (from NAND8 34 19582 and 34 19316); 20543 = A4 as traced; 20578 = output of NAND2 31 18608 (18624, 18694); 20613 -> 33 19936.
            - **T's western half rechecked corner by corner, no error:** 11101 -> V 17505 -> 12065 -> V 11080 (small jogs at y 15100-15400, 15850, 16120) -> under a metal 2 bend at y 17370-17480 -> 17580 -> V 12159 -> 18243 -> V 12949 -> 18417 -> V 13784 -> 18556 -> V 14680 -> 19463, over 29. The vias 11065 and 11101 at x 17505 are two wires.
            - **Type 161 (NAND4): output +155 confirmed** (35 20178: the row at +121 is an input that passes through).
            - 35 20552 (t156u) drives the pin Z7 (20683 -> V 19647 -> 21704); row 20648 only passes over it.
            - Nothing else changes: the FFCx / FFDx decoders take A6 and A7 at the same level.
            - Next: X (inputs of 33 20492).
          - **(X is NOT T's fifth input: that is FFxx, see "THE 1987 PALETTE SELECT IS FFB0-FFBF".)** **X, T'S FIFTH INPUT, IS AN OR OF FIVE DECODES; FFxx STILL NOT SHOWN (2026-12-23).**
            - **X = NAND4 33 20492 (20509, 20543, 20578, 20613), all four low when active:**
              - 20509 = NOT of 34 19168's output 19217 = the outputs of **NAND8 34 19582** (19601) AND **NAND6 34 19316** (type 124: output +5, inputs +40 to +215; six gates counted in the acid photo).
              - 20543 = output (20404) of **NAND8 32 20098** (V 17965). NOT A4: A4's row 20543 from the east bends up at x 18605 to 20473, short of the pin's stub.
              - 20578 = output (20334) of **NAND5 33 20144** (V 18150).
              - 20613 = output of **NAND2 31 18608** (inputs 18626, 18694) -> V 17174 -> 20020 -> bend at x 18175 -> via (18168, 20090) -> V 18176.
            - **Inputs of NAND5 33 20144, by wire:** 20159 = V 18732 (also 34 19934, 34 20308, 34 19582); 20194 = V 18640 -> 20473 -> V 19619 -> 20822; 20229 = V 18595; 20264 = V 18818 -> 20369; 20299 = V 18612 -> 20438 -> 20404. NAND5 34 20308 shares four of these. None is named from a pad yet.
            - **A7 true** = 20020 (35) -> V 19508 -> 19042 -> inverter 34 18980, and V 18700 -> 19636 of 33 19548, which also has NOT A6 (19671).
            - **Two sister gates mix the same decodes:** 33 19936 (output 19950 -> V 18651) and 32 19900 (output 20055 -> 20613 of column 34). Three outputs, each a different mix, then two-way switches: that is how an **encoder for the device select pins S0, S1, S2** would look. **(PROVED for S1 in the next entry.)** INFERRED here.
            - **(CORRECTED and closed in the next entry: V 6933 / 20305 is S0, not S1.)** **S pads followed back:** S2 (x 5264) -> 21670 -> 21751 -> 21717 -> V 18850 -> row 16912, strong inverter 34 16835-17034. S1 (6370) -> V 6933 -> 20305 -> column 20 20166-20332. S0 (7462) -> V 6912, not followed. The gap between these drivers and the switches is not closed.
            - **Switch 33 20712:** inputs 20753 = X and 20857; output 20893 -> bend at x 18190, down. 20857 goes east, bends into row 20893 at x 20460 -> V 21685 up to y 12166. It crosses A4's buffer row by the same height only: FALSE JOIN at column 36 (left 20857 and right 20857 are two wires).
            - Switch 32 20598: input X, output 20789 -> jog at x 17225 -> 20823 west to x 15100, not followed.
            - **Meaning for T:** if X is an encoder bit that is high for the I/O page, it can stand in for FFxx. That is a guess. The FFB0-FFBF reading rests on the four proved address inputs.
            - Next: V 21685 (which pad or gate at y 12166), row 20823 west, then name 20229 / 20264 / 20299.
          - **(WITHDRAWN as far as T goes: T's fifth input is FFxx, not X; two stacked wires at (19365, 20400) were read as one, see the next entry. X -> pad S1 still stands.)** **T'S FIFTH INPUT X IS THE S1 BIT: FOLLOWED FROM THE GATE TO THE PIN (2026-12-23).** All corners looked at in the photos.
            - **X -> S1:** X (20753) = data input of the two-way switch 32 20598 -> its output 20789 -> jog at x 17225 -> 20823 -> bend at x 15095 to 20927 -> over 28 -> bend at x 14180 to 21000 -> bend at x 12970 to 20930 -> bend at x 11530 to 20862 -> bend at x 10525 to 20997 -> bend at x 9470 to 20897 -> via (8290, 20897) -> V 8297 -> via (8285, 20758) -> 20758 over 21 -> bend at x 7725 to 20724 -> inverter column 20 20658 -> strong inverter 20 20792 -> 20829 -> V 6968 -> 21717 -> **pad S1** (x 6370).
            - **The tracer misses the overlaps at x 12970 and x 11290:** at each a metal 2 jog lies over a metal 1 wire. At x 12970 row 21000 left of the via (12933, 21000) is another wire, V 12976.
            - **S0:** pad (x 7462) <- V 6933 <- 20305 <- strong inverter 20 20166-20332 <- 20375 <- inverter 20 20362 <- 20410 <- V 7582 <- 20687 <- V 8184 <- 20967 <- V 9385 <- 20687 <- jog at x 11290 <- 20721, east to x 12430. Not followed further.
            - **S2:** pad (x 5264) <- V 18850 <- strong inverter 34 16835-17034 <- switch 34 17026, data 17192 <- V 18651, by its place the output 19950 of the sister gate 33 19936 (V 18651 is in pieces between y 17715 and 18179; the joint is LIKELY, not seen).
            - **So the three sister NAND4s are the encoder for the device select pins.** Each S bit then has a two-way switch, so the pins do not always show these decodes; what the switches choose is not read.
            - **(WRONG, see the next entry.)** **Consequence for T:** palette page = A7, NOT A6, A5, A4 AND the S1 bit. This is only right for the palette if S1 is high for FFB0-FFBF and low for xxB0-xxBF outside the FF page. NOT READ: the five decodes must be named first. No published S code table was found.
            - **(CORRECTED in the next entry: NOT A7 = 19112; 19845 and 20857 only pass over their cells.)** **More wires:** NOT A7 = 19077 (inverter 34 18980). 33 19548 (inputs 19601, A7, NOT A6, 19706, 19741) -> 19567 -> V 18595 -> 19845, a middle input or output of a gate the map splits into 33 19748 and 33 19842. Row 20857 left of x 20460 <-> V 21685 is the other side of inverter 35 20762 (20822), so 20822 and V 21685 are inverses. V 21685 ends at the cell column 36 12162.
            - Next: name 20822 / V 21685, 20229, 20264, 20299, 20159 from the pads (A0-A5, R/W).
          - **THE 1987 PALETTE SELECT IS FFB0-FFBF: T'S FIFTH INPUT IS FFxx (2026-12-23).** T = FFxx AND A7 AND NOT A6 AND A5 AND A4. All five inputs of NAND5 36 20272 are now named.
            - **The mistake:** at (19365, 20335-20404) two wires lie on top of each other. **Upper metal:** row 20334 (T's input) bends down at x 19368 and goes left on row 20404. **Lower metal:** X comes up V 19362 from (19365, 20683), runs left hidden under row 20404 and goes up V 19305. The acid photo shows both: the lower wire from above ends at the via (19365, 20335), nothing below it down to y 20395, and the hidden corner has its own outline. The tracer, and I, joined them.
            - **T's fifth input followed to FFxx:** 20334 (over 35 it is row 20299, step at x 19500) -> x 19368 -> 20404 over 34 -> bend at x 18700 -> 20438 -> via (18612, 20438) -> V 18618 -> 20299 over 33 -> via (18143, 20299) -> V 18149 -> 20195 -> via (17920, 20195) -> V 17927 -> past via (17922, 19637) and via (17935, 19600) (missed by the tracer, seen in the acid photo) -> V 17931 -> jog at y 18790 -> V 17912 -> via (17903, 18587) -> **row 18589 = FFxx**, named earlier from decoder 28 16338.
            - Same net, other loads: 19637 (32 19562), 20195 (32 20098), 19601 (33 19548), 19251 (32 19190), 19007 (32 18946), 18728 (32 18640), 20299 (33 20144), 20404 (34 20308); up the lower metal from via (19365, 20335): 20089 (35 19934), 20054 (34 19934), 19810 (34 19582). An FFxx enable on the whole decoder bank, as it should be.
            - **False joins across a column, by the rounded ends:** row 19811 left of column 34 steps up to 19775 at x 18905 (input +193 of 34 19582) and is not 19810 on the right; row 20196 left of column 32 is A8 and is not 20195 on the right; 20195 left of column 33 is FFxx and is not 20194 on the right.
            - **Whole select:** FFB0-FFBF AND (E OR Q), three quarters of a CPU cycle, as Luc Dion measured on a 1987. R/W is not in it. The 1986 select is still to be read.
            - **Strong inverter with one gate contact in the middle row** (34 19028-19125, 35 20808-20905, 33 19797-19895; the map splits it into two halves): the INPUT is the outer row with ONE via, the OUTPUT the outer row with TWO vias; the middle row only passes over. So **NOT A7 = 19112** (input 19042), **20822 = NOT 20892**, **19880 = NOT 19811**.
            - **A6 true** = 20957 -> bend -> V 20063 -> 20892 and 19985 -> V 18768 -> 19775 (33). Hence 20822 -> V 19619 -> 20474 -> V 18644 -> 20194 = **NOT A6**.
            - Five-input gate 33 20144 = 20159, NOT A6, 20229 (= NOT 19811), 20264, FFxx. Open: 19811, 20159 (V 18737), 20264 (V 18824). Then the S0-S2 codes can be written down.
          - **THE 1986 PALETTE SELECT IS FFB0-FFBF, ADDRESS ONLY: NO E, NO Q, NO R/W (2026-12-23).** `pal_sel` in `gime_regsel.v`.
            - **Select wire V 17313:** end row (15418, 17337 in column 8; 18802, 18837 in column 7) of all four palette address switches. Back from there: 15418 -> V 15448 -> V 15460 (12494-11717) -> 11709 -> V 14614 -> 11671 -> V 13179 -> 11462 over column 11 -> 11458 -> V 12073 -> 11352 = output of the buffer column 12 11222-11326 (inverting; input 11247) -> step x 11640 -> 11283 over columns 13 and 14 -> V 8440 -> 11910 over column 15 -> V 7625 -> 12080 = output of **NAND6 column 16 12080-12290**.
            - **Its inputs:** 12117 and 12150 = A4 (one wire on both, V 6657 = V 5183), 12187 = A5 (V 6580 = V 4157), 12222 = A7 (V 6373 = V 5148), 12257 = NOT A6 (V 6773 = V 6765), 12290 = FFxx (V 7690 = V 6797). A5, A7, NOT A6 and FFxx are the same wires as in the FFA0-FFBF gate column 16 14565. That gate has V 5220 = NOT A4 where this one has A4; neither has a timing input. The spare sixth input is tied to A4.
            - **So both of Luc Dion's palette marks follow from the gates.** 1986: the palette address switches to A0-A3 for as long as the address is there = 1 cycle. 1987: the same address AND (E OR Q) = 3/4 cycle. No R/W in either, so a read should make the same mark. Whether FFxx itself is gated by a clock on the 1986 is not read; the measured full cycle says no.
            - **WITHDRAWN: V 17123 as the select.** It is processor **A0**: V 13196 -> 14744 -> V 14640 -> 12934 through the mapper's bit 0 switch in column 9 (in on the left, out on the right) -> 12936 -> V 16333 -> 15383 through the bit 0 palette switch -> V 17123. The long walk east over columns 7-1 was A0 going to its other loads. Agrees with the bit 1 switch 17162, whose same row 17300 is on V 16206 = V 8872 = A1.
            - **Order of these switches (type 186):** output, its inverse, input a, ..., input b on the row before the end, select on the end row. A data row can run straight through the cell and leave on the other side.
            - **Column 8 18625 and 18838 are NAND4s with the output on the row away from the three oval contacts:** inputs 18660 = A0, 18695 = A1, 18728, 18763; the lower one 18868 = NOT A0 (inverter 19009/19044), 18903 = A1, 18937, 18973. Address decoders, not followed.
            - **Tool notes:** column 16 has no index in `cells86/metal/index.json` (it sits on a seam), so `look86.py 16 ...` crashes and leaves an old output picture in place. Faint rings at plain crossings are not vias: compare with a known one next to it.
          - **1987: WHAT THE DEVICE SELECT GATES DECODE (2026-12-23).** Every pin listed was followed in the photos; "low" outputs, one gate per page group.
            - **Wires named:** 20264 (V 18824, V 17901, V 19338) = **NOT FExx**: up V 17230, one track right at y 18728 to V 17255 -> 17473 -> 17229 -> V 14846 -> 16286 = output of decoder 28 16000. 20159 (V 18737) = NOT A7. 20229 = 19880 (left) = 19741 = **NOT A4**. 19811 = **A4**. 19950 left of x 19617 (V 19618) and 19706 of column 33 = A5. **19426 / 19705 (34) / 19845 / V 18916 / V 18018 = NOT A5** (corrected, next entry). 19671 (34) = 19391 = 19775 (33) = A6. 19810 (right) / 20089 = FFxx (as noted before).
            - **FALSE JOINS found:** row 19496 between x 18128 and 18155 (bare chip: left piece = A7, right piece = A4); V 17230 at y 18705 (upper piece = A4 turns left, lower piece comes from V 17255); 19216 at x 18655 (steps down to 19250 = A5; it does not join the via (18687,19217)); V 18079 at y 18270 (comes from V 18055); 20404 and 20438 at column 33; 20055 left and right of column 33.
            - **Gates:**
              - NAND5 33 20144 = FFxx, NOT FExx, NOT A7, NOT A6, NOT A4 = **FF00-FF0F and FF20-FF2F, the two PIAs.**
              - NAND5 34 20308 = the same with A4 = FF10-FF1F, FF30-FF3F. NAND5 34 19934 = NOT A7, A6, A5 = FF60-FF7F. NAND2 34 20144 joins these two, inverter 34 20518 turns it: one line, low for the **unused I/O areas**.
              - (The first version read A5 for NOT A5 on the other four gates and so put them at FF60-FFFF. See the next entry.)
            - **M = V 18079 -> V 18055 -> 18066 = NOT Q (pin +226) of latch 32 17840, whose data is D2.** **It is FF90 D2, the documented SCS bit** (write strobe followed, see "THE SCS BIT IS FF90 D2").
            - **Two more selects share one enable E (V 16579):** NAND2 31 18608 (18624, E) -> W2 = V 17174 = 20020; NAND2 31 17596 (17647, E) -> 17682 -> V 17451 -> jog at y 18518 -> V 17424 -> 19986. They are the internal and the cartridge ROM, by the board wiring (next entry). The older note that 18608 takes A4 on pin 18694 is WRONG: the row ends over A4's jog without a via, and its other end is V 16579.
            - Pins (corrected): 32 19900 has inputs 19917, 19952, 19986, 20021 and output 20055 -> V 18113 -> V 18088 -> 20649.
            - **Doubt on an older entry:** "A3 = ... 19357 -> V 16476 -> V 17338" joins 19706, which is A5 here. One of the crossings at columns 31 to 33 is false.
          - **1987: THE S0-S2 CODE TABLE IS READ, AND IT FITS THE BOARD'S 74LS138 (2026-12-23).** `verilog/gime87_devsel.v`, proved by `check_devsel87.py`; a copy with one wrong bit fails.
            - **The fault found:** the vias (19615,19950) and (19680,19950) are two wires. West = A5. East = 19950 over 35 -> V 20243 -> 20544 = output of the strong inverter 36 20526 (input 20613 -> V 20212 -> 20439 = A5): **NOT A5**, also on V 19682 -> 19845 -> V 19451.
            - **NAND6 34 19316:** 19356 = NOT A7 (metal 2 row 19321 from the via (18735,19321) steps down at x 18785 over the metal 1 wire V 18798); 19391 A6; 19426 NOT A5; 19461 NOT FExx; 19496 FFxx; 19531 = V 18594 -> jogs at y 19185 and 19010 -> V 18595 -> 18379 -> V 17997 -> 18135 = Q of latch 32 17840. So **FF40-FF5F while D2 is 1 = SCS.**
            - NAND8 34 19582 = FF50-FF5F while D2 is 0. NAND8 32 19562 / 32 20098 = FF48-FF4F / FF40-FF47 while D2 is 0.
            - **Switches 32 20598, 33 20712, 34 17026: all three selects are the TEST line** (20615 and 20718; 17226 -> V 19472). They only matter in test mode. The table assumes the inputs from the encoder gates are the normal ones.
            - **S0 = 33 20492** (switch 33 20712 -> 20893 -> 20927 over 32 -> 20859 west; the middle of the way to row 20721 not followed, by elimination), **S1 = 32 19900** (switch 32 20598; not 33 20492 as an older entry says), **S2 = 33 19936.**

              | S2 S1 S0 | when | 74LS138 output on the board |
              |---|---|---|
              | 0 0 0 | NAND2 31 18608 | Y0 = ROM |
              | 0 0 1 | NAND2 31 17596 | Y1 = CTS, cartridge ROM |
              | 0 1 0 | FF00-FF0F, FF20-FF2F | Y2 = both PIAs |
              | 0 1 1 | FF10-FF1F, FF30-FF3F, FF60-FF7F | Y3, not connected |
              | 1 0 0 | FF40-FF47, D2 = 0 | Y4, not connected |
              | 1 0 1 | FF48-FF4F, D2 = 0 | Y5, not connected |
              | 1 1 0 | FF40-FF5F with D2 = 1, FF50-FF5F with D2 = 0 | Y6 = SCS |
              | 1 1 1 | everything else | Y7, not connected |

            - **Independent check:** board wiring from the Color Computer 3 schematic redrawn by Ty Sopko (colorcomputerarchive.com): S0, S1, S2 to A, B, C; Y0 ROM, Y1 CTS, Y2 PIAs, Y6 SCS. The four used outputs all agree. The level of the pin drivers is taken from this wiring, not from the die.
            - **Y4 and Y5 split FF40-FF4F in two halves of eight.** That looks prepared for a disk controller inside the machine (control latch, and the controller chip at FF48-FF4B), which the CoCo 3 never had. INFERRED.
            - Still open: Z = A3 by the slot rule. (The latch enable and the ROM gate inputs: next entry.)
          - **1987: THE SCS BIT IS FF90 D2, STROBE FOLLOWED; THE TWO ROM SELECTS TRACED ONE LEVEL BACK (2026-12-23).**
            - **FF90 strobe:** 15239 -> V 16363 -> **hidden step at y 16320** -> V 16335 -> small step at y 17150 -> V 16340. Vias at 17228, 18102 and 18555, each to an inverter beside a latch: 31 17176 (latch 31 17270), 31 18064 (31 17746, D1), 31 18518 (31 18200). Row 18102 goes on over 31 -> via (17355,18100) -> V 17355 -> (17355,17787) -> 17787 -> inverter 32 17734 beside **latch 32 17840 (D2)**. Whole run looked at in metal and acid. So these four latches are FF90 bits. Data of 31 17270 and 31 18200 (row 18485) not named.
            - **Correction:** row 17926/17927 is NOT the enable. On latches 31 17746, 31 17270 and 31 18200 (17927, 17403, 18380 on V 16551) it is the CLEAR. Row 17926 right of x 17125 is another wire (via (17137,17926)); the row left of it ends at x 17065.
            - **ROM gates, pins:** NAND2 31 17596: inputs 17647 and 17717, output 17682. NAND2 31 18608: inputs 18624 and 18694, output 18659. Shared input = V 16579 (17717, 18694) -> 19043 -> via (14773,19042) -> V 14773, stepping left at y 18925 to V 14757, going up. Not followed further. (The wire from via (14787,18765) is its neighbour.)
            - **Cartridge ROM input 17647:** via (16367,17648) -> V 16377 -> 17927 over 30 -> (15700,17927) -> (15700,17857) = output of NAND4 29 17700. The via (16312,17648) beside it is another wire. That NAND4 takes the outputs of NAND6 29 17444 (17681 -> 17717) and NAND6 29 17866 (18101 -> V 15590 -> 17822), and 17752 (V 15513 up), 17787 (V 15513 down), the last two not named.
            - **Internal ROM input 18624:** via (16430,18624) -> V 16436 -> 18380 over 30 -> (15908,18380) -> V 15908 -> 18625 = output of NAND5 29 18596. It takes the outputs of NAND4 29 18398 (18555 -> 18658), NAND4 30 17560 (17718 -> V 15545 -> 18729), NAND5 29 19200 (19218 -> 18764), 18694 (via (15930,18694), not followed) and 18799 (LIKELY the output of NAND5 29 18816).
            - So each ROM select is an OR of several address cases. **One is named: NAND5 29 19200 = FFE0-FFFF (LIKELY).** Its input 19357 is on V 16476 -> 19707 -> V 17340 -> 20857, the wire of 19706 = A5, not A3 as the older entry says. FFxx, NOT FExx, A7, A6, A5 = FFE0-FFFF, which is documented to come from the internal ROM always. This settles the doubt "A3 = ... 19357" by use; the joints were not all looked at.
          - **PALETTE MARK: DANIEL SPEARS' MEASUREMENTS AGREE WITH THE 1987 GATES, READS INCLUDED (2026-12-23).** Source: coco-workshop/gime-data, gime87/README.md, "Palette register accesses show on the picture" (CC BY-SA 4.0), programs GPALGAP to GPALGAP7, measured 2026-12-18 on one GIME87. Pointed out to us after our reading.
            - Every read and every write of FFB0-FFBF leaves one mark, in the colour of the entry addressed. The gates: no R/W in the select, and the array is addressed by A0-A3 meanwhile.
            - Width 6.1-6.6 dots at 1.79 MHz (cycle = 8) and 11-12 dots at 0.89 MHz (cycle = 16): 3/4 of a cycle at both speeds. The gates: E OR Q is high for 3/4 of a cycle at any speed.
            - No mark over the border. Fits the border switch, which comes after the palette.
            - On a write the old colour shows first, then the new, about 2.4 dots into the mark at 1.79 MHz and about 6 at 0.89 MHz. (Explained in part since: see "THE PALETTE'S WRITE SIGNAL" below.)
            - From the gates (not measured): the mark should start where Q rises and end where E falls, plus a delay equal at both ends.
          - **1987: THE ROM SELECT CASES: HOW FF90 D0, D1 AND D3 CHOOSE THE ROM (2026-12-23). Mode bits read. Address terms: next entry, now complete.**
            - **Names:** latch 31 17746 = FF90 D1 (MC1): Q -> V 16728 -> 17613 -> V 15713; inverse 17822 -> (15875,17892) -> V 15873 -> 18380 / 18904. Latch 31 18200 = MC0 by use: Q 18206 -> V 16467 -> 17333 -> V 15682 -> 17403 / 17543; inverse -> via (16430,18241) -> 17578 -> V 15914. Latch 31 17270 = MC3 by use: Q 17578 -> V 16728 (another piece) -> 17438 -> V 15646 -> 17333 of 29 17104 -> V 14753 -> 17928; inverse 17508 -> via (16310,17508) -> 17648 -> V 15769. NOT FExx = V 14846. 18939 = FExx page, high (V 14959). NOT FFxx = 18381 (V 13989), also V 15128.
            - **Internal ROM (inputs of NAND5 29 18596):**

              | gate | mode term | FExx term | other terms |
              |---|---|---|---|
              | NAND4 30 17560 | MC1, NOT MC0 | NOT MC3 | e |
              | NAND5 30 17362 (out 17543 -> V 15943 -> 18694) | MC1, NOT MC0 | MC3, NOT FExx | e |
              | NAND5 29 18816 | NOT MC1 | NOT MC3, FExx | e, y |
              | NAND4 29 18398 | NOT MC1 | NOT FExx | e, y |
              | NAND5 29 19200 | any | | FFE0-FFFF |

            - **Cartridge ROM (inputs of NAND4 29 17700):**

              | gate | mode term | FExx term | other terms |
              |---|---|---|---|
              | NAND6 29 17444 | MC1, MC0 | NOT MC3 | NOT FFxx, b, h |
              | NAND8 29 17104 (out 17124 -> V 15513 -> 17752) | MC1, MC0 | MC3, NOT FExx | NOT FFxx, b, h (h on two pins) |
              | NAND5 29 18188 (out 18206 -> V 15513 -> 17787) | NOT MC1 | NOT MC3 | NOT FFxx, b, n |
              | NAND6 29 17866 | NOT MC1 | MC3, NOT FExx | NOT FFxx, b, n |

            - **This is the documented table:** MC1 = 0: 16K internal and 16K external; 10: 32K internal; 11: 32K external. With MC3 = 1 no ROM answers at FExx, because constant RAM is there; with MC3 = 0 it does. The cartridge never gets FFxx, the internal ROM always has FFE0-FFFF. That MC0 and MC3 are latches 31 18200 and 31 17270 rests on this fit; their data lines are not named.
            - **Address terms:** e = NOT(output of NAND8 28 17138). h = inverter 28 16800 of NAND5 28 16896. n = inverter 28 17724 of NAND6 28 17480. The three gates share four wires: V 14198, V 14169 (= V 14168), V 14018, and w = V 14652. n has two more (17544 -> V 14627, 17579 -> V 14165); (CORRECTED in the next entry: 17544 is one of the shared wires, A15.) Both traces lead towards the two-way switch 27 19060 and row 20197 of the RAM selector 27 20146. So the ROM LIKELY answers to the address AFTER the MMU. INFERRED.
            - **(SETTLED in the next entry: both inverters were misread.)** y (27 18720) and w (28 18686) both read as the inverse of the same row 18694 / 18730 (step at x 14195), which would leave the 16K split unexplained. One of the two inverters is probably read the wrong way round, or the step is not a joint. Also open: names of the four shared wires, 17195, 17265.
            - **(WRONG: the shared input is NOT b, it is E. See the next entry.) The shared input of the two ROM NAND2s = b:** V 14757 -> steps at y 18660 -> V 14787 -> (14782,18346) = V 14786 -> bend -> row 17229 -> 28 17138 -> via (13805,17230) -> V 13807. It is NOT the wire C west of column 27: the row starts at the via, so the join over 27 17038 is false. Source open.
            - **Bend that hid an input:** row 18380 steps down in upper metal at x 15680 to row 18415. So 18415 / 18276 (29 18398, 29 18188) = NOT MC1.
          - **1987: THE ADDRESS TERMS OF THE ROM SELECTS ARE READ; THE WHOLE ROM MAP IS PROVED (2026-12-23).** `verilog/gime87_romsel.v`, `check_romsel87.py`. Joints looked at in the photo.
            - **Result:** ROM needs the address AFTER the MMU at 78000-7FFFF (A15 to A18 all 1), a read, and the all-RAM bit off. With MC1 = 0 mapped A14 = 0 gives the internal ROM, A14 = 1 the cartridge. This equals the documented map for every address, MMU page and mode; the check also proves that no ROM is selected in FF00-FF7F and never both at once (`check_devsel87` had to assume that). Four broken copies fail.
            - **Slot rule of the RAM selectors (type 56), +53 = high processor half, checked on wires already known from the pads:** 30 18676 has A12 there (V 14785), 30 19130 A11 (V 14813), 26 20038 A9 (V 14135). Hence:
              - **A14 (mapped)** = selector 27 20146 row 20197 -> V 14166 / 14165 -> 18695 = input of inverter 27 18720, and 17579.
              - **A15 (mapped)** = 31 19340 row 19392 -> V 16361 -> 19113 over column 30 -> steps to 19079 at x 15940 -> steps to 19114 at x 14800 -> V 14627 -> 17544 over column 28 -> via (13835,17544) -> V 13833 / 13837, one wire with vias at 17474, 17265, 16985.
              - **A16 (mapped)** = 31 18886 row 18938 -> steps to 18904 at x 16485, over column 30 -> steps to 18939 at x 15940 -> V 15826 -> 19148 -> V 14653 (= w).
              - **A17 (mapped)** = 26 19408 +126 (row 19534) -> V 13273 -> 18103 -> V 13870 -> 18207 -> bend -> via (14012,18172) -> V 14018.
              - **A18 (mapped)** = 26 19408 +57 (row 19464) -> V 13354 -> 18068 -> V 14198. That 26 19408 is the Z8 selector fits: it is one of the two not yet named.
            - **R/W** = V 14168 / 14169 -> 16705 = input of inverter 28 16690 (gate contact on that row) -> V 14700 -> via (14700,16356) -> row 16356 going east. Its inverse 16740 = P, the unnamed shared input of the SAM page decoders 32 18326 / 18640. **R/W by use** (reads for ROM, writes for the SAM registers); not followed to the pad.
            - **The all-RAM bit TY is the SAM pair 26 17072 / 17244.** Clear half 26 17244: output 17335 -> V 13241 -> 17649 (passes 27 17594) -> via (13802,17648) -> V 13807 -> 17230 -> 28 17138 and V 14786: high = ROMs on. Strobe 17300 / 17126 = V 13120 -> step at y 16390 -> V 13139 = the FFDx strobe. Set number 17091 -> V 13357 -> V 14027 -> 15240 -> V 16394 = number F, the wire of NOR2 31 15082. Only F4 and TY use E and F, and F4 has its own pair. 27 17594 takes NOT TY as well.
              - OPEN: its reset pin 17370 reads as joined to V 13093, called C = NOT E above. A SAM bit cannot hold with that, so one of the two readings is wrong. **(SOLVED: false join at column 26, the pin is on the chip's reset; see "C" WAS TWO WIRES.)**
            - **The shared input of the two ROM NAND2s is E, not TY:** via (14782,18346) ends V 14786. V 14759 beside it steps right under row 18381 and becomes V 14789 -> 14757 -> 19043 -> V 16579. V 14759 <- 18242 <- 18138 <- 17649 <- V 10927 = pin E. So the vectors at FFE0-FFFF still come from ROM in all-RAM mode.
            - **Inverters:** 27 18720: input 18695, output 18765. 28 18686: input 18730 (A16), output 18660 -> V 14084 -> NAND2 28 18782. The middle rows only pass. 18730 left of column 28 steps up to 18695 at x 14195, so the wires change rows there; that was the false conflict.
            - **29 19200 = FFE0-FFFF confirmed:** 19393 steps to 19358 at x 15940 -> V 16476 = A5. It has no R/W input: a CPU write there also puts out the ROM code. As read; not tested on a machine.
            - 28 17138 has NOT FFxx on two pins (17195 and 17300, both on V 13997).
          - **1987: THE PALETTE'S WRITE SIGNAL IS READ; IT EXPLAINS OLD COLOUR FIRST, THEN NEW (2026-12-23).** `verilog/gime87_palctl.v`, proved by `check_palctl87.py`.
            - **V 10953 = pin Q.** It does not end at row 12817: V 10941 / 10942 beside it (y 13236 to 13500, a side step at y 13490) goes on up to its via (10941,12357) -> row 12358 -> via (15457,10857) -> row 10858, the wire that drives the Q pad. The corner at (15450,10824-10857) is one piece of metal (both photos). The wire with the via (10978,12817) is the next one to the right, V 10978 / 10992, which runs on down to 18243. So the loads listed for V 10953 (NAND5 4 10560 +194, NAND4 4 10176 +89) belong to V 10978.
            - **Polarity:** driver 8 10700-10860 has TWO stages (gate 10735 with its own contact, then three gates with contact (15875,10775)), so row 10858 = flip-flop 8 9236 Q. The inverters 0 9838 and 3 9244 are ONE stage (five gates, one contact), and the pads invert. So row 10858 = pin Q and K = pin E.
            - **M = NAND3 24 17210 = NOT(E AND Q AND T)**, T = FFB0-FFBF: low only in the quarter of the cycle where E and Q are both high.
            - **Write strobe = NOR2 19 13720** (inputs 13742 = M, 13776 = R/W, output 13812): M low and R/W low. Output 13812 -> metal 2 bracket at x 6225-6250 -> 13846.
            - **THE PAIR 19 13826 + 19 13894 IS ONE TWO-STAGE BUFFER** (map: two type 365). First stage: gate contact (6412,13842), one gate. Second stage: two gates, contact (6397,13887), drains to metal 1 down to via (6405,13950). Input row 13846, OUTPUT ROW 13951. **Row 13916 (CPU D0) and row 13882 only pass over it.** The left part of row 13846 (x < 6207, V 6209, NOR2 19 13614) is a separate wire.
            - **Route:** 13951 -> V 6774 / 6773 -> 12426 -> via (8382,12424) -> metal 1 L: up to 12390, right to x 8642, UNDER metal 2 row 12389 (another wire) -> V 8642 / 8640 -> 9006 -> via (8395,9005) -> metal 1 row under 9003 -> V 7920 -> (7920,9105) = input of the large inverter 7960-8190, 9080-9130 at the right end of the palette. A second small inverter (8005,9010) hangs on the same node. What they drive inside the array was not followed: "write" is by the gate (CPU write, palette page).
            - **Twin for the mapper, mirror image:** NOR2 19 13614 (13671, R/W 13706; output 13636) -> V 6238 -> 13460 -> the same buffer 19 13338-13468 -> 13357 -> V 6808 -> 12361 -> toward V 7927 -> lower array. Its NAND3 24 17386 has E (17440), Q (17475 = 17300 through V 10529) and the twin term (17510).
            - **Read control** NOR2 17 13858 uses the same M, so it too is active only while E and Q are both high. The CPU reads at the end of E, so the value must be held somewhere on the way: not looked at.
            - **What the screen shows, from the gates:** the mark starts when Q rises (select E OR Q); the write starts a quarter cycle later, when E rises. So the old colour shows for one quarter (2 dots at 1.79 MHz, 4 at 0.89 MHz), the new one for two quarters.
            - **Against Daniel Spears' numbers:** order right at both speeds. 1.79 MHz: 2.4 dots (+-1) measured, 2 expected: fits. **0.89 MHz: 5.8 to 6.7 measured, 4 expected: about 2 dots (140 ns) late, NOT explained.** **(EXPLAINED since: the ruler's white stripe beside the mark, see "THE PALETTE MARK ON THE RULER".)** Late CPU data alone would not do it (data should be out before E rises at 0.89 MHz).
            - **(SOLVED in the next entry: FFA0-FFAF.)** **OPEN, and a contradiction:** the twin term was read as NOT A9 alone. With this strobe the mapper would then be written by every CPU write with A9 low, which cannot be. That route has a wrong joint; expected FFA0-FFAF.
          - **1987: THE MMU REGISTERS' PAGE IS FFA0-FFAF; THE TWIN TERM WAS NEVER A9 (2026-12-23).** `gime87_arraysel` and `gime87_mapctl` in `verilog/gime87_palctl.v`, proved.
            - **Source of the twin term:** V 18142 -> via (18142,19566) -> row 19566 = OUTPUT (+18) of the five-input gate **33 19548** -> the strong inverter 31 18746 -> NAND3 24 17386. Row 19566 right of column 33 (via 18598, the A9 route) is another wire: the pin's right end is a rounded end at x 18545. FALSE JOIN across the cell.
            - **Inputs of 33 19548:** 19601 = FFxx, 19636 = A7, 19671 = NOT A6, 19706 = A5 (named earlier), 19741 = **NOT A4**: from the pin right to via (18875,19741) -> V 18881 -> (18878,19461) -> output 19461 of the inverter 33 19454, input A4. The row 19741 left of x 18150 ends at its own via and does not touch the pin; it is NOT A4 as well.
            - So MMU registers: written while E AND Q AND R/W low AND FFA0-FFAF; read control the same with R/W high.
          - **1987: "C" WAS TWO WIRES; TY'S RESET PIN IS THE CHIP'S RESET (2026-12-23).**
            - **False join across column 26 at row 16671:** the west wire ends at its via (12405,16671), bare chip after it; the row in and right of column 26 starts with its own rounded end at x 12485.
            - **West = C = NOT E**, from the inverter 24 17668 (looked at again, stands): NOR3s 24 17808, 25 17268, 25 16584, 26 16896 (through V 12412).
            - **East = a reset wire:** 16671 (right) -> V 13093 / 13092 -> clears of the latches 27 16618 (16811) and 27 17038 (17230), TY's reset pin 26 17244 (17370). At y 16345 V 13093 steps right (the tracer stops there; the via (13110,16357) sits on the step) -> V 13109 -> 16357 = clear of latch 27 16174, 16043 = reset pin of the SAM pair 27 15988, 15659. By use the chip's reset; its driver is not followed.
            - So the all-RAM bit is cleared at reset (ROMs on), and the conflict in the ROM map entry is gone. The latches 27 16618 and 27 17038 are NOT held at 0 while E is low; older statements that rest on this are withdrawn.
          - **1987: THE "COMMON INPUT" GATE IS A WRITE STROBE OF THE FF20-FF2F PAGE; THE FF22 COPY AND ITS GATING BIT, LIKELY (2026-12-23).** Photos looked at for every joint named, unless marked.
            - **Two false joins removed:**
              - Row 16636/16637 across column 26: the output of latch 27 16618 ends at its via (12885,16636) -> V 12889. The west row 16637 ends at (12380,16637) -> V 12381. Bare chip between. So that latch is NOT an input of the NOR3s.
              - Row 14752 across column 25: the west row (strobe generator column 27's common input) ends at its via (11500,14752); the pin of the inverter 25 14696 is the east piece -> (12121,14752) -> V 12131 -> jog 15230 -> V 12145 -> 16602. **So NOR3 25 16584 does not drive the strobe generator.** "Common = E high AND 16706 low" is WITHDRAWN; the generator's common input comes from 14752 west -> V 10001 -> 14648 -> column 22, source open again.
            - **The page:** NOR3 pins 16637 (25 16584) and 16951 (26 16896) = V 12381 / 16951 -> V 13031 -> 17160 -> V 14108 -> 18207 -> V 15041 -> 20267 -> V 15562 -> 20336 -> V 16638 -> 20161 -> V 17367 -> 18973 = output of NAND5 32 18946 (the long run from the tracer, both ends and 20161 looked at). Its inputs: 19007 = FFxx, 19042 = NOT A7 (output of the inverter 32 19454, input 19496 = A7; row 19461 west of x 17450 is A7 itself, another wire), 19077 = NOT A6, 19112 = A5, 19147 = NOT A4. **= FF20-FF2F.**
            - **Strobe 1 = NOR3 25 16584** = NOT(NOT E OR page OR (R/W OR 16846)). It goes only to the inverter 25 14696, beside a **latch missing from cells87.csv, 25 14786-15060**: data row 14822, output row 15066.
            - **Strobe 2 = NOR3 26 16896** = NOT(NOT E OR page OR (16985 OR 17020)). 16985 is R/W by use, not followed. (CORRECTED: 16985 = NOT E, 17020 = R/W OR number 2; see "THE 1987 REGISTER WRITES ARE READ".)
            - **The latch gates strobe 2:** 15066 and 15101 are one U-shaped strip (x 12310, 15055-15110). AND2 25 15084 = latch AND strobe 2 -> 15206 -> V 11424 -> 15101 west -> inverter 24 15010 -> 15031 -> V 11424 (upper, another wire) = the inverse strobe.
            - **(Data bit and FF22 latches since found, see next entry.)** **LIKELY: strobe 1 = FF23, the latch = FF23 bit 2, the AND2 = FF22's strobe.** It is the shape read on the 1986 (FF22 copy only written while FF23 bit 2 is 1). NOT PROVED:
              - 16846 and 17020 must then be low for numbers 3 and 2; both have other loads (SAM pair 27 15852 / 27 15594, FF91 latch 23 17350) that were not checked for false joins;
              - the latch's data 14822 -> V 11193 / 11199 -> 19430 -> step at x 10487 -> 19570 -> V 9467 -> 19676 -> (8598,19676) -> V 8604 -> 19186 -> V 7702 -> 18524 (west piece; D0 starts at the next via, x 7757) -> V 6773 -> 16046 -> V 5830 -> 15908 over 18 and 17 -> bend at x 4835 -> 15870 going west. It runs beside D1 all the way; D2 expected, not reached;
              - the FF22 latches on the gated strobe are not found.
            - **Latches 27 16618 and 27 17038:** data = D6, clear = reset. 27 16618's strobe pin (+229, row 16845) runs to 15240, recorded as the FF90 strobe: FF90 D6 (MMU enable) LIKELY, but the inverter 27 16946 beside it is on another wire. (WRONG: 27 16618 is FF9D D6, and FF90 D6 is 25 14288; see "FF9D IS COMPLETE".)
          - **1987: FF23 BIT 2 GATES THE FF22 COPY, CONFIRMED BY THE DATA BITS (2026-12-23).**
            - **The gating latch (25 14786) takes D2:** 14822 -> V 11193 -> step right at y 14470 -> V 11222 -> 14053 -> step up at x 13255 -> 14018 over 27 -> via (13908,14017) -> V 13914 -> 14226 -> V 15561 -> 13877 -> data pin of 30 13590 -> V 16391 = D2. (The long run south and west in the entry above is the same D2 wire feeding other latches.)
            - **The gated strobe:** 15206 -> V 11424 -> 15101 -> inverter 24 15010 -> 15031 -> V 11424 (upper) -> step left at y 14290 -> V 11405 -> 13704 (middle rows of the inverters 25 13664 and 26 13664) -> bends down at x 12942 -> 13808 -> V 12940 -> 14472 -> V 13830 -> step right at y 13740 -> V 13917 -> 13668 over 28 -> step at x 14815 -> 13738 -> V 15589 -> 13458 over 30 -> V 16726 -> 13701 (31 13664).
            - **It serves six latches:** 31 13346 = D2, 25 13336 = D4, 26 13860 = D5, 26 13336 = D6, 27 14104 = D7, and 29 13372, D3 by elimination. The 1986 FF22 copy also has exactly D2-D7. With the page FF20-FF2F and the D2 gate this fits FF22 / FF23 and nothing else on the chip. The 1986 decodes A4 as well (corrected 2026-12-24).
            - **Solved since:** the select wires 16846 and 17020 are numbers 3 and 2 of the decoder column 27.
            - **29 13372 = D3 (first written here as open, solved the same day):** data wire V 14925 -> via (14853,12159) -> row 12162 = D3. The "gap" at x 9300-9312 is not one: a real row end has a thick rounded cap (compare x 14870), the D3 via has none, and D4's branch at (10086,12225) looks the same. Row 12155 (x > 14870) is another wire, bare chip between; the strong buffer 9 11442 hangs on that one and has nothing to do with D3.
            - **Latch 31 13346 (D2) has no wire on either output** (rows 13353 and 13423 end in caps on both sides). The D2 latch of the 1986 FF22 copy (97) is unconnected too.
          - **1987: THE STROBE GENERATOR'S COMMON INPUT, ANOTHER FALSE JOIN; NO DRIVER FOUND (2026-12-23).**
            - **Column 23, row 14648:** the west row ends at its via (9461,14647); the row in the cell starts with its own rounded end at x 9495. So the common wire does NOT come from column 22. (The west wire is another net: 14648 -> step at x 8355 -> 14682 -> V 8232 -> 15347 = output of the inverter 21 15290, input 15312 -> V 8396 -> 15067 -> V 9152 -> 14543 -> step at x 9293 -> 14508.)
            - **The common wire, both ends seen:** 14648 (x 9495-10003) - V 10001 - 14752 - V 11509 - 15415 - V 12918 - 15135 - step down at x 15640 - 15169 - via (15788,15168) - V 15788 - via (15796,14470) - 14470. All vias on it looked at.
            - **Pins found, ALL inputs (gate contacts in the acid photo):** NAND5 23 14496 +152, NAND2 24 14626 +126, strobe generator column 27 +85 (**WRONG, not a pin**), NAND2 30 14452 +18.
            - **Crossed, no pin known at that row:** 25 15220 (type 40, +195), 28 15106 (counter flip-flop) and 26 15240, which is an upside-down copy of the counter flip-flop (row +623; the mean of 33 copies shows no pin there). The driver must be under one of these crossings, or a pin map is wrong. OPEN.
          - **1987: ALL SEVEN F BITS (SCREEN START, FFC6-FFD3) NAMED (2026-12-23).** Each switch picks the SAM pair or the FF9D / FF9E latch; the latch's data bit names the address line.
            - | bit | line | SAM pair | switch | latch | data |
              |---|---|---|---|---|---|
              | F0 | A9 | 18 20564 / 20736 | 29 16872 | 27 17038 | D6 |
              | F1 | A10 | 35 14348 / 14486 | 34 15838 | 33 15770 | D7 |
              | F2 | A11 | 33 15502 / 15290 | 34 15490 | 34 14558 | D0 |
              | F3 | A12 | 33 14908 / 15080 | 34 15280 | 34 14978 | D1 |
              | F4 | A13 | 31 14346 / 14172 | 30 13370 | 31 13766 | D2 |
              | F5 | A14 | 30 14870 / 14696 | 30 15256 | 29 15990 | D3 |
              | F6 | A15 | 27 15852 / 15988 | 28 13554 | 29 14244 | D4 |
            - **F2:** latch 34 14558, data 14574 -> V 18915 -> 17437 -> V 17176 -> 18485 = also the data pin of 31 18200 (FF90 D0, named by use before) = D0. Output 14853 -> V 18601 -> 15656 = switch 34 15490; its other input 15551 -> V 18680 -> 15447 = the pair 33 15502 / 15290.
            - **F1:** latch 33 15770, data 15797 -> V 18052 -> 15970 -> V 17300 -> 16075 -> V 16394 -> 16634 -> step at x 14865 -> 16670 -> V 13831 -> 16461 (27 16174) -> V 13150 -> 14402 (27 14104) = D7. Output 16075 -> V 18681 -> 16005 = switch 34 15838.
            - **F6:** latch 29 14244, data 14540 -> V 15064 -> 14471 -> V 14056 -> 13843 -> V 13356 -> 13669 -> step up at x 12155 -> 13634 = D4. Output 14251 -> V 15126 -> 13598 = switch 28 13554.
            - **F5:** latch 29 15990, data V 14925 = D3. Output 16006 -> V 15850 -> 15413 = switch 30 15256.
            - **F0, the long one:** latch 27 17038 (D6): output 17055 -> V 13920 -> step right at y 17445 -> step back at y 17505 -> V 13905 -> 17858 -> V 15065 -> 16914 = switch 29 16872. (Row 17858 right of column 29 is another wire, a NAND4's output.) SAM side: 17019 -> V 14902 -> 19883 -> V 14001 -> 19988 over 27 -> step at x 13385 -> 20023 over 26 -> bends down at x 12215 -> 20163 over 25, 24 -> step at x 10525 -> 20129 over 23, 22 -> V 8665 -> 20340 over 21 -> V 7555 -> 20620 over 20 -> step at x 6960 -> 20585 over 19 -> V 6211 = output of the set half 18 20564 (+92) and the cross input of 18 20736.
            - **So latch 27 17038 = FF9E D6,** and its clear on the chip's reset needs no special reason.
            - 19 20176 / 19966 shares the strobe with F0, so it is FFCx: V1 or V2 by elimination. The other of the two has no pair yet; that is the missing twelfth. (SOLVED: this is V2, and V1 is 27 15466; see "1987: V1 FOUND".)
            - The "partner latches" are thus all of FF9D D0-D4 and FF9E D6, D7, as documented.
          - **1987: V1 FOUND, ALL TWELVE SAM PAIRS NAMED; THE "STROBE GENERATOR" IS A 2-TO-4 NUMBER DECODER (2026-12-23).**
            - **The cell is 135 px taller than noted.** The part above it (inverter + NAND3, in column 27 the piece y 14910-15040) belongs to it; it is there in all four copies (mean of the four copies, both photos). Four NAND3 and inverters, low-active outputs. Offsets from the old starts:
              - -120 = group enable, through an inverter (contact -107). +50 = A1. +365 = A0.
              - -14 = number 0 of the group (A1 = 0, A0 = 0), +120 = number 1, +195 = number 2, +335 = number 3.
              - **+85 is NOT a pin.** The row only passes over; the metal ring 8 px beside it is the contact of the internal enable line. The search for the "common input" driver followed a wire that has nothing to do with this cell.
              - +195 also gates a transistor inside the cell (its poly contact sits in a gap of the ground strip). Best explanation: number 3 = NOT(enable AND A1 AND NOT number 2). The metal strips inside are not all read, so the table above rests on the outside wiring, which agrees at every pin followed.
            - **A0 followed to column 27:** V 10212 -> step hidden under row 17160 -> V 10190 -> bends at y 14577 -> V 10322 -> 14403 -> V 12320 -> 14612 -> V 13234 -> 15414 = pin +365. In column 19 the same pin is row 20865, already read as A0.
            - **V1 (FFC2/FFC3) = 27 15466 (set) + 27 15594 (clear, typed 209 in cells87.csv, works as the 206).** Cross-coupled: 15554 -> V 12834 -> 15624, and 15694 -> V 13811 -> 15589. Set number 15484 <- V 12946 <- 15379 = number 3. Clear number 15764 <- V 13056 <- step at y 15725 <- V 13036 <- 15240 = number 2. Strobe 15519 / 15729 -> V 14172 -> 14017 = V0's strobe (FFCx). Its register latch and load are not followed yet.
            - **19 20176 / 19966 = V2 (FFC4/FFC5).** Set 20306 <- V 6784 <- 20620 = number 5; clear 19991 <- V 6811 <- 20480 = number 4 (column 19, -14). F0 beside it takes 7 (20830) and 6 (20690).
            - **Cross-checks, column 27 = numbers 0 to 3:** 0 -> V0 and F5 clear; 1 -> V0 and F5 set; 2 -> V1 and F6 clear; 3 -> V1 and F6 set.
            - **FF22 / FF23 select wires settled:** 17020 = number 2 and 16846 = number 3 of the same cell (V 12946 -> 16148 -> V 12058; V 13056 -> 16113 -> V 11980). As needed for FF22 and FF23.
            - **Where three of the four group enables come from: a second decoder, column 26 y 14175-14515, not in cells87.csv.** Four NAND2 and two inverters. 14437 -> V 13262 -> 14926 = column 27 enable. 14262 -> V 14112 -> 14786 -> V 14844 -> 14890 -> V 15851 -> 13737 -> V 16726 -> 14505 = column 31 enable. 14332 -> V 13805 -> 14122 -> V 14730 -> 13947 -> V 15681 -> 13806 -> V 16718 -> 13876 -> V 17242 -> 14260 = column 32 enable.
            - **(ALL SOLVED, see the next entry "THE A2 / A3 DECODER IS COMPLETE".) STILL OPEN:** the fourth output (LIKELY row 14367 -> V 12287 -> 14647) is not joined to column 19's enable, which is row 20376 <- inverter 20 20362 <- 20410 <- V 7582 <- 20689. The decoder's two inputs, A2 and A3 by use, are not found. Rows 14402 (V0's output) and the west part of 14297 (the reset) only pass over it.
            - False joins removed: row 14926 at x 13724-13765 (the enable's end cap, then A1's via).
          - **1987: THE A2 / A3 DECODER IS COMPLETE; LOW ADDRESS DECODING FOLLOWED FROM THE PADS TO THE SAM BITS (2026-12-23).**
            - **Cell column 26 14175-14515:** pins 14192 = A2 (row ends there with a cap; via (12634, 14213)), 14507 = A3 (goes on both sides; via (12631, 14486)), outputs low when picked: 14437 = 0-3, 14367 = 4-7, 14332 = 8-B, 14262 = C-F. Which output is which group comes from the SAM bits behind it, not from reading the four gates.
            - **A2:** V 10496 / 10490 -> 14193 -> V 11489 -> 14018 over column 25 -> V 12068 -> 14192.
            - **A3:** 18454 -> V 8602 -> 18210 over column 22 -> V 9054 -> 16742 over 22, 23 -> V 10362 -> 16113 over 24 -> V 10895 -> 15695 over 24, 25 -> V 12460 -> 14507. Every via looked at. At (12460, 15450-15518) another wire's bend lies on top; V 12460 runs through below (acid photo).
            - **4-7 to column 19:** 14367 -> V 12287 -> step at y 14647 hidden under A13's bend -> V 12315 -> step at y 16357 -> V 12300 -> 19919 over 25, 24 -> V 10128 -> 19465 over 23 -> V 9470 -> 19536 over 22 -> V 8573 -> 20270 over 21 -> bends down at x 7520 -> 20376 over 20 -> column 19, pin -120.
            - **(WRONG in the last entry:)** 20376 is not driven by the inverter 20 20362; it passes over it. 20410 is the RAM row select S0, as noted under S0.
            - False joins removed: V 12287 with row 14647 (that is A13: 14508 -> bend -> 14647 -> V 13806 -> 16217); row 20861 west of x 12471 (S0, output of a strong buffer column 25 20800-20885) with row 20861 east of column 26 (A5).
            - **Verilog:** `gime87_sam.v`, proved against the documented FFC0-FFDF map (`check_sam87.py`). Still inputs or by use there: when in the CPU cycle the strobe comes, and FFCx's way from NAND7 32 18640.
            - **(V 13750 -> 14617 -> 14611 is NOT V1's: row 15624 has a rounded end at x 13725, the via at 13752 is another wire.)** **V1's consumers: (first one found, see the next entry.)** 15554 / 15624 branch to V 12834 -> 14961 (column 26), V 13750 -> 14617 -> 14611 (column 29) and V 14844 -> 15623 -> (15626, 15623); the branches were not checked for false joins.
          - **1987: V0, V1 AND V2 ALL REACH ONE GATE BLOCK, COLUMNS 21-24 y 14100-15080: THE OLD-MODE DECODER (2026-12-23).** Bends and doubtful joins looked at in both photos.
            - **V0 (true):** 28 13928 output 13983 -> V 13971 -> 14367 -> step at x 13115 -> 14402 over 26 -> step at x 12345 -> 14438 -> metal 2 bend at x 12152 -> 14472 -> via (12093, 14472) -> V 12095 -> 14892 over 25 -> step at x 11365 -> 14857 = NAND6 24 14768, and V 10526 -> 14507 = NAND5 23 14496.
            - **V1 (true):** 15554 / 15624 -> V 12834 -> 14961 over 26 -> step at x 12360 -> 14927 over 25 -> via (10902, 14927) -> V 10902 -> 14647 over the tap of 24 14626 -> V 10351 -> 14543 = NAND5 23 14496. It also goes down V 9351 to y 15394, not followed. The branches V 13750 and V 14844 are still not checked.
            - **V2 (true):** 20131 / 20236 -> metal 2 bend at the via (6840, 20131) -> 20097 over 20 -> V 7728 -> 15243 = inverter 21 15220 (NOT V2 = 15276 -> 21 14942 and 21 14732) and V 8596 -> 14718 = NAND5 22 14628.
            - **The FF22 bits here:** NOT GM0 = 25 13336 row 13425 -> V 11057 -> 14821. NOT GM1 = 26 13860 row 14088 -> V 12374 -> 15380 -> bend at x 11345 -> V 11342 -> 14892 (west of x 11337). NOT GM2 = 26 13336 row 13424 -> V 12321 -> 13565 -> V 11463 -> V 11476 -> 14962 (the step at y 14236 between the two is from the ends, not looked at). NOT A/G = 27 14104 row 14192 -> V 12980 -> 15066 -> 15136 -> V 11276 -> 14682 / 14577; A/G = inverter 24 14556, row 14612 -> V 10086 -> 14263, 14926, V 9127 -> 14752.
            - **NAND6 24 14768 = NOT GM0, V0, NOT GM1, A/G, NOT GM2 and 14997** (V 10027 -> 13459; the CoCo 1/2 mode wire BY USE, not followed to its latch). That is the 1986 gate "four colours for GM = 0 with V0 = 1" (column 15 output 9568, `old2_n` in `gime_mode.v`), input for input.
            - **Two NAND5 for the lines-per-row code,** the shape of the 1986 t1 and t2: 23 14496 = V0, V1, 14577, A/G, COM (output 14682); 22 14628 = V2, A/G, COM, 14683, 14788 (output 14822). NAND4 23 14102 = A/G, COM, 14193, 14298. NAND2 24 14626 = NOT A/G, COM (output 14717). Their unnamed inputs and what they drive: OPEN, so the code itself is not proved.
            - **(CORRECTED in the next entry: two wires.) COM = the old "common input" wire** (14648 - V 10001 - 14752 - V 11509 - 15415 - ...). It gates text and graphics terms alike, so it is the CoCo 1/2 mode wire BY USE. Its driver is still not found.
            - **The two-way switches 24 14032 (A15 / A2) and 24 14348 (A13 / A0) are NOT video:** by their inputs they are the mapper's address side.
            - **False joins removed:** 14438 at x 12125-12150 (via = A15, bend = V0); 14927 at x 10870-10890 (V1 ends at its via, the NAND6 pin there is A/G); 14892 at x 11340-11365 (NOT GM1 / V0); V 9970 at y 14714-14742 (a staircase: the lower piece belongs to V 10027).
            - **The reset wire beside V2:** 20202 west of x 6240 steps up to 20166 and passes over the tap between V2's two cells. **(WRONG, it is the 3.58 MHz clock: driver 10 9650 carries crystal/8, see "THE PHASE LINE TAKES CRYSTAL/8", and here it clocks 16 20142 and 14 20282.)** It is the chip reset: 20203 over 18, 17, 16 -> bend x 4105 -> 20308 -> step x 3565 -> 20343 -> V 2804 -> 12125 -> step x 3625 -> 12072 -> bends at x 5845 -> 12192 -> V 17230 = driver 10 9650-9808.
          - **1987: THE OLD-MODE LINES PER ROW ARE READ, ALL INPUTS NAMED (2026-12-23).** `verilog/gime87_lines.v`, proved in `check_lines87.py`; the photo was looked at for every staircase and false join below.
            - | mode | code | gate |
              |---|---|---|
              | text (A/G = 0) | 6 | NAND2 24 14626 -> V 10223 -> 15764 -> V 9410 -> 14368 |
              | graphics, V = 0, 1 | 2 | NAND4 21 14732 (COCO, A/G, NOT V2, NOT V1) |
              | graphics, V = 0, 2 | 2 | NAND4 21 14942 (COCO, A/G, NOT V2, NOT V0) |
              | graphics, V = 3 | 1 | NAND5 23 14496 (V0, V1, NOT V2, A/G, COCO) |
              | graphics, V = 4 | 1 | NAND5 22 14628 (V2, NOT V1, NOT V0, A/G, COCO) |
              | graphics, V = 5, 6, 7 | 0 | none |
            - **Same as the old SAM (3, 3, 2, 2, 1, 1, 1 lines for V = 1 to 7), if the codes 1, 2, 6 mean 2, 3, 12 lines here.** In CoCo 3 mode they are documented as 1, 2, 11, so CoCo 1/2 rows must run one line longer. **EXPLAINED by Luc's measurements, next entry.**
            - **One difference: graphics with V = 0 gives code 2 (3 lines). The old SAM counts 12.** **CONFIRMED by Luc Dion on both chips (section 9), before we read it.**
            - **Semigraphics 8, 12, 24:** A/G = 0 always gives code 6, whatever V is. So the V bits cannot shorten text rows; fits the known loss of these modes on the CoCo 3.
            - **Code bits:** L0 = NAND3 20 15256 (inputs 15278, 15312, 15348; output 15382 -> V 7621). L1 = NAND4 22 14278 (14299, 14334, 14368, 14403; output 14439). L2 = NAND2 23 15640 (15694, 15764; output 15730 -> V 10166 and V 9220). CoCo 3 side: NAND2 20 14244 (14265 = LPR0), 22 14138 (14264 = LPR1, from the latch 19 14756 through 19 14592), 24 13894 (13913 = LPR2; 13983 = NOT COCO from latch 27 13686). LPR names by use.
            - **Inverters:** NOT V0 = 21 15290 (15312 <- V 8396 <- 15067 <- V 9152 <- 14542; out 15347 -> V 8232 -> 14683 -> 14648). NOT V1 = 21 15150 (15207 <- V 8660 <- 15381 <- V 9351; out 15174 -> V 7787 -> 14894 -> V 8341 -> 14683). NOT V2 = 21 15220 (-> V 8425 -> 15416 -> V 9238 -> 14578). COCO = 22 14068 (-> 14124 -> V 8331 -> V 8289 -> 14648 -> 14788, 15033). GM0 = 24 15116.
            - **NAND4 23 14102 = NOT(GM = 7), A/G, NOT V0, COCO:** the other 1986 four-colour term (`old1_n`), with NAND3 23 14312. Both terms are proved equal to the 1986 ones.
            - **CORRECTION: "COM" was two wires.** 14648 ends at its via (9464, 14648) and is NOT V0; the pin of 23 14496 starts at x 9490 and belongs to 14752 / V 11509 / 15415 / V 15788 = the mode wire by use. So the old "common input" has its driver open still, but no NOT V0 in it.
            - **False joins removed:** 14649 across x 7740-7800 (LPR1 / COCO); 14508 / 14542 step at x 9285; 14578 / 14612 step at x 9088; 14473 at x 9000-9030 (NOT GM1 / FF91 E2); 14368 at x 9420-9490; stacked bend at (8350, 14640-14690): metal 2 is NOT V0, metal 1 is V 8350 -> 14998.
            - **By use only:** NOT COCO at 14194 / 14334 (row 14018 / 14055) and COCO on the wire of 24 14768's sixth pin.
          - **THE EXTRA LINE IN THE OLD MODES IS FF9C (2026-12-23).** From Luc Dion's gime-measurements 1.2, section 9 (both chips), against the 1986 row-end decoder.
            - Old modes: every row starts at (FF9C + 1) mod 16, and ends after the line on which the end condition holds (**CORRECTED in the next entry: rows start AT FF9C and the end count never shows; same heights**): bit 1 set (code 2), bit 0 set (code 1), always (code 0), count 11 or 15 (code 6). BASIC sets FF9C = $0F, so rows run from 0: 3, 2, 1, 12 lines.
            - Checked by a small script: all 16 FF9C values for the 2 and 3-line rows and his five text values (12, 4, 4, 8, 11 lines) come out as he measured.
            - So no separate "old mode" start circuit is needed for the old modes. Still open: in CoCo 3 mode FF9C only shifts the first row (documented), and later rows start at 0. Which gates make that difference: read on the 1986, next entry.
            - He also measured the V rule itself: lines 3, 3, 3, 2, 2, 1, 1, 1 for V = 0 to 7 and bytes per row 32, 16, 32, 16, 32, 16, 32, 16. Same as `gime87_lines.v` and the use of V0 in `gime_mode.v`. Text with V not 0 is from the gates only.
            - **LESSON: search his README before asking for a hardware test.** OLDROWS.BAS asked for something already published; withdrawn from the page the same day.
          - **HOW A ROW STARTS IS READ, 1986 (2026-12-23).** `verilog/gime_rowcount.v`, `check_rowcount.py` (proved; a broken copy fails). Wires and vias looked at on the photos.
            - **Correction first:** the row-end NAND8 (column 15) has inputs 8379-8625 and output **8344**, not the other way round (eight gate fingers on the transistor photo). 8625 = 8659 = output of the count-11 NAND4. So the 11-line setting ends its row like all the others, and the decoder is complete.
            - **Row end -> step:** 8344 -> V 7433 -> 9494 -> flip-flop column 16 9515-9920 -> 9915 = V 6463 = "step", the wire that already moves the screen address on.
            - **CoCo 1/2:** NAND2 column 16 (9216 = V 7311 COCO, 9285 = step) -> 9250 -> V 6811 -> 9740 over column 17 -> 9737 = input of NAND2 column 18 9672. Its other input 9666 = NOT 9595 = NOT V 4618, the vertical border wire that also loads the start address. Output 9702 = V 4664 = **load = border OR (COCO AND step)**.
            - **CoCo 3:** NAND2 column 16 (9320 = step, 9391 = V 6723 = CoCo 3 mode) -> 9355 -> V 7248 (lower wire) -> 10021 over 16 -> NAND2 column 15 (other input 10093 = reset) -> 10057 -> V 7886 -> 10160 over column 16 (a passing row of the type 150 switch, not a pin, by the row order of that type) -> V 6776 -> 9985 over 17 -> V 5232 (lower wire, 9877-9982) -> 9877 -> V 4796 = **clear = reset OR (CoCo 3 AND step)**, the third input of the four clear gates (8305, 8550, 9349, 9877).
            - **So FF9C counts for every row in the old modes and only for the first row in CoCo 3 mode.** As documented and as measured.
            - **A row starts AT FF9C, not at FF9C + 1, and the end count itself never shows.** Heights are the same both ways, but the picture inside the row is one line lower. Luc Dion's photo ff9c_text32 (both chips) agrees: with $0F the band above the letters has a clean edge (one blank line, count 15), with $00 the letters touch the edge and are complete (font line 0 is there). It also fits the semigraphics latch, set at count 5: 15, 0-4 and 5-10 = 6 + 6 lines.
            - 32-column text with FF9C = $0F: 1 blank line, 8 font lines, 3 blank lines.
            - Inferred, not traced: the order within the line change (counter first, then step, then load or clear).
          - **THE SAM WRITE TIMING IS READ, 1987 (2026-12-23).** The two NAND7s 32 18326 (FFDx) and 32 18640 (FFCx) have all seven inputs named; `gime87_sam.v` now has E and R/W in place of the open timing input.
            - **Y (18380, 18659, V 17203) = pin E.** It has no via or row of its own to a driver: metal 2 of row 18694 (west of x 17215, the shared input of the ROM NAND2s, = E) bends up at x 17200 into Y's via at (17200, 18660). On the photo the slanted right edge runs unbroken from row 18694 to the via; the two dark lines across the bend are the ends of the metal 1 pieces below. Seen at 9x, no other copy to compare; the function agrees, as E is the one signal that was missing.
            - **Q (18448, 18832, V 17849) = NOT A5:** goes DOWN, not west: -> 19356 (NAND5 32 19190) -> 20893 = output of inverter 32 20796, input 20859 <- V 17340 = 19112 of NAND5 32 18946 = A5. The wire at the via (17390, 18450) is a latch's, separate (capped gap x 17407-17500).
            - **FFCx strobe, whole way:** 18903 -> V 17397 -> 19776 -> buffer 31 19758 -> 19916 -> V 16637 -> hidden step at y 16950 -> V 16690 -> hidden step at y 16180 -> V 16632 -> pairs 31, 28 and the rest. No longer by elimination.
            - **So a SAM bit changes when E goes high in a write cycle to its address**, half a CPU cycle before the end. Q is not used. The palette and mapper write strobes need E AND Q, so they start at the same edge and end when Q falls. The SAM writes take no data, so they need not wait for it.
            - The set/clear pairs hold for as long as E stays high; the address is steady then. R/W is still named by use here (see its entry); E is followed to the pad.
            - **(SOLVED in the next entry, the join is seen.)** **R/W at these gates: tried, NOT joined to the pin.** The gates' wire V 14168 -> 16950 over 27 -> metal 2 bend at x 13380 -> 17056 west over 26 -> V 11991 -> 17998 = into the two-way switch 25 17954 (row +44, an input pin by the map of that type; not checked). The pin's wire 16811 (25 16756) -> V 12167 -> hidden step right at y 16950 -> V 12187 (branch 16987 = OR2 25 16930) -> step left at y 17160 -> V 12157 -> 17405, 17580, 18243 -> V 12949. Row 16950 is NOT one wire between x 12340 and 13370 (both ends bend down). So the name R/W for V 14168 rests on use alone, and a switch input is a surprise for it: OPEN.
          - **1986: x5's DRIVER IS FOUND, AND THE ORDER IN WHICH HRES BITS TAKE EFFECT (2026-12-23).** Prompted by Luc Dion's photos of row width changes in the middle of the screen (message, not published by us).
            - **The missing link:** row 17833 of column 16 (x5) does not end there. East of the column it steps up at x 7895 to row 17800, crosses column 15 -> via (8442, 17805) -> V 8442 -> via (8442, 17283) -> row 17283 -> hidden step at x 8668 to 17317 -> step at x 8768 to 17352 -> column 14 row 17347 = output of the cell 17365-17483.
            - **Two wires on one track:** via (8442, 17247) just above belongs to another wire (16857, 17240, 16823). Clear slit between the two contacts.
            - **The cell = triple inverter:** three N and three P gates on one poly, contact on row 17454; drains 17347 and 17416 joined by metal 1. Input 17454 = V 9988, the end of HRES0's path. So **x5 = HRES0 AND CoCo 3 mode**, like the 1987 (NAND2 + double inverter).
            - **Gates from latch to use, graphics mode:** x5: 3 (NAND2, NAND2, inverter). P (HRES2): 3 (inverter 1 18417, NAND2 21299, NAND2 21683), then 1 or 2 in the decoder. Q (HRES1): 5 (NAND2 12087, NAND3 11561, inverter 1 20080, NAND2 20565, NAND3 21474), then 1 or 2. P and Q also run from column 1 back to column 8; x5 does not make that detour.
            - **`tools/hresrace86.py`** plays the events with random gate delays (equal weight, no wire lengths, no transistor sizes: gate counts only). 80 -> 40: passes through 16 in over 90 % of the runs; HRES0 first or level. **40 -> 80 gives 32, 128, none, 64: the same head start of P, so 128 for a moment, NOT direct.** Luc's fit says direct there. OPEN: a wire or transistor size effect, or 128 was not tried in the fit. "Nothing selected" AFTER 16 is not what equal delays give (16 and 32 overlap for a moment); a slow rising NOR2 would give it.
          - **THE R/W WIRE IS JOINED TO ITS PIN, 1987; THE FF91 TEST BITS WORK ON EVERY CPU READ, NOT ONLY IN THE BORDER (2026-12-23).**
            - **Pin side, three bends the net data does not have:** 16811 -> V 12167 -> V 12187 -> V 12157 -> via (12157, 17405), whose metal 2 bends down at once to row 17440 going EAST -> over column 26 (supply tap) -> bend down at x 13175 -> row 17510 -> passes column 27 -> via (14170, 17509) -> V 14170 -> 17439 -> up -> via (14170, 16950) = V 14168, the wire of the ROM and SAM gates. One strip in metal and acid photo at y 16939-16995. **So R/W there is no longer by use.**
            - **Row 17405 left of x 12157 is one pin of column 25;** V 12159 below y 17590 is another wire (T).
            - **East side:** V 14168 -> 16705 -> V 14700 -> 16355 -> bend up at x 15120 -> row 16321 over 29, 30, 31, 32, 33 -> bend x 18910 -> 16250 -> V 20179 -> 14679 and 14887 = the second inputs of AND2 36 14662 and 36 14838.
            - **FALSE JOIN behind the old reading:** row 16321 west of its via (15065, 16320) and row 16321 east of x 15110 are two wires on one track. The old route of PH went straight across. So **E1 = CPU read AND FF91 D1, E2 = CPU read AND FF91 D2, exactly as on the 1986.** The picture/border condition is withdrawn. Where PH goes east of column 28 is OPEN again.
            - **Wrong turn on the way, for the record:** the double inverters (type 340) at 27 16946, 29 16318, 30 13910, 34 13944, 34 14362 stand beside latches and make a local inverted strobe. Their input is the middle row. The output leaves by the via at the left end on metal 1. **The long row along the top edge only passes over** (no via), so it is NOT driven there, although the pin map says "outer rows = output".
            - By-product: NOR2 33 14800 = FF9x strobe (input 14889 = X), buffered by 33 13616 and 34 13511-13610 -> row 13526 = V 18801 -> the inverters above. Which number: input 14854, not named.
            - By-product: row 14434 over columns 32 to 34 is not the FFCx strobe S1. S1 leaves 14435 by its step at x 17440.
          - **THE PICTURE/BORDER WIRE AND THE DATA PIN CONDITION, 1987 (2026-12-23).** Every joint looked at in the photo unless marked.
            - **PH (vertical, high above and below the picture), whole way:** V 14112 -> 16321 over 28 -> V 15066 -> 16111 over 29 -> V 15556 -> 15901 over 30, 31 -> V 17300 -> 15727 -> V 18054 -> 15657 over 33 -> bend to 15692 -> V 18597 -> 15796 -> V 18739 -> 15935 over 34 -> V 19682 -> 15796 over 35 -> bend up at x 20350 -> (20356, 15657) -> V 20356 -> 12126 -> V 15671 -> 11450. (The lower joints before x 18000 by net data plus via marks.) Row 15657 at column 36 is a dead end: it runs along the edge of 36 15570, no via.
            - **It ends at an OR gate, column 8 11396 (type 255, flipped):** inputs 11450 = PH and 11485, output 11415. Read from the acid photo.
            - **Input 11485** = V 15526 -> hidden step at y 7190 -> V 15503 -> 4050 = output of the flip-flop 7 4070 (type 80, inverter 7 3974). Its data 4400 = V 14887 = the same output of a second one, 7 4594 (inverter 7 4498). Data of that: 4923 -> V 15650 -> 4399 = output n73380 of the **PICTURE WINDOW LATCH 8 4172 + 4310**, 1 outside the window. Common clock V 14852. The two stages take the same output, so the sense is kept whichever output it is.
            - **So 11415 = outside the picture, sideways OR up and down**, the sideways part two clocks late. It goes to a strong set of loads round 7 9406 and, by net data only, to V 14886 and V 13504. **(Loads READ since, see "THE BORDER SIGNAL SWITCHES THE SIX COLOUR BITS".)**
            - **FALSE JOIN (1): (19531, 15796) and (19682, 15795) are two wires on one track.** The third input of the NOR3 34 15712 is therefore V 19533 -> 20509 = output of **NAND3 35 20390** (acid photo). Its three inputs are active low, any one turns the data pins on for a read:
              - 20439 = V 20188 = 20334 = NAND4 35 20178 = NOT (NOT A6, A7, NOT FExx, FFxx) -> **FF80-FFBF**.
              - 20404 = V 20096 = 20125 = NAND5 35 19934 = NOT (NOT A5, A6, A7, NOT FExx, FFxx) -> **FFC0-FFDF**.
              - 20474 = V 19682 -> 20788 -> V 17964 -> 20579 -> V 17283 -> 19881 -> V 16532 -> 19777 -> V 15815 -> 19533 -> V 15015 -> 18625 -> V 13841 -> 18382 = output of NOR2 27 18294, inputs 18312 = V 13325 = 17928 = NAND4 26 17770, and 18347 = V 13752 = 18940 = NAND3 27 18818. **Low when any of seven small gates fires.**
            - **(READ since, see "THE RAM DECODER IS READ, 1987"; 17685 is NOT A17 mapped.)** **The seven, partly read; together the RAM decoder (LIKELY).** Enable V 13988 = NOT FFxx. NAND3 27 18818: 18835 <- 27 18572 (NOT FFxx, 18591 <- inverter 27 18956); 18870 <- 28 18328 (NOT FFxx, 18451 <- 18277); 18905 <- 28 18782 (NOT FFxx, NOT A16 mapped). NAND4 26 17770: 17824 <- NAND3 26 17550 (17615, 17649, 17685 = A17 mapped); 17893 -> bend at x 13310 -> 17823 = NAND2 27 17770 (17789, 17858 <- 27 17594); 17789 and 17859 not named. Same shape as the ROM table: "a high mapped bit is 0" = RAM.
            - **Fits known facts:** RAM data reaches the CPU through the GIME. Luc Dion: unused FF80-FF9F read leftovers on his 1987s. The gates turn the data pins on for that whole range, register or not. It fits, it does not prove. FF00-FF7F and FFE0-FFFF have no term of their own here (FFE0 up is ROM).
            - **FALSE JOIN (2): (15505, 4051)** and the V 15497 tracer pieces: the wire V 15526 steps LEFT under row 7157; the via (15547, 7157) is another wire (clear pins).
          - **THE RAM DECODER IS READ, 1987: WHEN THE CHIP ANSWERS A PROCESSOR READ (2026-12-23).** `verilog/gime87_cpurd.v`, proved by `check_cpurd87.py` against the ROM decoder; four broken copies fail.
            - **T = 27 17980 (NAND4: A18 18068, A17 18103, A16 18138 = V 14653, NOT FFxx 18173; mapped bits) -> 18033 -> inverter 27 17884 -> 17893**, which bends up at x 13825 to 17858 -> V 13823 -> 17718 -> steps at x 13060 to 17684 (input of 26 17550); and via (13357,17894) -> 18033 left (input of 26 17982). T = top 64K, page FF excepted.
            - NOT A17 = strong inverter 27 18188 (18207 -> 18277). NOT A18 = 27 18956 (19045 -> 18975). NOT A15 = 27 17500 (17475 -> 17544 -> V 13754 -> 17789). FExx = inverter 29 19050 -> V 14959 -> 18103 -> V 13936 -> 17684 over 27 -> bends up at x 13095 -> via (13095,17650) -> 17649. FALSE JOIN: row 18103 right of x 13925 is not A17.
            - The seven terms: NOT A18; NOT A17; NOT A16 (each with NOT FFxx); 27 17770 = T, NOT A15; **27 17594 = T, FExx, MC3, NOT TY = constant RAM** (output 17753 bends down at x 13372 to 17789); 26 17550 = T, FExx, TY; 26 17982 = T, TY, 18068.
            - **18068** -> V 13271 -> 17195 -> V 13805 -> 16321 -> V 13778 -> 15728 -> V 14844 -> 15658 -> step at x 15760 -> 15623 -> V 17130 -> 16599 = clear pin of the latch at 30 16480; the same wire is on V1's pair. LIKELY the chip's reset, high in normal use; not followed to the pin. With it high, 26 17550 is redundant.
            - **Result:** below FF00 every read is answered by RAM or by one ROM, never both, never neither. In page FF the chip drives the data pins for FF80-FFDF and nowhere else (unless FF91 D1/D2 are set).
          - **THE BLINK CLOCK IS THE TIMER, 1986 (2026-12-23).** `verilog/gime_blink.v`.
            - Two toggle flip-flops in a row: column 5 12595 (clock row 12526) -> 13050 = V 20311 -> 13294 = clock of column 5 13275 -> V 20907, the blink phase. Both clears = V 19754, the reset.
            - First clock 12526 = V 18164 -> 11824 passes over column 7 -> V 17573 -> 14442 = the timer's event output, column 8 14053 (14439). The two rows of column 5 were looked at in the photo. **One joint is LIKELY, not seen:** row 11822/11824 across column 7 (x 17826 to 18040) is too crowded to follow by eye. The measured blink time supports it.
            - So the phase changes at every SECOND timer expiry. **Measured the same on a real 1987** (film, timer at $0FFF): change every 31.25 frames = 0.521 s = two periods. Measured first, gates read after. The 1987's blink gates: read since, the same circuit, see "THE 1987 UNDERLINE AND BLINK GATES".
          - **BLINK AND FF98 BITS 4, 5 MEASURED ON BOTH CHIPS (Luc Dion, 2026-12-23, by message).**
            - **Blink,** film frames (59.94 per second) between changes, 1986 / 1987: timer $0FFF 31.3 / 30.8, $07FF 15.7 / 15.5, $03FF 7.8 / 7.8. Two timer periods calculated (1986 N + 2, 1987 N + 1, line clock): 31.28 / 31.28, 15.65 / 15.64, 7.83 / 7.82. So every second expiry on both chips, and it scales with the timer. The 1987's 30.8 is 1.5% short; an earlier film of a 1987 gave 31.25, so taken as reading error. This confirms by behaviour the one unseen joint of the 1986 (row 11822 across column 7).
            - **FF98 bit 5,** composite TV, both chips: every hue turns by half a circle, palette and artifact colours (PMODE 4 too); black, greys and white stay. That is what an XOR on the burst does: the burst flips, the picture does not. On the 1986 the XOR is read (12 5783). On the 1987 it supported reading the cell 10 8995 as an XOR, since confirmed from its transistors.
            - **FF98 bit 4,** both chips: 4 grey levels, hue without effect, bit 5 without effect. As the gates say: hue off and burst off. 640-pixel patterns still show colour on Luc's TV, with hues that differ between the machines and drift: no burst, so no reference. Fits.
          - **LPRTEST ON A REAL 1987 (2026-12-23):** underline on line 7, 8, 8, 9, 9 for LPR 3 to 7, the same as the 1986. Nothing below the letters, no glyph rows repeat. LPR 7: the first text row 12 times down the screen. Rows 8-11 and the underline are now confirmed on both chips.
          - **THE BORDER SIGNAL SWITCHES THE SIX COLOUR BITS, 1987 (2026-12-23).** `verilog/gime87_border.v` (records the structure; no proof, there is no logic in it to prove).
            - **11415's loads = the S2 pin of six four-way selectors (type 56), one per colour bit.** Three of them were missing from cells87.csv: 5 8224-8640, 5 9237-9653 and 6 10772-11188, all flipped.
            - **Route of the border wire:** 11415 -> V 15650 -> 9810 / 9812 (S2 of 7 9406) -> V 14886 -> 10788 (S2 of 6 10772) -> V 13504 -> 10021 (S2 of 5 10004) -> jog at y 9880 -> V 13475 -> 9253 (S2 of 5 9237) -> jogs at y 9215 (to x 13502) and y 9076 (back to x 13475) -> 8519 (S2 of 6 8114) -> V 13477 -> 8240 (S2 of 5 8224). Jogs seen in the photo.
            - **FALSE JOINS on the way:** row 10788 over column 7 (east part = the latch reset V 15554, a different wire); rows 10789 and 10021 over column 5 (rounded ends); row 8519 over column 5 (west part = V 12941, the data input of 5 8224).
            - **S1, shared by all six:** V 13844 = output 11242 of inverter 6 11188 <- 11207 <- V 13703 <- 9392. **CORRECTED the same day: 9392 is NOT the Q of latch 4 9278, it passes over it** (see "THE OLD RED DRIVER IS FOUND"). **SOURCE FOUND: FF90 D7, see "S1 IS THE COCO MODE BIT".**
            - **Data inputs, offsets from the S1 end +20:** +35 = CoCo 1/2 border colour, +105 = FF9A bit, +140 and +175 joined beside every copy = palette.
              | Selector | FF9A latch | Bit | CoCo 1/2 input |
              |---|---|---|---|
              | 6 8114 | 8 10292 | D0, blue low | V 14741 (shared) |
              | 5 8224 | 4 11282 | D1, green low (FOLLOWED 2026-12-26, see "The plain registers"; was inferred: its data wire leads to D2's row 11556 at column 6, not resolvable by eye; D1 is what is left) | 8589 -> V 13019 |
              | 6 10772 | 6 11268 | D2, red low | V 13645 (shared) |
              | 7 9406 | 8 9864 | D3, blue high (FOLLOWED 2026-12-26, was inferred: what is left, and it shares blue's old wire) | V 14741 (shared) |
              | 5 10004 | 3 11270 | D4, green high | 10370 <- 10579 = NAND2 5 10526 |
              | 5 9237 | 5 11260 | D5, red high | V 13645 (shared) |
            - **The pairs are an independent check:** both red bits share one CoCo 1/2 wire, both blue bits share one, the greens have one each. The same as on the 1986.
            - **FF9A strobe** = V 15713 = 11626 = 11242 (inverters beside exactly these six latches).
            - **The old red wire has a driver here:** NAND2 5 11118, output row 11172 joined to V 13645 at (13645, 11137). Read in the next entry. Still open: blanking (not between border colour and selector here, as far as read), the outputs of the six, S1's source.
          - **THE OLD RED DRIVER IS FOUND, 1987; ALL COCO 1/2 BORDER COLOUR GATES READ (2026-12-23).** `verilog/gime87_border.v` + `check_border87.py`: proved against the documented colours and, for blue and the greens, against the 1986 gates. Four broken copies fail. Luc Dion's photos of both chips show the same colours.
            - **Red = NAND2 5 11118** (inputs 11137, 11207) of NAND2 5 10840 (10858, 10929) and NAND4 5 10942 (10997, 11033, 11068, 11102) = CSS AND (A/G OR (GM2 AND NOT GM1)). The prediction made from the 1986 colours was this function.
            - **Green high = NAND2 5 10526** (10545, 10614) with NAND4 4 10908 (10928 -> V 12759 -> 10614). **Green low = NAND2 5 10630** (10649, 10719; output 10684 -> V 13025 -> jogs -> V 13041) with NAND3 4 10770 (10789 -> V 12734 -> 10719). **Blue = NOR2 5 10422** (10475, 10510; output 10440). Same functions as on the 1986.
            - **Inputs, followed to the FF22 copy:** NOT A/G = V 12963 <- 11138 <- V 12021 <- 11242 <- V 11241 <- 12621 <- V 14110 <- 14192 (latch 27 14104); A/G = inverter 4 11092. GM2 = inverter 4 11616 (11627 -> V 12765 -> 11033, bend at x 12178 up to 10859) of NOT GM2 13424 -> V 12932 -> 12812 -> V 12316 -> 11661. NOT GM1 = 14088 -> V 12967 -> 12131 -> via (12214, 12129) -> V 12211 -> 10894 and 11068. NOT CSS = latch 29 13372, row 13457 -> V 15119 -> corner at y 13255 -> V 14951 -> 12292 -> V 12879 -> 10998, 10789, 10510; CSS = inverter 5 10770, output 10823, bends down at x 13078 to 10858 -> V 13590 -> 11102.
            - Seen in the photo: both ends at (12214, 12129), the corner at (15115, 13255), the bends at x 12178 and x 13078, the jogs of V 13025. The other joints are from the net data.
            - **CORRECTION, S1:** row 9392 does not come from latch 4 9278. The same cell type at 4 6940 has no metal at that place. West of the cell 9392 ends in a via at (12320, 9393) on V 12320, seen in the photo.
            - (The route first given here, to a pin buffer at 12 3378, held a FALSE JOIN at row 6775 over column 4. See the next entry.)
            - (The doubt recorded here, that a pin should not choose the border colour source, was right. SOLVED in the next entry.)
            - **Latch 4 9278, LIKELY RAM data:** its D, 9567, leads by 11067 -> bend at x 17443 -> 10995 -> V 19129 -> 10891 -> V 20074 -> jogs at y 9900-9950 and y 7435 -> V 20082 -> 5341 = buffer 13 5160 <- V 21021 <- the pad side at (20270, 2180), by position RAMD2. The bends were seen; the rows over the columns were not all checked for false joins.
          - **S1 IS THE COCO MODE BIT, FF90 D7; THE SIX BORDER SELECTORS ARE A LONGER CELL WITH A CLOCK (2026-12-23).**
            - **Route, from the mode bit wire to the selectors:** V 15907 (the CoCo 3 mode wire = inverse output of latch 27 13686) goes on up -> bend at (15905, 13025) -> row 13025 -> bend at (14984, 13025) -> V 14984 -> 12585 -> V 8922 / 8916 / 8914 -> 5415 -> 5413 over column 0 -> V 9862 -> 5518 over column 1 -> V 10682 -> hidden jog at y 6425 -> V 10669 -> 7508 over column 2 -> V 11408 -> 6775 over column 3 -> V 12321 -> V 12320 -> 9392 over columns 4 and 5 -> V 13703 -> 11207 = input of inverter 6 11188 -> V 13844 = S1. So **S1 = FF90 D7: 1 = CoCo 1/2 colours, 0 = FF9A.** Before this the meaning was by use.
            - Seen in the photo: the bends at 13025, the ends at 12585, 5413 and 5518, the bundle of tracks at y 8530-8830, V 12321 along its whole length, the vias at 9218 and 9393. The jog at y 6425 is read from the pieces on both sides of the row that hides it.
            - **Loads on the way:** inverter 3 9164 (output 9183 -> V 11297), and gates in column 2 (7346-7522) and column 3 (6750-6862) that are missing or wrong in cells87.csv.
            - **Two FALSE JOINS over column 4:** row 6775 (rounded ends at x 12335 and 12380; the east part, V 12734, is another wire) and row 9218 (ends at x 12330). The second one: 9218 EAST of column 4 = input +150 of the palette address switch 4 9068 <- V 13010 <- jogs at y 8940-9000 <- V 12986 <- 5797 = buffer 5 5726 of flip-flop 5 5218. By use a pixel colour bit.
            - **Row 9392 does cross column 5:** in the average of all six copies the selector has a curved piece of its own metal there. It is bare in 5 8224 and 6 10772, where no wire passes. In the other four a straight wire covers it.
            - **The six are not type 56.** They match it only at 0.38-0.39 (true copies 0.65-0.70) and are about 590 long, not 416. The first 230 are the same selector; the rest is storage and the output driver. All six are alike over the full length.
            - **(CORRECTED in the next entry: this wire is BLANKING, not a clock, so nothing shows that the cell stores.)** **Third shared pin, about +470: V 13447 / 13448, V 14861, rows 9183, 8170, 10719, 9952, 8589, 9881 at the six copies** <- 10543 = output of OR2 7 10420. By use the clock of the storage. It also reaches latch 7 10664.
            - The OR2's inputs: 10474 <- V 15279 (the takeover latch's "off" output, as recorded earlier) and 10509 <- V 14831 <- 12420 -> V 8483 going down to y 13354, NOT NAMED. A second OR2, 7 10246, has the same two inputs by the net data.
            - **Not read:** the storage circuit (latch or flip-flop), which pin is the output (+540 or +575 are the candidates), and so the exact dot at which the border colour changes.
          - **THE THIRD WIRE IS BLANKING; 1987 BLANKING READ, AND THE 1986 START COUNT CORRECTED (2026-12-23).** `verilog/gime87_blank.v`, `check_blank87.py` (proved, with the limits written in the check; five broken copies fail). At line 5 the stop side wins even over reset.
            - **blank = OR2 7 10420 = horizontal (10474) OR vertical (10509).** Shared pin +470 of the six border cells. "Clock" and "storage" in the entry above are withdrawn. (Upper half READ and outputs followed to the pins, see "THE SIX COLOUR BITS REACH THE R, G AND B PINS".)
            - **Horizontal = the old "takeover latch"**, OAI21 7 5674 + OAI211 8 6648, read from the transistor photo. Both halves take V 15712, the per-count strobe b. on <- 5691 <- V 15389 <- 6528 = NAND3 8 6510 (counts 16-31). off <- 6667 <- V 16543 <- 5516 = NAND5 9 5334 (count 110; its output end by count, type 157). off = 6737 = V 15279 = V 16602, 1 = blanked. So visible from 16 to 110.
            - E's flip-flop takes the "on" side, so E follows the visible part of the line. With E off the row address comes from counters: memory refresh during blanking fits, still by use. The old objection (overlap with the picture) falls.
            - **Vertical:** 10509 <- V 14831 <- 12420 -> V 8483 -> bends (8481,13356) and (8152,13361) -> V 8155 -> via (8159,16743) = output of AOI21 21 16720, and via (8159,17092) = input of AOI211 21 17002. The two are cross-coupled (17057 = V 8243 = 16778). (Rows 13357 beyond x 8156 belong to column 21, a false join.)
              - Strobe, both: V 7790 (16813, 16988) <- V 7789 <- 16325 over 20 <- V 6692 <- 16220 over 19 <- V 6105 <- 15838 -> V 4661 -> 14546 = input of the inverter 16 14520 that clocks the line counter. The join of 16325 to NOT a4 (21 16250) is FALSE: ring at x 7779, cell stub from 7805.
              - Stop: 16849 <- V 7506 <- 16603 = NOR3 21 16582 (a4 = V 8600 = Q of 21 15744; NOT b0; NOT b2) = line 5.
              - Start: 17022 <- V 7493 <- 17338 over 20 <- V 6639 <- 16954 over 19 <- V 6241 <- 16779 = NAND2 18 16720 of 16920 (NAND3 17 16746: V 5853, b2, inverter 16 16616) and 15767 (wide gate 19 15742, rows 15802 = V 5853, 15836, 15871 = a0, 15906 = b2, 15941 = b0, 15976 = b1, 16011). V 5853 as a4, 15836 as a1 and the wire 16011 / 16570 as the 50 Hz bit are INFERRED: they give 260 and 311, the 1986 lines.
              - Reset 17127 = V 7674, by place.
              - Seven of the ends on this route have a rounded cap that the tracer joins across; each was looked at.
            - **1986 CORRECTED:** the set side of the outer latch, OAI21 column 17 18060, has 18181 <- V 5205 <- 19295 = NAND3 column 18 19310 with V 4219 (NOT h5), V 4738 (h4), V 4454 (NOT h6): counts 16-31, the same gate as on the 1987. The count-10 gate (V 7896) opens only the burst. What gave it away: that gate has the blanking latch's own output as an input, as on the 1987.
            - (CORRECTED 2026-12-23, see "THE 1987 LINE ENDS AT 113": 16 to 109 on both, blanked 21 counts on both.) **Compared:** visible 16 to 109 on the 1986, 16 to 110 on the 1987. Blanked: 21 counts of 0.559 us = 11.7 us on the 1986 (count 0 comes twice), 20 = 11.2 us on the 1987 if count 0 comes once. Same lines on both. Not measured.
            - Second OR2 7 10246 (inputs 10299 and 10334) has the same two inputs; its use is not followed. Latch 7 10664 +55 on the blank wire: a passing row or a pin, open.
          - **THE SIX COLOUR BITS REACH THE R, G AND B PINS, 1987 (2026-12-23).** `verilog/gime87_border.v`, `check_border87.py` (proved).
            - **Output of the border cell = local +575** (all six copies: rounded stub on the left, wire only to the right). Row 9078 at 5 9237 is therefore NOT the palette address select row 9078 of 4 9068: false join over column 5.
            - **Each output goes to one strong driver** (type 156: input +182, output +78; 154 likewise) **and on to a pad:**
              | Cell | Bit | Route | Driver | To the pad |
              |---|---|---|---|---|
              | 5 9237 | R high | 9078 -> V 13552 -> bend y 6948 -> V 13671 -> 6040 | 5 5858 | 5936 -> V 13016 -> bend 3000 -> V 12660 -> 2240, R double wire |
              | 6 10772 | R low | 10614 -> V 14776 -> jog y 8830 -> V 14797 -> 8449 -> V 14886 -> 8239 over 7 -> V 15357 -> 7471 over 8 -> V 16257 -> bend y 6210 -> V 16231 -> jog y 5450 -> V 16292 -> 4504 | 8 4474 | 4609 -> V 15592 -> bends 2995, 2765 -> V 15135 -> 2262, R single wire |
              | 5 10004 | G high | 9846 -> V 13504 -> 9497 over 6 -> V 14612 -> 9636 over 7 -> V 15254 -> 3142 | 8 3124 | 3247 -> V 15705 -> 2240, G double wire |
              | 5 8224 | G low | 8066 -> V 13582 -> 8345 over 6 -> jog x 14870 -> 8309 over 7 -> V 15685 -> 7541 -> V 15677 -> 3282 | 7 3100 | 3178 -> V 14880 -> bends 2995, 2280 -> G single wire |
              | 7 9406 | B high | 9985 -> V 15342 / 15331 -> jogs y 7020 and 6600 (the second one under a row, by the order of the tracks) -> V 15334 -> jog y 6250 -> V 15360 -> 3526 | 8 3346 | 3422 -> V 15649 -> 2935 -> V 15185 -> 2250, B double wire |
              | 6 8114 | B low | 8693 -> V 14551 -> 9112 over 7 -> V 15358 -> 8344 over 8 -> V 16438 -> 7820 | 9 7640 | 7715 -> V 16453 -> bend y 6353 -> V 16432 -> 2355 -> 2280, B single wire |
            - The bends and rounded ends were looked at in the photo; the crossings over columns 6, 7 and 8 are from the net data.
            - **Two independent checks, no exception:** the colours named from FF9A and the CoCo 1/2 gates arrive at the pins of the same colour, and the three high bits at the double wire (centre and right joined, two of three inputs, as on the 1986). This also settles D1 and D3, which were INFERRED by elimination.
            - **(WRONG in its form, see "THE BORDER COLOUR CELL IS READ": no AND-OR gate but three gates.)** **Blanking in the cell, from the mean transistor picture:** z = NOT(a AND b, OR blank): N strip GND 415 - a 432 - b 452 - 468 z - blank 485 - GND 503; P strip 415 - a 427 - 440 VDD - b 455 - 465 - blank 480 - 495 z. Then an inverter (N gate 557, P gates 545 and 565) and the driver. So blank = 1 puts the pad input at the same level as colour 0: black, as on the 1986. Metal 1 joints inside the cell and the active-low sense of a and b are inferred.
            - Not followed: other loads of the six wires (rows 9112 and 7156 go on east, V 16165 also leaves driver 8 3346's input) = probably the composite circuit. Pad circuit: "THE ANALOG PADS ARE READ".
          - **THE 1987 COMPOSITE IS READ: SAME FUNCTION AS THE 1986, BUILT ANOTHER WAY (2026-12-23).** `verilog/gime87_composite.v`, `check_composite87.py`: proved equal to the 1986 gates for every input; six broken copies fail.
            - **The delay line of eight is the colour phase line, the two 8-to-1 selectors are the hue selectors.** The 1986 has fifteen 5-input NANDs for that job.
              - Selects: D2 = 7471 / 8239, D1 = 7541 / 8309, D0 = 8344 / 9112 (copy 2 / copy 1), the wires to the R, G, B drivers. I had noted those rows as "over 7" and "over 8"; they are the pins.
              - Switch 9 7848 (output 8028 -> V 17330 -> 7854 and 8098): select 7855 <- V 16174 <- jog y 5795 <- V 16165 = **D3**. Input 7995 = copy 1, input 7893 <- V 16601 <- 7297 = copy 2.
              - Copy 1, D0-D2 = 0-7: 8587 (constant or unused, wire V 14528), NOT T3, NOT T4, NOT T5, NOT T6, NOT T7, NOT T8, T1. Copy 2: T2, T3, T4, T5, T7, T8, NOT T1, NOT T2. **All 15 are the 1986's taps and senses, with the same skipped step between hues 11 and 12.** Each latch gives both senses: +86 of a flipped type 328 = true (it is the next latch's data), +16 = inverse.
              - Routes that needed the photo: 8834 -> bend (15438, 8800) -> 8796 -> V 16278 -> 8238; 8067 -> V 16331 -> jog 8150 -> V 16307 -> 8308; 9148 -> 9146 -> V 15651 -> 8971 -> V 16250 -> 8692; 8381 -> V 16315 -> 9146 (east part). **False join: row 9146 over column 8** (T1 west, NOT T2 east).
            - **Why "not colour bits" was wrong:** s2's row 7645 (V 18302) only passes the tap row of 11 7628; it is not the output of inverter 11 3088. It goes on -> V 19273 -> 8168 and 8412.
            - **Hue 0** (CORRECTED 2026-12-24) = OR4 with its own inverter, 12 8068: 8133 D0, 8168 D2, 8203 D1, 8237 D3 (V 19324, the wire of 8342); output 8272 -> V 20045 -> 8586, a pin of the grey gate. Low when all four are 0. Read from the acid photo: four gates in series on the right, then the inverter. NAND3 11 8432 has no part in it, it is a text gate; row 8098 only passes over this cell. The function is unchanged. **Colour 63** = NAND6 12 8278 (8307 D4, 8342 D3, 8377 D5, 8412 D2, 8447 D1, 8482 D0). **Grey** = NAND3 12 8536 (hue 0, colour 63, V 20022 = NOT mono) -> V 19573 -> 6073 -> V 18350; inverse = 11 4730.
            - **Active** = NOR2 10 10386 (10472 sync, 10507 blank; row 10403 belongs to the next cell). **blank here = OR2 7 10246** (10369 -> 10509 -> 10228 -> V 17203): the use of the second OR2, open until now. NOT sync = 10 10838 -> 10857 -> V 17527 -> 10612.
            - **Level gates:** a = 7-input NAND 11 6230-6500 (called type 140; seven gates counted in the acid photo): 6282 <- 11 5742, 6317 <- 10 7488, 6352 <- 10 10526, 6387 <- 11 5360, 6422 <- 11 5568, 6457 <- 11 4554, 6492 <- 10 7792 (jog y 6878). b = NAND5 11 6590: 6597 <- 11 8222, 6631 <- 10 7348, 6666 <- 11 4940, 6701 <- 11 7140, 6736 <- 11 6056. c = NAND3 10 10656: 10717 <- 10 9828, 10751 <- 10 10108, 10786 <- 10 8014 (staircase y 8440-8540).
            - **To the CVIDEO pad:** three type 156 drivers: a = 35 13556, b = 10 5196, c = 35 13348. Routes in the Verilog.
            - **So the logic does not explain Luc's different levels (1986 3.9 : 2.2 : 1, 1987 3.5 : 2.3 : 1).** What is left: the pad circuit, the drivers, the board.
            - **(The burst cell IS read now, see "THE 1987 BURST GATE IS AN XOR".)** **NOT read:** the burst polarity cell (10 8995-9195, size of an XOR; 9076 <- V 18043 and 9181 <- V 17958 come from below y 12000, 9146 <- V 18390 from above); the burst window's wire and mono's register (both found since, see the entries below); joints of the many jogs around (18200-18400, 7400-8250) are by photo at the ones used here.
            - **(SOLVED, see "THE PHASE LINE TAKES CRYSTAL/8") CONFLICT, OPEN: the phase line's input.** T1's data 8936 -> 8964 -> V 17230 checked again and stands. The older reading of V 17230's driver (10 9650-9808 <- OR2 9 11258 = clear or test) cannot be right if this is the colour clock: a level there would give no colour. Recheck which end drives V 17230 (it runs y 8249-12165; also 9530, 8238). If V 17230 is the 3.58 MHz clock, the names "clear" on its other loads (flip-flops 9 9914, 9 10630, 8 9236, 11 10072, 12 10212) fall too.
            - **(DONE: false join, n77667 = NOT h1.)** **To recheck because of this:** the reading that n77667 = T6 goes to the picture end gates 94 and 102. A colour phase there makes no sense; probably a false join on V 17205 / 17210.
          - **THE 1987 LINE ENDS AT 113, AND THE MISSING SYNC COUNT IS FOUND (2026-12-23).** `tools/hline87.py`, `tools/hcount87.py`, `verilog/gime87_blank.v` corrected.
            - **The mistake:** the low input of the end gates, V 17097 (rows 5690, 6109, 6423, 6632, 5341), was taken to join row 7053 = h1. In the photo it passes UNDER row 7053 (which runs on to its via at (17180,7051)) and joins row **7086** by the via (17097,7086). Row 7086 <- V 17097 <- 7715 <- V 18015 <- 7854 = **h0**. The tracer ended the wire at y 7042, 11 px before the crossing.
            - **n77667 = NOT h1, not T6.** Row 9285 -> right over 10 -> V 18112 (jog at 9276) -> 9180 -> V 18945 -> 7016 -> V 20000 -> 4433 = output of the buffer 13 4346 <- 4363 <- V 20540 <- 4957 = one output (+25) of 12 4932, the output inverter of stage h1. The other output (+60, row 4992) goes to the twin buffer 13 3964 = h1.
              - The metal between V 17210 and row 8516 (T6) at y 8370-8530 is a stub: the upper end is capped at (17130,8305), the right end turns down at x 17195 to row 8520. It runs beside V 17210 and does not touch it.
            - **Gates now:** 9 5532 = h6 h5 h4 h0 = **113**. 9 5334 = h6 h5 h3 h2 h0 = **109**. 9 6158 = h6 h5 NOTh4 NOTh3 h2 NOTh1 h0 = **101**. 9 5846 = h6 NOTh5 h4 h3 h2 NOTh1 h0 = **93**. 9 6856 = 19 and 10 7628 = 15 as before. 9 6546 has h0 and h1, as 27 needs.
            - **All decodes equal the 1986's but one:** the 1986 ends the line at 112 and holds count 0 twice; the 1987 ends it at 113 and has count 0 once. Both make 114 counts.
            - **Sync:** set at 113, cleared at 8 = 9 counts; picture end to sync start 113 - 101 = 12. The model as read gives line 114, 12, **9**, Luc Dion's three numbers, with nothing fitted. Of the 192 variants of the inferred points, only the senses as read still fit; no "one count late" is needed.
            - h0 has no clear and needs none: from 113 (odd) it steps to 0 by itself, and the clear is still held then for h1-h6.
            - **1987 blanking therefore opens at 16 and closes at 109, as on the 1986,** 21 counts blanked on both. The "one count later" is withdrawn.
          - **THE PHASE LINE TAKES CRYSTAL/8 (3.58 MHz), 1987 (2026-12-23).** T1 data 8936 <- 8964 <- V 17230 <- 9809 = output of the two-stage driver 10 9650. Its input is row **9669** (gate contact (17690,9670) in the acid photo); row 9737 only passes over. 9669 -> V 18194 -> 10332 over 11 -> V 19281 -> 11170 over 12 (also an input of the NAND2 12 11166) -> V 20128 -> jog at y 9880 -> V 20104 -> jog at y 7225 -> V 20165 -> row 6737 = output of 13 6676, the output inverter of the **crystal/8 stage 13 6291**. The same clock as on the 1986.
            - So V 17230 is not the clear line, and the names "clear" on 9 9914, 10630, 8 9236, 11 10072, 12 10212 stand.
            - Not followed: row 12190 from the bottom end of V 17230 west to x 5849 and up, V 5849.
          - **THE 1987 BURST GATE IS AN XOR, FED BY THE SAME PHASE AS ON THE 1986 (2026-12-23).**
            - **The cell, column 10 8995-9195,** is the 1986 library's XOR: the same transistor picture, contact for contact, as 1986 column 8 14978 (read from its transistors: NAND, OAI, inverter) and as the 1986 burst gate 12 5783. Sliding the first over the 1987 photo gives 0.70 on this cell and 0.33 or less on five others in the column (`tools/xor87.py`).
            - **Pins** (same places): output 9006, inputs 9076 and 9181. Rows 9041, 9111 and 9146 only pass.
            - **Phase input 9076** <- V 18013 -> jog 10233 -> V 18043 -> 12035 -> V 18126 -> 12189 -> V 17275 -> 12401 = output of an inverter in the middle channel (x 16630-16950, y 12285-12415: a NAND3 with its three inputs strapped together) <- 12297 <- V 17149 -> jog 11410 -> V 17116 -> jog 10090 -> V 17088 -> 9285 = output of the inverter 9 9268 <- 9320 <- V 17119 -> jog 8875 -> V 17103 -> 8238 = the inverse output of **T5** (9 8222, +16). Two inverters, so 9076 = NOT T5: tap 5 of the line, as on the 1986 (hues 3 and 11).
            - **Other input 9181** <- V 17958 -> 12617 -> V 21220 -> 14678 = the strong output (+14, Q) of the **latch column 37 14664**. Its clear is 14854, its data 14957.
            - **This latch holds CPU data bit D5 (PROVED since, next entry), so it is FF98 D5 (burst phase);** Luc's test on a 1987 shows FF98 bit 5 doing this job. The register number is read from the die, see "FF98 READ FROM THE DIE". The data wire is 14957 -> V 21225 -> 16598 -> V 20103 -> 16843 over 35 -> 16877 over 34 -> 16912 over 33 (also the data pin of latch 33 16886) -> V 18054 -> 16773 over 32 -> 16843 over 31 -> V 16447 -> 16704 (also the data pin of latch 29 16408) -> V 14731 -> 14506, a pin of the flip-flop 28 14470.
              - Its strobe buffer is 37 14992 (input 15028 <- V 21043 <- 14644). The neighbour latch 37 15536 (D1) has a separate buffer on another wire, so nothing says the two are one register.
              - False joins on the way: row 16598 over column 35 (caps at x 20010 and 20095), which leads to the reset wire; V 10362 at (10362,16742) and D5's via at (10362,16778) are two wires.
            - **Sense:** which burst phase goes with D5 = 0 is not settled, as on the 1986 (inversions between the hue selectors and the gates).
          - **THE BURST LATCH'S DATA WIRE IS D5, 1987 (2026-12-23).** From the end above: 14506 passes 28 14470 at its +36 row -> via (13770,14507) -> V 13773 -> via (13765,13913) -> 13913 over 27 -> **step up at x 13070 to 13878** (three stacked steps, clear in the photo; the tracer missed it) -> over 26, the data pin of latch 26 13860 = FF22 D5 -> via (12310,13877) -> jog 13840 -> 13809 -> V 12156 = **D5** as known.
            - So the latches 33 16886 and 29 16408, on the same wire, hold D5 too (registers not named). And the flip-flop 28 14470 has D5 on row 14506, so that row is not its clock.
            - Rows over columns were seen going in and coming out, not inside.
          - **THE MONO SETTING IS A LATCH ON D4, WRITTEN WITH THE BURST PHASE BIT, 1987 (2026-12-23; replaces the entry "THE MONO WIRE: FOLLOWED FAR, DRIVER NOT FOUND").**
            - **FALSE JOIN in the old entry:** row 10787 over column 12 is TWO wires. V 20048 (mono) ends at the via (20043,10787) and its row goes RIGHT; the row on the column ends at x 19945 with a rounded cap, bare chip between. All the loads in columns 3 to 8 named there (NAND2 11 8222 excepted) belong to that other wire, not named, driver open.
            - **Driver:** 8622 (12 8536) <- V 20022 <- jog -> V 20048 <- via (20043,10787) <- 10787 <- **inverter 13 10780** <- 10822 <- V 21044 <- 12586 <- V 21640 / 21625 (jog at y 13250) <- via <- row 14120 = output of **latch 37 14114**. One inversion, so the wire is NOT the bit: bit = 1 is mono, as documented.
            - **Data = D4:** 14400 (pin +286) <- V 21014 <- 13841 (data of latch 36 13556 too) <- V 20264 <- 16319 over 35 -> bend at x 19672 -> 16457 over 34 and 33 (data of latch 33 16432 too) -> V 18113 -> jog at y 15620 to x 18158 -> V 18158 -> jog UNDER row 15130 (clear in the acid photo) -> V 18107 -> via (18103,14610) -> 14610 over 32 -> step at x 17475 -> 14575 over 31 and 30 -> step at x 15940 -> 14540 over 29 (data of F6's latch 29 14244) = D4 as known. Rows over columns seen going in and coming out; in column 31 also in pieces between.
            - **SAME REGISTER as the burst phase latch 37 14664:** V 21043 runs without a break past the vias of rows 14469 (strobe buffer 37 14432), 14644 and 15028 (strobe buffer 37 14992). One strobe, D4 and D5: FF98's documented pair, mono and burst phase. The strobe is followed to its decoder in the next entries: it IS FF98.
          - **THE BURST WINDOW REACHES THE BURST GATE, 1987 (2026-12-23).** Latch 8 7138 + 6928, output 7191 (1 = window open) -> via -> V 16220 / 16230 -> 7680 (passes over the driver 9 7640) -> V 17330 -> 7086 (passes over the flip-flop 10 6718, no pin there) -> V 17986 -> jog at y 7890 -> V 17993 / 18002 -> 8238 = input +19 of NAND2 11 8222. All joints seen. False join: row 7086 west of x 15700. With this the 1987 composite logic has no unread part except the sense questions in the Verilog header.
          - **FF98 READ FROM THE DIE, 1987 (2026-12-23): THE STROBE OF THE MONO AND BURST PHASE LATCHES.**
            - **Decoder:** number 8 = row 14364 of the decoder column 32 -> step at x 17930 -> 14434 over 33 -> via (18885,14434) -> V 18882 -> 14364 over 34 -> step at x 19585 -> 14503 over 35 (F1's clear number too) -> via (20203,14503) -> V 20203 -> 14260. Page X (FF9x) = 14889 = V 17885 = 14784 -> over 33 -> step at x 18903 -> 14749 over 34 -> V 19652 -> 14294 over 35 -> V 20290 -> 14225. **NOR2 36 14208 = X AND number 8 = FF98**, output 14295 -> bend (20978,14295) -> bend (20978,14539) -> strong inverter 37 14530-14620 (map: 313 at 14566) -> 14610 -> step -> 14644 -> **V 21043**, low when written.
            - **Strobe route from there:** 14190 over 36 and 35 (only passes the buffer 35 14138) -> V 19337 -> 14609 -> V 18804 -> 14469 -> V 18145 -> 14329 -> V 18022 -> staircase y 15150-15250 -> V 18075 -> 15552 -> V 17421 -> 15762 -> bend x 16717 -> 15867 -> V 15554 -> 14994 -> V 14704 -> 14856 -> via (13750,14857) -> V 13742 -> 14227 -> V 13057 -> jog under row 13948 (acid photo) -> via (12995,13948) -> 13948 -> V 12210 -> 14123 -> V 11430 -> jog -> V 11441 -> 20268 -> V 10438 -> 13634 -> step at x 9395 -> 13600 -> V 8235 -> 14474 -> bend x 7750 -> 14612 -> V 6713.
            - **It serves seven latches, FF98's seven bits:** 21 13476 = D0, 19 14756 = D1 (LPR1), 25 13756 = D2, 37 14114 = D4 (mono), 37 14664 = D5 (burst phase), 21 14114 = D7, and 19 15256: **D3** (50 Hz), PROVED, see the next entry. D6 has no latch, as documented. Buffers: 21 13804, 19 14662, 25 14084, 37 14432, 37 14992, 21 14432, 19 15150. The latch-to-buffer pairing is by place.
            - **By-product, FF9D's strobe:** number D = 14750 of the decoder column 31 -> bend x 17297 -> 14960 -> step x 18015 -> 14924 over 33 -> V 18571 -> 14713 over 34 -> V 19532 -> NOR2 35 14242 with X -> buffer 35 14138, output row 14225 (left via (19650,14222)). Its loads: see "FF9D IS COMPLETE". Inside columns 33 and 34 only in/out seen.
            - Traps met: at (11440,20268) and (11473,20268) two vias of two wires side by side; the middle row of a type 314 buffer is not its output.
          - **LATCH 19 15256 IS ON D3, SO FF98 HAS ALL SEVEN BITS READ, 1987 (2026-12-23).** D3's V 14925 / 14927 -> 19918 over 28 -> bend up at x 13950 -> via (13925,19882) -> metal 1 jog (acid photo) -> via (13890,19953) -> 19953 over 27 to 21 -> via (7780,19955) -> V 7780 -> 20025 over 20 -> bend up at x 6960 -> 19920 over 19 -> via (6200,19918) -> V 6200 up to 15278 = data pin; also 16744 and 14965. The other end (14965 -> bend x 5358 -> 14755 -> via (4514,14722)) serves two more latches on D3, 16 14686 and 16 14208, not named.
          - **FF9D IS COMPLETE, 1987 (2026-12-23): EIGHT LATCHES ON ONE STROBE, BITS D0 TO D7.**
            - **Driver:** NOR2 35 14242 (X and number D) -> buffer 35 14138 -> 14225 -> V 19643 -> 14119 = input of the strong inverter 35 14032-14134 (the map has a 361 and a 434 there) -> **14050**, low when written.
            - **Strobe route:** 14050 -> V 19282 -> 14504 -> V 18774 (14923; 14399) -> 14399 over 33 -> step up at x 17965 -> 14294 over 32 -> V 17185 -> 14120 over 31 -> V 16334 -> 13911 over 30 -> V 15942 (14610, 16355, 16774); 14610 over 29 -> V 14617 -> 15624 over 28 -> V 13738 / 13750 (16530, 16984).
            - | bit | line | latch | strobe buffer |
              |---|---|---|---|
              | D0 | A11 | 34 14558 | 34 14452 |
              | D1 | A12 | 34 14978 | 34 14872 |
              | D2 | A13 | 31 13766 | 31 14084 |
              | D3 | A14 | 29 15990 | 29 16318 |
              | D4 | A15 | 29 14244 | 29 14572 (by place) |
              | D5 | A16 | 29 16408 | 29 16736 |
              | D6 | A17 | 27 16618 | 27 16946 |
              | D7 | A18 | 27 16174 | 27 16492 |
            - D0 to D4 were tied to A11 to A15 before, through the SAM switches; the strobe now says the same from the other side. For D5 to D7 the address line is from the documented layout; their outputs were not followed to the counter. D7 of 27 16174 rests on the older net data.
            - **(WRONG, false join on row 14050 over column 34; see "FF9C IS FOUND".)** The strobe also goes V 18880 -> 13388 = inverter 34 13336 -> 13352 -> V 18916 -> 13875 = an input of AND2 33 13870; see "FF9E IS COMPLETE", last part.
            - **FF90 D6 (MMU enable) = latch 25 14288:** the FF90 strobe goes on from 14053 -> V 13293 -> 13843 over 26 -> V 12004 -> 14647 = buffer 25 14606 beside it. Its data D6 is from the net data; output 14298 not followed.
          - **FF9E IS COMPLETE, 1987 (2026-12-23): EIGHT LATCHES ON ONE STROBE, BITS D0 TO D7.**
            - **Driver:** NOR2 28 14278 (X and number E) -> 14296 -> bend at x 15090 -> 14261 = input of the buffer 28 14174 -> 14191 -> bend at x 14830 -> 14157 = input of the strong inverter 28 14066-14168 -> **14087**, low when written.
            - **Strobe route:** west: 14087 -> V 13943 -> 17405 -> buffer 27 17366 (its row ends there with a cap at x 13390; row 17405 west of x 13335 is another wire, corrected). East: 14087 steps down at x 14890 -> 14121 over 29 (passes) -> V 15681 -> 15134 over 30 -> via (16665,15134) -> V 16640 -> bend -> 15238 over 31 -> V 17270 (16529, 17263, 17368); 17263 over 32 -> V 18170 (15726, 16389, 16843, 17297). Ends and bends looked at in the photo; rows inside the cell columns only in and out.
            - | bit | line | latch | strobe buffer |
              |---|---|---|---|
              | D0 | A3 | 32 17410 | 32 17314 |
              | D1 | A4 | 32 16898 | 32 17226 |
              | D2 | A5 | 33 17352 | 33 17244 |
              | D3 | A6 | 32 16582 | 32 16476 |
              | D4 | A7 | 33 16432 | 33 16336 |
              | D5 | A8 | 33 16886 | 33 16790 |
              | D6 | A9 | 27 17038 | 27 17366 |
              | D7 | A10 | 33 15770 | 33 15674 |
            - Data: D0 = 17438 -> V 17176 (the wire of F2 and MC0); D1 = 17193; D2 = 17367; D3 = 16598 -> V 17481 -> 17298, also the data pin of MC3's latch 31 17270 -> via (16310,17298) -> V 16310 -> 16286 -> V 14926 = D3, which also proves MC3 = D3; D4, D5 from the FF98 work; D6, D7 from the SAM work. Each buffer is matched to its latch by place. Address lines A3 to A8 are from the documented layout.
            - **(WITHDRAWN: these gates have nothing to do with FF9D; see "FF9C IS FOUND".)** **The extra gates on FF9D's strobe, PARTLY READ:** inverter 34 13336 turns the strobe over: 13352 = high while FF9D is written. AND2 33 13870 = (FF9D being written) AND w -> 13980. NAND2 34 13406 = NOT(w AND FF9D not being written) (its input 13491 is the strobe, via (18875,13491)) -> 13456 -> 14154 at flip-flop 33 14086 and 13631 at flip-flop 32 13422. w = V 18774 (13526 to 13910) = 13770, 13421, 13875 (at 32 13422 +453), 14155 (at NAND2 30 14068). So w is steered to one of two wires by whether FF9D is being written. **w's driver and the purpose are OPEN**; perhaps the flip-flop's own output. AND2 33 13730 = 13735 AND w -> 13840 -> V 18574 -> 14259.
            - **Trap:** x 18774 holds two wires: w (13421 to 13910) and FF9D's strobe (14399 to 14923).
          - **FF9C IS FOUND, 1987 (2026-12-23), AND THE "EXTRA GATES ON FF9D'S STROBE" ARE THE ROW COUNTER'S LOAD GATES.**
            - **The mistake:** row 14050 over column 34 is two wires. The east one (FF9D's strobe) ends at its via (19282,14050); the west one ends in a cap at x 19255 and is the Q output (+6) of latch 34 14044. Bare chip between, metal and acid photo. So FF9D's strobe has no extra gates.
            - **FF9C's gate:** NOR2 33 14800 = X (14889) and **number C**: 14854 -> via (18137,14854) -> V 18141 -> 14644 over 32 -> step up at x 17450 -> 14610 = output of the number decoder column 31 (D is 14750 there; the same 140 px lie between 8 and 9 in column 32). Output 14818 -> V 18601 -> 13700 -> buffer 33 13616 -> strong inverter 34 13546 -> 13526 = V 18801.
            - **Four latches, D0 to D3, as documented:** D0 = 34 13616 (data 13911 -> V 18915, F2's wire), D1 = 34 14044 (both beside buffer 34 13944), D2 = 30 13590 (buffer 30 13910), D3 = 29 14664 (buffer 29 14992). Strobe: V 18801 -> 14120 over 33 -> V 18086 -> 13840 over 32 -> V 17214 -> 13911 over 31 -> step at x 16530 -> 13946 over 30 -> V 15708 -> 15029.
            - **Loading, bit 1 (the row counter, by its load rule, next entry):** Q of 34 14044 -> V 18880 -> inverter 34 13336 -> 13352 -> AND2 33 13870 with w -> 13980 -> V 17882 -> 13596 = pin +174 of flip-flop 32 13422; and Q -> NAND2 34 13406 with w -> 13456 -> V 18739 -> 14154 -> V 18059 -> 13631 = pin +209. So w = LOAD, and each flip-flop gets a set and a clear. AND2 33 13730 does the same for flip-flop 33 14086 (pin +173 = 14259), probably bit 0. Which pin sets and which clears is not read; w's driver: next entry.
            - **Flip-flop type 26, flipped:** outputs +488 and +558 (+558 from the strong inverter at the end), +174 and +209 = the two load pins. Clock and its complement are metal 1 strips at the two cell edges. Row 13980 is two wires at x 17815 / 17872 (output, and the load wire).
          - **THE ROW COUNTER'S LOAD IS READ, 1987: BORDER OR (OLD MODE AND ROW STEP), THE SAME RULE AS THE 1986 (2026-12-23).**
            - **Load wire w:** 13526, 13770, 13910, 13421 - V 18774 - 13770 over 33 - V 18007 - 13875 over 32 - V 17419 - 14085 over 31 - V 16606 - 14155 over 30 - V 15824 / 15825 - 14365 = **output of NAND2 30 14312** (type 256 flipped).
            - **Input 14330** -> V 16353 -> 14505 = output of NAND2 30 14452. Its inputs: 14470 = the CoCo 1/2 mode wire (V 15788 - 15169 - 15135, known, a mode wire by use) and 14540 = the row step.
            - **Input 14400** -> V 16327 -> 14610 = output of the inverter 30 14602, input 14643 -> V 16447 -> 15832 over 30 -> V 15652 -> 15343 over 29 -> via (15118,15343) -> short V -> via (15118,15273) -> 15274 over 28 -> V 14113 = **PH**, high above and below the picture. **(CORRECTED: V 14113 is PH taken over by 36 15578, one count late, not PH itself = V 14112. See "WHAT THE 1987's BORDER SELECT SWITCHES".)**
            - So **w = PH OR (COCO AND step)**. In CoCo 3 mode FF9C counts for the first row only, in the old modes for every row. Luc Dion measured this on both chips.
            - **Row step wire:** 14540 -> V 16726 -> 15552 over 31 -> V 17213 -> 14120 over 32 -> V 17985 -> 14364 over 33 -> via (18820,14364) -> V 18825 -> sidestep left under row 15516 -> V 18790 -> 16110 = output of the strong inverter 34 16078, the last stage of a flip-flop that goes on below it (not in cells87.csv, not read). The same wire feeds the buffer 34 18645-18765 (input 18692, output 18762 -> V 18680 -> 18239 -> toward the row step logic in columns 35 to 37). The name row step is by use.
            - **False joins avoided:** 15343 at x 15090-15118 (the west row is the data pin enable Z, it steps down to 15378); 14364 at x 18820 / 18875; 16669 at x 15877 (known).
          - **THE ROW STEP FLIP-FLOP, 1987: CLOCKED BY THE STROBE OF THE PICTURE/BORDER LATCH (2026-12-23). Its data input is NOT settled.**
            - **Cell:** column 34 16078-16654 (not in cells87.csv), a flip-flop with a strong output stage on top (Q = 16110) and its clock inverter at the bottom (type 337, input 16598, the middle row).
            - **Clock 16598, whole way:** V 18708 -> 15970 over 33 -> V 18141 -> 15692 over 32, 31, 30, 29 -> step at x 15030 -> 15728 -> step at x 14860 -> 15764 over 28 -> V 13837 -> 16287 over 27 -> via (12943,16285) -> V 12943 -> **hidden sidestep right under row 16181** -> V 12973 -> 15904 over 26 -> step up at x 12460 -> 15869 = **strobe pin of the picture/border latch** (column 25 15850; V 11508). So that latch and the row step flip-flop share one clock. Bends seen in the photo.
            - The other end of the clock wire: 17262 = pin +16 of the two-way switch 34 17246. By its place this may be the switch's output, so the source of the strobe. Not read.
            - **False joins avoided:** via (12943,16145) is number 3's wire, not this one; 15728 west of its via (14830,15728) is the FFCx strobe.
            - **(HSYNC only passes; 16285 is no data pin after all, see "THE 1987 END OF ROW IS FOUND".)** **16285 (pin, by the row caps the clear)** <- V 19389 / 19395 <- 14818 = NOR2 35 14732 of the test bit (14749) and 14783 = output (13770) of the sync switch 35 13756.
            - **(NARROWED in the next entry: the data pin stays HSYNC by the pin map; the open point is the load gate's use of the wire.)** **CONTRADICTION, OPEN:** counted by the type 40 pin map the data row is 16563, and that wire is HSYNC (13910, known). Then the output would be a pulse on every line, and the load rule of the last entry would reload the row counter on every line in the old modes. Luc Dion's measurements rule that out. So either the data pin is another row (16215, 16250, 16425, 16460 also cross the cell), or the wire is not the row step. The name row step stays BY USE until the data pin is read from the transistors.
            - **By-product:** the block 31 15440-15730 is a two-stage driver, two inverters with four gates each (acid photo): stage 1 gate contact (16902,15555), stage 2 gate contact (16880,15598). (SETTLED in the next entry: input 15552, output 15727, inverted output 15450.) Its input and output rows are not settled (vias at 15450 and 15725). The map's types 365 / 313 there are wrong.
          - **THE ROW COUNTER COUNTS ON THE LINE SYNC; THE SWITCH BEHIND THE PICTURE LATCH'S STROBE (1987, 2026-12-23).**
            - **Row counter clock:** bit 0 (33 14086) <- its clock inverter 33 13998, input 14050 (right) -> metal 2 bend at x 18770 -> 13945 over 34 -> metal 2 bend at x 19435 -> 13980 = output of the inverter 35 13964 <- 14014 = output 13770 of the sync switch 35 13756. So it is clocked by the inverse of the switched HSYNC. Both bends seen in the photo; row 14050 over column 33 is two wires. Bit 1 (32 13422) is clocked from bit 0 (its clock row 13387 <- V 18170): a ripple counter, like the 1986's. Bits 2 and 3 not found.
            - **Strobe of the picture/border latch = the wire of 17262**, by the pin map of type 126 the output of the switch 34 17246. All vias on that wire looked at (18120, 15690 / 15970; 18700, 15970 / 16598 / 17262; the ring at (18735,15970) beside it is another wire). Its select 17437 is the TEST line (V 19477), the same line that selects in the sync switch.
            - Its two data inputs: 17402 = the signal E (driven by 7 5934) and 17297 = V 18568, the RAM selectors' phase wire. Which one passes in normal running is NOT READ. That it is E (one step per line instead of several per character) is by use only, and how often E moves is not read either.
            - **Two-stage driver 31 15440-15730, settled:** input 15552 (gate contact (16902,15555)), first stage's output = row 15450 and the second stage's gate, second stage's output = row 15727 (metal 1 strip x 16890 down to the via (16885,15723)). Row 15692 has no via there: the strobe only passes over. So the driver buffers the flip-flop's output (16110 = 15552), true on 15727 and inverted on 15450.
            - Loads of 15727: a cell in column 32 from about 15680 (looks like a latch; 13 other places in the chip match it at 0.75 or better) and the unmapped cells at 32 16110, 29 15620, 31 16808. None read.
            - **HSYNC (16563) goes on west**, partly by the tracer: V 18768 -> 16633 -> 16668 over 32 and 31 -> metal 2 bend at x 16540 -> y 16773 -> x 16450 -> 16808 over 30 -> V 15712 -> 16949 over 29 -> V 14599 -> 16879 over 28 -> bend at x 14110 -> 16950 over 27 -> bend at x 13380 -> 17056 over 26 -> V 11991 -> 17998 = switch 25 17954. (So 17056 / V 11991 is not the read/write wire, which ends at (14170,16950).) It IS the timer clock switch, READ since, see "THE 1987 COUNTER CELL AND TIMER ARE READ".
            - **(First half WRONG, see the next entry.)** **STILL OPEN:** the flip-flop 34 16078 has HSYNC on its data row and is cleared through the switched sync, so if its clock is a per-line signal its output is a pulse on every line. The load gate 30 14452 has that wire (14540) and the old mode wire (14470) as inputs. A reload on every line in the old modes is ruled out by the measurements. So one of these is still wrong or unread: how often the clock moves, the sense or name of 14470, or the use of w. The name ROW STEP for 14540 is not supported by its source.
          - **(HALF WRONG: HSYNC does only pass over, but 16285 is NOT the data pin; the data comes from the switch built onto the cell. See "THE 1987 END OF ROW IS FOUND".)** **THE DATA PIN OF THE FLIP-FLOP 34 16078 IS 16285; HSYNC ONLY PASSES OVER (1987, 2026-12-23).** Method: other copies of the same cell found by the acid photo (tools/copies87.py), the same row then compared in metal, with and without a wire (tools/mont87.py).
            - **Row 16563 (HSYNC) is not a pin:** of 14 copies (match 0.64 or better) six have no metal 2 wire at that height at all (12 3630, 12 4454, 13 4558, 26 15242, 32 14826, 37 18154). The type 40 pin map (+489) does not hold for this cell.
            - **Pins of this cell from its start:** outputs +35 and +70, one input +210 = 16285, wired in all copies, clock +525. The loadable copies have two more, +350 and +420. 34 16078 and 36 15578 have neither, so no set and no clear.
            - **So data = NOR2 35 14732 = NOT(Q of latch 37 16026 OR switched sync 13770).** Latch 37 16026 is FF91 D1, the undocumented bit, 0 in normal use. All joints looked at. In normal running data = NOT switched sync. **(CORRECTED 2026-12-26: this input is the RESET, not FF91 D1, see "Modes, row end and the letters".)**
            - **E moves once on every line:** the data of E's flip-flop 7 5934 is the "on" side of the horizontal blanking latch (OAI21 7 5674), counts 16 to 109, known since the blanking was read and not connected with E's use here before.
            - **Which input the switch 34 17246 passes is therefore open again.** With E as the clock both edges (near 17 and near 110) fall outside sync and the data would be the same every time, so the flip-flop would never move. The phase wire (17297) as the normal input would make it a resampled copy of the line sync, which is a useful signal. That is an argument, not a reading. Its polarity decides it.
            - **The old mode wire is cleared of suspicion:** its crossings over 25 (15415), 26 (15415), 27 (15135) and 28 (15135) look like the copies with a wire passing over, not like those without. One wire. Judged by eye. Its driver is still not found.
            - **(SOLVED, see "THE 1987 END OF ROW IS FOUND".)** **STILL OPEN:** either way 14540 is a signal of every line, and w = PH OR (old mode AND 14540) would reload the row counter on every line. Not possible by the measurements. Left to check: the joints of 14540 to 16110 with the same copy method, the pin rows of NAND2 30 14452 and 30 14312, and that the flip-flops 33 14086 / 32 13422 are the row counter (named by the FF9C load only).
          - **THE 1987 ROW COUNTER IS COMPLETE: FOUR BITS, THREE OF THEM FOLLOWED TO THE FONT ROM (2026-12-23).** So the name no longer rests on FF9C alone.
            - **The cell has exactly four copies on the die** (tools/copies87.py from 28 14470: 0.84, 0.80, 0.70, then nothing above 0.6): 33 14086, 32 13422, 28 14470, 26 14610.
            - | bit | flip-flop | output to the ROM | inverse output -> next clock |
              |---|---|---|---|
              | 0 | 33 14086 | 14574 -> V 17902 -> metal 1 bend at y 13265 -> V 17703 -> 12030 -> V 8747 | 14644 -> V 18170 -> 13387 |
              | 1 | 32 13422 | 13910 -> V 17440 -> 12910 -> V 8782 | 13980 -> bend -> 14015 over 31 -> V 16355, jog, V 16385 -> 14434 -> 28 14382 |
              | 2 | 28 14470 | 14960 -> V 14075 -> 12847 -> V 8815 | 15030 -> 14996 -> V 13123 -> 14577 = inverter 26 14520 |
              | 3 | 26 14610 | 15101 -> V 12346, not followed | 15171 -> V 12406 -> 15659 -> V 10386 -> 17825 |
            - **At the ROM:** V 8747, 8782, 8815 turn into three neighbouring rows (8436, 8402, 8372) at its lower edge; a fourth beside them (8335) comes from the right, column 0 7940, LIKELY character bit 0 as on the 1986. The bits' order at the ROM's own decoder was not checked. **(Bit 0 = character bit 0: followed since, see "The memories and the data port".)**
            - The stretch 14434 between x 14950 and 16385 was seen on the photo in one strip only, not joint by joint. That A6 of the row address outside the visible line comes from "28 14470" (older entry) means row counter bit 2, or the wire is only shared up to 26 14520. SOLVED 2026-12-24: that join was false, A6 gets line counter bit 2.
            - **THE CLEAR HAS THE 1986 FORM:** NAND2 32 14138 (14157, 14227; output 14192) of NAND2 32 14000 (14056, 14120; output 14085 -> V 17481 -> 14155) and 14225, a wire with many latch clears (reset, by use). 14056 -> V 17481 -> 13666 -> V 16516 -> 13387 = the select of the SAM / FF9D switches, high in CoCo 3 mode (route from the tracer, joints not looked at). So clear = reset OR (CoCo 3 AND 14120). Its pins on the counter cells are not settled.
            - So 14120 = 14540 stands in both places where the 1986 has its row step. Rows 14120 over 32 and 14364 over 33 agree with other copies (tools/mont87.py): one wire. The name ROW STEP is supported again by use, and what is missing is where the row-end decode gets into it (FOUND, next entry).
            - **Lead:** L0 -> V 7621 -> 17022, L2 -> V 10166 -> 16600, bit 3 -> 17825 all go to columns 21 to 24, y 16000 to 18000. (WRONG PLACE, they are in columns 20 to 22, y 18600 to 20800, next entry.) The row-end gates should be there (NAND4s 24 16232, 16406, 16582, 17034, NAND8 23 17666 are candidates, not read).
          - **THE 1987 END OF ROW IS FOUND: THE SAME DECODER AS THE 1986, AND IT IS THE DATA OF THE ROW STEP FLIP-FLOP (2026-12-23).**
            - **Collecting gate:** 22 20490 (type 88), output 20509. Seven inputs, one gate each; the last row of the cell is a supply tap.
            - | input | from | gate inputs | 1986 term |
              |---|---|---|---|
              | 20549 | 22 20354 NAND3 (out 20478, V 9387) | 20374, 20409, 20444 | e000 |
              | 20583 | 21 18642 NAND4 (out 18799, V 8159) | 18659, 18694, 18729, 18763 | e001 |
              | 20618 | 21 18816 NAND4 (out 18973, V 8544) | 18837, 18872, 18907, 18942 | e010 |
              | 20653 | 21 18990 (out 19151, V 8629) | 19007, 19042, 19077, 19111 | e011 |
              | 20688 | 21 19200 NAND5 (out 19396, V 8253, V 8269) | 19215, 19250, 19291, 19326, 19361 | e101 |
              | 20723 | 21 19444 NAND5 (out 19641, V 8365 / 8381) | 19459, 19494, 19536, 19571, 19606 | e100 |
              | 20758 | 20 19828 (out 19991, V 8324) | inputs with b1 and b3 on 19921, 19886 | count11 |
            - **The shared wires are those of the 1986:** V 8406 = NOT L2, V 8178 = L2, V 8463 = NOT L1, V 8254 = L1, V 7672 = NOT L0, V 7608 = L0 (18729), 18763 = b0 (e001) and V 8312 = b0 (e100), V 7548 = b1, V 7576 = b3. L0 and L2 are joined to the code generator by the net data; the other names follow from the pattern, which fits all six gates and no other way. The counter bits were not followed here from the flip-flops. Type 161 is a NAND4 plus tap here: its row +197 is the supply row with two double contacts. The fourth pin of the count 11 gate not looked at.
            - **Route of the row end:** 20509 -> metal 2 steps at x 9450 (up to 20478 over 23) and x 9980 -> 20512 over 24 -> via (11530,20512) -> V 11538 -> 20407 over 25, 26 -> V 13187 -> 19709 over 27 -> **metal 2 step at x 14050** -> 19674 over 28 -> V 14699 -> 20127 over 29 -> V 15522 -> 18485 over 30 -> **step at x 16420** -> 18450 over 31 (not the latch's enable, some copies have no wire there) -> V 17397 -> 17891 over 32 (same) -> **step at x 17900** -> 17856 over 33 -> V 18737 -> 16703 = input of the cell 34 16660. Each step and via seen in the photo; the four steps are missing from the tracer.
            - **Cell 34 16660-16822 = an inverting two-way switch, read from its transistors** (acid photo, five gates across each strip: data, select, data, and the select's inverter). Data 16703 and 16773, select 16808. Select 0 passes 16703 (assuming the select contacts cross over in metal 1 the usual way; READ since from the poly, no assumption left). Seven copies on the die (0 10042, 0 10914, 1 9870, 1 10914, 2 10914, 3 11022). **None has an output wire, and in the four looked at the switch stands against the same type of flip-flop:** its output goes up in metal 1 at x 19148 to the gate contact at +477 of that flip-flop. So flip-flop and switch are one unit, and in 34 16078 **the data is the row end.**
            - **Corrected pins of the flip-flop:** outputs +35, +70; data = gate contact +477; clock = left contact +455, here through the inverter at the end (input 16598); +210 = 16285 is neither, so a clear or set (its first reading). NOT(FF91 D1 OR switched sync) goes there. Its sense is not read. **(CORRECTED 2026-12-26: this input is the RESET, not FF91 D1, see "Modes, row end and the letters".)**
            - **36 15578 is the same cell UPSIDE DOWN**, so its older pin list is wrong. Clock 15615 (V 20398), data 15657 = PH (the row recorded as a dead end at column 36), output 16075, clear or set 15936. (CORRECTED: row 16110 there is the step wire passing to V 20341, not an output.)
            - **Its output 16075 -> V 20153 -> 16179 -> V 19333 -> 16808 = the select.** So outside the picture (PH, taken over by 36 15578) the row step flip-flop takes 16773 in place of the row end. The 1986 has no such switch noted. 16773 goes on both ways: east 16668 -> V 20236 -> 13526 -> V 20896 -> 12757 -> V 19714, west 16738 -> V 17312 -> 16879 -> V 16728. (NAMED: vertical sync, next entry.)
            - **The old contradiction is gone:** the step is no longer a signal of every line, it is set only on the last line of a row, so w = PH OR (old mode AND step) loads once per row.
            - (Clock source SOLVED: E. Sense of 16285 SOLVED: clears when low. See below.)
          - **THE STEP FLIP-FLOP'S OTHER INPUT, 16773, IS VERTICAL SYNC (1987, 2026-12-23). The 1986 has no such switch.**
            - **Source: a second latch of the same kind as the picture/border latch.** Output half 22 17522 (AOI21, type 252 flipped; the cell map wrongly has a type 249 there): output 17545, hold input 17581, set pair 17616 and strobe 17651. Other half 21 17178 (same AOI211 as 25 15850, found by the acid photo): strobe 17197, end 17232, output 17267 -> V 8372 -> 17581, hold 17302 <- V 8447 <- 17545, reset 17337 = V 7669. Cross-coupled, one shared strobe (V 8398, V 7790).
            - A third pair is 21 16718 (AOI21) with 21 16970 (AOI211), so the 1987 has three such latches like the 1986. By elimination that one is vertical blanking. Not followed.
            - **Route:** 17545 over 22 to 24 -> V 11509 -> 17301 over 25 -> V 12468 -> 16740 over 26, 27 -> metal 2 step at x 14060 -> 16774 over 28 -> V 15067 -> 16844 over 29 -> metal 2 step at x 15930 -> 16984 over 30 -> via (16688,16983) -> **metal 1 hidden under the row** -> V 16718 -> 16879 over 31 -> V 17312 -> 16738 over 32 -> step at x 18165 -> 16773 over 33 -> the switch 34 16660. On: step at x 19680 -> 16668 over 35 (passes a flip-flop; six of its copies have no wire there) -> V 20236 -> 13526 over 36 -> V 20896 -> 12757 -> V 19714 -> metal 1 bend at y 12290 -> V 19588 -> 11554. The short hidden piece at (16688-16718, 16985) is INFERRED: V 16718 ends under the row beside a via that has no other wire.
            - **Name:** 11554 is an input of the cell 12 11474, the library XOR (0.82 match with 10 8995; output 11484, inputs 11554 and 11658). The other input is HSYNC (V 19542). On the 1986 the one XOR of that kind is hs XOR vs = composite sync. So 16773 = vertical sync, by use. Its start and end lines (17616 <- NOR2 21 16862, 17232 <- V 7465) are not decoded.
            - **So on the 1987, outside the picture the step flip-flop follows vertical sync, not the row end** (both inverted by the switch, the flip-flop's own sense not read). What it is for: it loads the screen start address, next entry.
            - **1986:** flip-flop column 16 (type 40 flipped, 9433-9917): clock 9460 = V 7307, data 9494 = V 7433 = the row end, directly. Neighbours are a NAND2 (9330-9410) and an inverter (9937). No switch at the data pin (the clock does come through one, 16 10096). A real difference between the chips.
            - **16285 is LIKELY the clear:** the 1986's clear 9706 = V 6141 also comes from a NOR2 (column 17 9222). Its inputs: 9285 (V 5497) = sync, 9321 = reset by use (see "THE MODULES ARE JOINED").
            - Cell 25 17286-17460 has only this one copy on the die (P: three in series and one alone, so a NOR3 and an inverter); the map's NOR3 there is wrong and row 17301 LIKELY only passes. Not read.
            - **Corrected on the way:** V 16637 is not on this wire, it is the FFCx strobe.
          - **THE 1987 TAKES THE START ADDRESS DURING VERTICAL SYNC, READ ON THE DIE AND ALREADY MEASURED BY LUC DION (2026-12-23).** `verilog/gime87_step.v`, `check_step87.py`.
            - **The step flip-flop is clocked by E.** The switch 34 17246 (and the sync switch 35 13756, the same cell) read from the transistors: select 0 passes the data pin +51, select 1 the pin +156. At 34 17246 these are the phase wire 17297 and E 17402, at 35 13756 they are 13805 and HSYNC 13910. The shared select is the TEST line.
            - **Its level in normal running is 1,** by a third copy: 32 20598 (upright) has 20649 = the S1 encoder's output on the pin passed at 1, and 20753, another gate's output, on the pin passed at 0. S1 from 20649 is what fits the board (gime87_devsel). So normal = E and HSYNC. The level of the TEST pin itself is not concluded (the buffer in between is not read).
            - **Order within a line, 1987:** HSYNC counts the row counter up; at E's edge the step takes the row end, and load or clear act before the picture starts; NOT(FF91 D1 OR HSYNC) on 16285 ends the step at the next HSYNC. This is the order inferred for the 1986 from Luc Dion's FF9C photo. The rising edge (count 16) is meant by that photo, not read. **(READ since, see "THE 1987 ROW STEP COMES WHEN E RISES".)** **(CORRECTED 2026-12-26: this input is the RESET, not FF91 D1, see "Modes, row end and the letters".)**
            - **The 795 px address flip-flop has a switch at its data input.** Read on the copy that stands free, A6 = 37 17931: select 18100 (+170), data 18030 (+104, from the row step logic, AND2 37 17734) and 18205 (+275), both clock phases 18380 and 18308. 18380 = the step, buffered (V 21007 -> 18658 -> V 20215 -> 17227 -> V 19594 -> 18239 -> V 18680 -> 34 18762). 18308 = the step inverted (**CORRECTED: not V 21138, but V 21142 -> jog at y 17715 -> V 21114 -> 16947 -> jog at x 20430 -> 16913 -> V 20129 -> 16389, see "THE LAST PIN OF THE ADDRESS STAGES IS THE RESET"**). 18516 = V 21112 = reset, same entry. That 18205 is the FF9E bit is by use.
            - **Selects = the border signal.** A6 18100 <- V 21191 <- 16075 = output of 36 15578; A4 (35 16009) 16179, the same wire. A3 (33 17721) 17891, A7 (33 18593) 18762, A8 (34 17791) 17960: one wire, V 17939 -> x 17955 -> 15831 -> V 17184 -> 16529 -> V 16453, which is also the input wire of the inverter 30 14602 = PH. All sit at +170 of their stage.
            - **FALSE JOIN split:** row 16669 at column 30. The via (15872,16668) ends in its own cap; the row inside the cell starts at x 15955. West = A8, east = PH.
            - **The upper stages take the same clock, LIKELY:** 15620 of column 29 (buffered step, 15727 / 15450) is +450 of 29 15172. **(SETTLED for all 16, next entry.)**
            - **So a load needs a clock, and the clock is the step.** In the border there is no row end, so the switch 34 16660 puts vertical sync there: the last step of vertical sync takes FF9D / FF9E for the next picture. The 1986 loads without a clock for the whole border.
            - **MEASURED, gime-measurements section 4 (Luc Dion, CC BY 4.0), before this was read:** last FF9D write still taken, in cycles after waking on FS: 452 on the 1987, 2960 (first active line) on the 1986. FS is 4 lines = 456 cycles. FF9C is taken at the first active line on both (2960 / 2961), which fits too: the row counter's load has no clock.
          - **ALL 16 ADDRESS STAGES OF THE 1987 TAKE THE SAME CLOCK AND THE SAME LOAD SELECT (2026-12-23).** Rows +170 (select) and +449 (clock) of each copy traced; doubtful joints looked at in the metal photo.
            - | stage | select | clock (true step) |
              |---|---|---|
              | A3 33 17721 | 17891 | 18170 -> via (18700,18170) -> jog under row 18200 -> via (18675,18240) = V 18680 |
              | A4 35 16009 | 16179 | 16458 -> via (20165,16458) -> V 20180 -> step at y 16525 -> V 20211 |
              | A5 35 16883 (flipped) | 17508 -> step at x 19440 -> 17473 -> via (19325,17473) -> V 19333 | 17227 |
              | A6 37 17931 | 18100 -> V 21191 -> 16075 | 18380 |
              | A7 33 18593 | 18762 | 19042 -> V 18680 |
              | A8 34 17791 | 17960 | 18239 |
              | 35 15137 | 15307 -> via (19365,15307) -> V 19338 -> 16179 | 15586 -> V 19683 -> 15063 -> V 17849 |
              | 32 15660, 32 14824 (flipped) | 15831, 15447 | 16110, 15169, both on V 17849 |
              | 31 16358, 30 16498, 30 15660 | 16529, 16669, 15832 | 16808 -> V 16480, 16948 -> V 16467 -> 16808, 16111 -> V 16480 -> 15727 |
              | 29 15172, 28 15102 | 15343, 15274 | 15623 -> V 15624 -> 16111, 15554 -> V 14844 -> 15623 |
              | 26 15242 (flipped), 26 16078 | 15868, 16253, both <- V 12835 <- bend (12830,15798) <- 15798 <- V 14113 = PH | 15589 -> V 13269 -> 15275 -> V 13750 -> 15554, 16531 -> V 13271 (the same wire) |
            - **The map's inverter 27 15758 does not exist:** two supply taps (acid photo). Row 15798 = PH passes over them, so column 26 gets the same polarity as the rest.
            - So V 12835 is not joined to V 11508 across column 25 / 26: the "over" join on row 15869 is false there (V 11508 is the picture/border latch's strobe).
            - A9 to A18 are not told apart here. The inverted clock (+377) was seen at most stages, but A3's (18100 -> V 18598 -> 18240 -> V 17970 -> 18310 -> V 17367) was not followed to its source. (**READ since, and that route is WRONG:** row 18100 turns down in its own metal at x 18570 to row 18135, where a dim via (18647,18136) leads into V 18625 -> 18727 = inverted output of the clock buffer 34 18686. V 18598 is another wire.)
          - **THE 1987 ROW STEP COMES WHEN E RISES, AT THE START OF THE VISIBLE LINE, READ FROM THE TRANSISTORS (2026-12-23).** Until now this rested on Luc Dion's FF9C photo only. Assumes, as everywhere, narrow strip = N.
            - **End inverter of 34 16078 (t337, +490 to +580):** the middle contacts, N (+535) and P (two, +535), sit on the supply strips; the outer ones (+508, +563) are the output. The output's metal strip runs up the left side from +560 to the gate contact +455. So contact +455 = NOT 16598. Call it B, and the other clock line (contacts +408, +455 in the middle) A = 16598.
            - **First latch:** N: GND +477, gate data +460, gate B +437, node +427, gate A +411, gate feedback +393, GND +377. P: VDD +475, data +452, A +430, node +412, B +398, feedback +377, VDD +360. So it follows the data while B = 1 and holds while A = 1. **The flip-flop takes its data when 16598 goes high.** 16598 = 17262 = output of the switch 34 17246, which does not invert, so when E goes high.
            - **E's flip-flop, 7 5934, same structure right way up:** first latch node 6000 = NOT data, its inverse 6080 = data, second latch node 6158 = data (after the edge), its inverse 6240 = NOT data. The two output inverters: gate 6293 <- contact 6248 <- 6240, output row 6283; gate 6322 <- the gate wire of 6222 = second latch node, output row 6318. So **6283 = E = the data, not inverted**, and 6318 = NOT data.
            - Data = 5762 = "on" of the blanking latch, 1 from count 16 to 109 (gime87_blank.v). E is that, taken over by the crystal / 16 stage. So E rises at the start of the visible line, before the picture window opens (19 or 27).
            - So also E = 1 in the visible line for its other jobs: the enable of A3 / A4 in the adder and the select of the four address switches.
            - Middle joints of line A inside the cell were not seen one by one; A must be the inverse of B for the latch to work. The sense of the clear 16285 and the address stages' pin +585: SOLVED, next entry.
          - **THE LAST PIN OF THE ADDRESS STAGES IS THE RESET, ACTIVE LOW; SO THE ROW STEP IS CLEARED DURING HSYNC (1987, 2026-12-23).**
            - **Pin +585 joins wires with register latch clears at every stage where it was followed:** A6 18516 -> V 21112 -> jog at y 17750 -> V 21081 (clears of latches 37 15536, 37 16026, 37 16536, and 15936 = the clear of 36 15578). A5 17087 -> step at x 19670 -> 17122 -> V 19359, A8 18379 -> V 19372, A4 16598 -> V 19390, 35 15137 15726 -> V 19364: one wire, with the clear 15098 of latch 34 14978. A3 18309 and A7 19182 -> V 18117 -> the known jog at y 18240 -> V 18081 (clears 17017, 17088, 17472, 17542). 32 15660 16250 -> V 18081. 31 16358 16948 -> V 16577 (clear 15971). 30 16498 17088 -> V 16551 (clears 17403, 17927, 18380). 29 15172 15762 and 28 15102 15693 -> V 15008 (clears 14436, 14855, 16181, 16600). 26 15242 15449 and 26 16078 16671 -> V 13093. 32 14824 15029 -> 14225, called reset before.
            - 30 15660: row 16251 ends at x 16558 beside V 16577, the joint was not looked at.
            - It is called reset by use. (The RESET pad and its wire are followed in the next two entries; the joint is found: it is the RESET pin.)
            - **Clears when LOW, from the transistors (A6):** the pin's contact feeds the P gate +587, alone between VDD and the second latch node, and the N gate +600, the last of three in series to GND. Low therefore forces that node to 1 and the output row +763 to 0.
            - **34 16078 ends in the same piece mirrored** (outputs +35, +70 for +763, +735; clear +210 for +585; three N gates in series there too). So 16285 low clears, and the output 16110 goes to 0. 16285 = NOR2 of FF91 D1 and HSYNC, low during HSYNC: **the row step ends at HSYNC, as assumed.** And 16110 = the inverse of the inverting switch's output = the row end (or vertical sync) itself, 1 = step. **(CORRECTED 2026-12-26: this input is the RESET, not FF91 D1, see "Modes, row end and the letters".)**
            - **Correction, three stacked jogs at x 21055-21140, y 17710-17790:** V 21114 (above) -> V 21142 (below), V 21081 -> V 21112, V 21060 -> V 21085. V 21138 ends at its via (21135,17680) and is another wire. So A4, A5, A6 and A8 share one inverted clock, 16389.
          - **THE RESET PIN IS FOLLOWED TO THE CLEAR PINS IN THE WEST; THE CLEAR WIRES IN THE EAST ARE THREE TREES (1987, 2026-12-23).**
            - **Pad to buffer, seen in the photo the whole way:** RESET pad (3010, 1190) -> x 3300 -> y 2395 -> V 2705 / 2740 down beside the font ROM -> via -> y 11735 -> V 2828 -> via (2828,13428) -> input of the pad buffer 14 13414 (type 117, the type of the TEST pad's buffer). Output 13603 -> V 3426.
            - **The buffered wire goes straight to clear pins, no gate in between:** 13567 = the clear end of a flip-flop in column 15 (photo); 13919 = clear of latch 14 13788; and by the tracer 14336, 14827, 15350, 15768, 17200, 17899, 18108, 18353, 18841, 20064, all at the clear offset (+120 to +142, or +190 to +199 flipped) of latches in columns 14 to 17, over V 3426 to 3430 and V 4748 to 4758. Beyond column 18 the list has gate inputs in it too and is not checked for false joins.
            - The pin is low at reset and these pins clear when low, so the buffer does not invert. By use; its transistors were not read.
            - **East, joints seen in the photo:**
              - Tree A: V 16551 = V 16577 (via (16575,16948)) -> 12882 -> V 9490 -> metal 1 bend at y 12468 -> V 9329, up the left side of the top half (clears of 0 3228, 0 3648, 0 4066, 0 7940, 0 8568) -> 3354 -> step at x 10085 -> 3320 over 1 -> V 10625 (clears in columns 1 and 2). From 14225 also V 18079 -> staircase y 15150 to 15250 -> V 18139 -> jog at y 15585 -> V 18081. Address stages A3, A7, 32 14824, 32 15660, 31 16358, 30 16498.
              - Tree B: V 15008 -> 15693 -> step at x 14193 -> 15659 -> V 13107 = V 13093 -> V 13091 -> 13530 -> step at x 11425 -> 13564 -> V 11338. **(WRONG FROM HERE, see the next entry: the bend at y 14715 is another wire, data bit D6, lying on top. V 11258, 17964 and 18103 are D6, not reset.)** Address stages 29 15172, 28 15102, 26 15242, 26 16078.
              - Tree C: V 19363 = V 21071 = V 21081 through 14609 over 35 (it passes the pins of 35 14486 and 36 14486). Address stages A4, A5, A6, A8, 35 15137.
            - **(SOLVED, see the next entry: one wire.)** **OPEN: where A, B and C join each other and V 3426.** Everything named here on A, B and C is a clear pin or a gate input; no driver was seen. If one of them has its own driver, it could be reset combined with something else.
          - **ONE RESET WIRE, 1987: FROM THE RESET PIN TO ALL THREE TREES, NO GATE IN BETWEEN (2026-12-23).** Corners, vias and joints named here were looked at in the photo; the plain runs between them are the tracer's.
            - **West to B:** buffer output 13604 -> V 3426 -> V 3432 -> 14827 over 15 and 16 -> V 4748 -> up to its via (4747,14300) -> **14300 over 17** (missed in the trace from below) -> V 5428 -> 14196 over 18 (clear of 18 14068) -> **V 5963 / 5966**, 13672 to 20865, a clear or reset pin on every branch -> 18525 over 19 (clear of 19 18338) -> bend down at x 6650 -> 18629 over 20 (clear of 20 18504) -> via (7637,18629) -> **V 7645** (13600 to 20829, clears in columns 20 and 21).
            - **V 7645 to V 11338:** 20829 west of column 22 bends at x 8660 to 20860 -> passes over 22 20794 -> V 9413 -> 20757 over 23 -> bend at x 10520 -> 20792 over 24 -> V 11318 / 11314 (clears of 25 17596, 25 18294, 24 19700) -> **hidden step left under row 14927 to x 11303 -> hidden step right under the bend at (11340, 14715)** -> V 11338 = tree B.
            - **B to A:** V 15007 -> 14855 over 29 -> step at x 15935 -> 14820 = reset pin of the SAM pair 30 14696 -> via (16570,14820) -> V 16577.
            - **A to C:** V 18117 -> 18309 over 33 (clear of A3's stage) -> bend at x 18890 -> 18378 over 34 (clear of A8's stage) -> via (19365,18378) -> V 19372.
            - Also 30 15660: its clear row 16251 ends in a via on V 16577. So all 16 address stages are on it by the lists above.
            - **All twelve SAM pairs have their reset pin on it or on a branch named reset before:** V0 13807, V1 15659, V2 20097, F0 20865, F1 and speed 14609, F2 15412, F3 15203, F4 14225, F5 14820, F6 16043, all-RAM 17370 (earlier entry). Clears when low, so they start at 0.
            - **Loads, not drivers:** the inverters 20 15186, 22 17804 and 22 20264 have their gate contact on the reset row (acid photo). They make an active-high reset; their outputs are not followed.
            - **22 20794 (type 156) is the driver of RAM address pin Z1, not of reset:** output 20932 -> V 9357 -> pad 33, input 20828 (east part only) <- V 11290 <- 20757 <- V 12441 <- RAM selector 26 20494. Reset only passes over it on 20860: most other copies have no wire on that row. Z1 by the pad it reaches.
            - **What was called the lower part of tree B is CPU DATA BIT D6:** data pins of 27 17038 (known D6), 27 16618, 26 13336 and 25 14288 -> 14577 -> V 11397 -> 14682 -> bend (11340,14682-14716) -> V 11258 -> 17964 -> bend x 10520 -> 18103 over 24 and 23 -> via (9032,18104) -> V 9028 -> 15347 over 22 -> V 8624 -> 14928 over 21 -> bend x 7750 -> 14893 over 20 -> V 6855 -> 17897 over 19 -> bend x 6150 -> 17932 over 18 -> step x 5450 -> 17967 over 17 -> step x 4845 -> 18003 = ends in column 16. It is at the data pin's height of the latches 23 18084, 20 14872 and 16 17980: LIKELY three more register bits on D6, registers not named.
            - **False joins removed:** 14682 / V 11340 (two layers); 18105 at x 9010 (two rounded ends, so row 18105 over 22 is another wire); 14893 at x 7750-7780 (NOT V1 begins at its via); 19884 at x 10540; 19535 at x 11885; 20447 at x 4800 (column 17); 20828 at x 8680.
            - Still open: the wire 18068 on V 13271 (called LIKELY reset in its own entry) is not checked against this wire.
          - **THE THREE UNNAMED D6 LATCHES ARE NAMED, 1987: FF95, FF99, FF9F (2026-12-23).** Each strobe followed back to its NOR2 of page X (FF9x) and a number wire.
            - **16 17980 = FF95 D6 (timer, low byte).** Strobe with exactly eight latches: 14 13788, 16 13604, 17 13336, 18 14068, 16 14208 (D3), 15 17700 (CORRECTED, was 15 18154: the buffer 15 18028 lies below the flipped latch 15 17700), 15 18712, 16 17980 (D6). Gate: NOR2 18 18712, output 18735 -> V 5373 -> 18630 = input of the strong inverter 16 18540-18640 (the cell map wrongly has two small cells there) -> 18562, low when written. Inputs: 18804 -> V 6153 -> 20306 over column 19 -> V 6784 -> 20620 = **number 5** of the decoder in column 19; 18769 = the page.
            - **Beside it FF94's gate:** NOR2 18 18572, inputs 18595 (the same page wire, V 5908) and 18630 -> V 5939 -> jog at y 19045 -> jog at y 19818 -> V 5911 -> 19992 -> V 6811 -> 20480 = **number 4**. Output 18665 -> inverter 17 18862. From there on: see the next entry.
            - The page wire's name at these two gates rests on the shared input and on numbers 4 and 5; it was not followed on the photo to X (14889). (FF92's and FF93's gates share it too, with numbers 2 and 3.)
            - **20 14872 = FF99 D6 (lines per field, high bit).** V 9999 -> passes under row 17161 -> V 10007 -> 20338 -> bend x 12430 -> 20268 over 26 -> V 13242 -> 19604 -> V 13870 -> 19499 -> V 14871 -> 14156 -> V 15617 -> 13493 -> V 16666 -> 13597 -> V 17421 -> 13701 -> V 18033 -> 14085 -> bend x 18900 -> 14155 over 34 -> bend x 19620 -> 14085 over 35 -> bend x 20425 -> 13980 = output of the strong inverter 36 13964 <- 14050 <- bend x 20445 <- 14085 = output of NOR2 36 14034. Inputs: 14120 = X; 14155 -> V 20180 -> 14329 = set number of the speed bit R1's pair (FFD9) = **number 9**.
              - **Independent check:** the same strobe goes east, 13980 -> V 21156 -> 15342 -> buffer 36 15306 -> latch 36 14988, known before as FF99 D2.
              - Same strobe: buffers 20 13734 (latch 20 13416 = D7, a bit without a documented use), 20 14154 (20 13826 = D0: its data row 14124 is on V 7757; CORRECTED, was "D5 by elimination"), 29 14118.
              - A dark mark at (9993,17163) looks a little like a via between V 9999 and row 17161. It has no ring, and as a joint it would tie two outputs together: taken as a mark.
            - **23 18084 = FF9F D6 (horizontal offset).** Buffer row 18033 -> via (9392,18034) -> jogs under 18105 -> V 9384 -> 19990 -> 20026 (buffer 21 19984); and 18033 -> V 10268 -> 20058 -> V 11396 -> 18243 -> V 11962 -> 17545 -> V 11953 -> 16288 -> V 12861 -> 16427 -> V 14168 (15590-16415) -> 15588 -> via -> V 15126 -> 15483 over 29 -> V 15768 -> 15343 over 30 -> via (16690,15343) -> V 16695 -> 15204 = output of the strong inverter 31 15188 <- 15273 <- V 17100 <- 15412 <- buffer 31 15326 <- 15343 (right end) <- V 17130 <- 15169 = output of **NOR2 31 15082 = X and number F**.
              - Row 15343 at column 31 is TWO wires: the west one ends at its via (16690,15343), the cell's own row begins at x 16740. The tracer joins them.
              - Buffers on it: 23 17978, 24 20018 (24 19700 = D4), 25 18188 (25 18294), 25 17490 (25 17596 = D1), 21 19984 (21 19656), 31 16108 (31 15790). The other bits: next entry.
            - **All five FF9x gates read so far have the same build:** NOR2 of page and number, (buffer type 314 for some), strong inverter, strobe low when written.
          - **FF94, FF95 AND FF9F ARE COMPLETE, 1987: EVERY BIT NAMED FROM ITS DATA WIRE (2026-12-23).**

            | Bit | FF95 (timer low) | FF94 (timer high) | FF9F |
            |---|---|---|---|
            | D0 | 16 13604 | 18 14384 | 21 20692 |
            | D1 | 17 13336 | 16 15152 | 25 17596 |
            | D2 | 14 13788 | 16 15570 | 25 18294 |
            | D3 | 16 14208 | 16 14686 | 21 19656 |
            | D4 | 15 17700 (CORRECTED, was 15 18154) | none | 24 19700 |
            | D5 | 15 18712 | none | 21 20180 |
            | D6 | 16 17980 | none | 23 18084 |
            | D7 | 18 14068 | none | 31 15790 (HVEN) |

            - Twelve timer bits, eight FF9F bits, as documented; no spare latch on any of the three strobes.
            - **FF94's strobe:** 18665 -> V 5317 -> 18910 = input of the strong inverter 17 18822-18930 (two small cells in the map) -> 18840 -> V 5397 -> 14755 -> buffer 18 14712 (D0); and 18840 -> V 4615 -> jog at y 16345 -> V 4633 -> buffers 16 15898 (D2), 16 15480 (D1) -> jog at y 14930 -> V 4604 -> buffer 16 14592 (D3).
            - **Data wires, as far as followed:**
              - D0: 13638 -> V 4548 -> jog 16232 -> jog 16330 -> V 4557 -> jog 16810 -> V 4537 -> jog 18700 -> V 4586 -> 19993 over 17 -> V 5342 -> 14686 (18 14384 too) -> bend x 6110 -> 14510 over 19 -> V 6796 -> 14125 -> V 7757 (known D0) -> 20724 (21 20692).
              - D1: 13638 -> V 5423 / 5415 straight up through the bus -> via (5410,12002) = D1. The same 13638 -> V 4689 -> 15454 (16 15152).
              - D2: 13814 -> step x 3460 -> 13849 -> V 3934 -> 15873 over 16 (16 15570) -> bend x 4830 -> 15908 over 17 and 18 -> V 5830 -> 16046 -> V 6773 = the known D2 wire. 25 18294: 18313 -> V 11199 / 11193, known D2.
              - D3: 19955 of 21 19656 is D3's known row.
              - D4 (18004 of 15 17700 -> V 4052 -> 18457, shared with FF92's latch 15 18154): 18457 -> bend x 4720 -> 18421 -> V 5427 -> 17723 -> bend x 6900 -> 17512 over 20 -> bend x 7425 -> 17477 over 21 -> V 8169 -> 17337 over 22 and 23 -> V 10240 = data wire of 24 19700.
              - D5: 18736 -> step x 4070 -> 18666 over 16 -> V 4568 -> 17445 over 17 -> (5275,17445) -> jog -> V 5209 -> 18944 over 18 -> bend x 6235 -> 18909 over 19 -> V 6829 -> 14475 over 20 -> V 7563 -> 17757 over 21 -> bend x 8350 -> 17791 over 22 and 23 = the known D5 wire (23 17350). From (8347,17791) down V 8347 -> small steps at y 18400-18650 -> V 8337 -> jog at y 19675 -> V 8356 -> 20200 (21 20180).
              - D7: 14091 -> V 6238 -> 13916 -> V 6940 -> 13706 = D7. 31 15790: 16076 = D7's known row.
            - Not every joint of every wire was seen in the photo; the wires that join an already known data wire were.
            - Tracer traps met: row 15873 does not reach the cap at (4860,15873), it bends to 15908; row 18944 at column 19 is two wires.
          - **FF99 IS COMPLETE, 1987: ALL EIGHT LATCHES, BIT 7 GOES NOWHERE (2026-12-23).**

            | Bit | Latch | Buffer (input row) | Data wire |
            |---|---|---|---|
            | D0 (colours) | 20 13826 | 20 14154 (14194) | 14124 = V 7757 |
            | D1 (colours) | 37 15536 | 37 15430 (15485) | 15551 = V 21200 |
            | D2 (width) | 36 14988 | 36 15306 (15342) | V 20048 |
            | D3 (width) | 29 13790 | 29 14118 (14156) | 14086 = V 14926 |
            | D4 (width) | 36 13556 | 36 13874 (13911) | 13841 |
            | D5 (lines) | 20 14452 | 20 14346 (14404) | 14475 = V 6829 |
            | D6 (lines) | 20 14872 | 20 14766 (14824) | see "THE THREE UNNAMED D6 LATCHES" |
            | D7 (no documented use) | 20 13416 | 20 13734 (13776) | 13706 |

            - One strobe, low when written (its gate: "THE THREE UNNAMED D6 LATCHES"). New pieces: 13981 -> via (21145,13981) -> metal 2 bend x 21158 -> 13911; via (21150,15342) -> metal 2 bend -> 15485; 14404 -> via (7665,14404) on V 7672, seen in metal and acid. (CORRECTED: buffer 20 14346 was noted as being on another strobe.)
            - The bit names use the documented meaning; each bit number is from the data wire.
            - **D7 is stored and goes nowhere:** both output rows of 20 13416 (13427, 13497) are capped at both ends. Same as latch 36 on the 1986.
            - This also settles two old open points: D4 latch 36 13556 is FF99 D4, and 37 15536 (D1) is FF99 D1.
          - **FF90 IS COMPLETE, 1987: THE TWO INTERRUPT ENABLES FOUND (2026-12-23).**

            | Bit | Documented use | Latch | Buffer |
            |---|---|---|---|
            | D7 | CoCo 1/2 mode | 27 13686 | 27 14014 |
            | D6 | MMU enable | 25 14288 | 25 14606 |
            | D5 | IRQ enable | 21 17736 | 21 17630 |
            | D4 | FIRQ enable | 20 17222 | 20 17540 |
            | D3 | constant RAM | 31 17270 | 31 17176 |
            | D2 | SCS | 32 17840 | 32 17734 |
            | D1 | ROM map | 31 17746 | 31 18064 |
            | D0 | ROM map | 31 18200 | 31 18518 |

            - **New piece of the strobe:** past buffer 25 14606: 14647 -> V 11231 -> small hidden steps between y 15950 and 16100 (this wire steps left at y 16080) -> V 11222 / 11226 -> 20408 over 24 -> V 10297 -> 18696 over 23 -> V 9357 -> 18802 over 22 -> via (8225,18802) going UP -> step at y 18490 -> V 8242 -> step at y 17750 -> via (8222,17686) -> 17686 = buffer 21 17630 -> over 21 -> bend x 7637 -> 17582 = buffer 20 17540.
              - The via (8258,17686) next to it is another wire (V 8268).
            - **Data:** 21 17736 on 17757 = D5, 20 17222 on 17512 = D4 (both wires: "FF94, FF95 AND FF9F ARE COMPLETE").
            - D4 = FIRQ and D5 = IRQ from the documentation; their outputs were not followed to the interrupt pins. First step of 20 17222's Q: 17233 -> V 6667 -> 16989 -> V 5937 -> 16920, the +59 row of the cell 18 16860 (net data).
          - **FF92 AND FF93 ARE FOUND AND COMPLETE, 1987 (2026-12-23).** Twelve latches, two strobes of six.

            | Bit | Documented source | FF92 (IRQ) | FF93 (FIRQ) | Data wire |
            |---|---|---|---|---|
            | D0 | cartridge | 21 18234 | 17 20040 | V 7757 / V 4587 |
            | D1 | keyboard | 20 18050 | 15 20108 | V 6802 / V 4109 |
            | D2 | serial | 20 18504 | 14 19922 | V 6773 / V 3458 |
            | D3 | field sync | 19 17560 | 19 18338 | V 6200 |
            | D4 | line sync | 15 18154 | 18 18120 | 18457 / 18421 |
            | D5 | timer | 17 17060 | 17 20586 | 17095 / 20621 = V 5209, 5211 |

            - **FF92's strobe:** NOR2 20 19478 (inputs 19502 = the page wire of FF94 / FF95, 19537 = number) -> 19572 -> V 6871 -> 19432 -> strong inverter 20 19340-19450 -> 19362 -> V 6716 -> buffers 20 18398, 20 17944, 19 17454; 18454 -> V 7408 -> 18594 -> 21 18552; 17513 -> V 6065 -> 17025 -> 17 16966 -> V 4842 -> 18527 -> 15 18482.
              - Number: 19537 -> via (7517,19572) -> 19642 -> V 7698 -> 19886 over 21 and 22 -> bend x 9435 -> 19850 over 23 -> V 9867 -> 17580 -> V 10908 -> 17021 -> V 11980 -> 16113 -> V 13056 = **number 2**.
            - **FF93's strobe:** NOR2 19 18782 (18838 = the same page wire, 18803 = number) -> 18873 -> V 6690 -> 18944 = input of the strong inverter 19 18930-19030 -> 19013 -> V 6243 -> 18699 (19 18656), 18490 (18 18448) -> V 5287 -> jog -> V 5318 -> 20412 (17 20368) -> 20552 (17 20492); -> 20063 (15 20002) -> V 3489 -> 19890 (14 19826).
              - Number: 18803 -> V 6683 -> 18594 (west piece) over 20 -> V 7349 -> 18350 over 21 -> V 8571 -> 18070 over 22 -> V 9256 -> step -> 18279 over 23 -> V 10099 -> 19045 -> V 11169 -> 17161 -> V 12062 -> 16148 -> V 12946 = **number 3**.
            - **False joins met:** row 18594 is two wires (gap x 7363-7408); row 19885 at column 23 and at column 24 changes wires in stacked bends, so the number wire does NOT meet the reset at V 11317.
            - The sources in the table are the documented ones; the interrupt logic behind the latches is not read yet.
            - **LEAD, not checked:** type 19 (604 px) has thirteen copies: 2 10266 (text register) and twelve in columns 14-22. Those looked at (14 18904, 16 18678, 17 17422, 17 19392, 18 17124, 18 18924, 18 19916) have an end pin (+600, or about +22 when flipped) on a data wire; the other five are not checked. Likely the twelve request flip-flops with their read-back drivers.
          - **THE INTERRUPT LOGIC OF THE 1987 IS READ FROM THE EVENT GATES TO THE PINS (2026-12-23).** Same gates as the 1986 (`verilog/gime_irq.v`).
            - **Type 19 = the interrupt flag** (640 px; twelve copies in columns 14-22, the thirteenth, 2 10266, is in the text register): flip-flop on top, three-state driver to the CPU data bus below. No data row, so D is tied inside the cell. **(CORRECTED 2026-12-26: D is wired out. Four wires tie the data pins to supply taps, see "The interrupts" in the 1987 netlist.)** Clock via +63 on the left, a short wire to the type 340 buffer beside it; clear +213..217; flag output +422..424; read select +527..531; bus output +596..601. Flipped: y0 + 621 minus these.

            | Bit | IRQ flag | its AND2 (event + FF92 bit) | FIRQ flag | its AND2 (event + FF93 bit) |
            |---|---|---|---|---|
            | D0 | 22 17892 | 21 18084 | 17 19392 | 17 18956 |
            | D1 | 22 19044 | 19 19062 | 16 18678 | 15 19478 |
            | D2 | 22 19656 | 20 20038 | 14 18904 | 15 20666 |
            | D3 | 19 16724 | 19 17910 | 19 19322 | 19 18084 |
            | D4 | 18 17124 | 18 16860 | 18 19916 | 18 17944 |
            | D5 | 17 17422 | 16 17104 | 18 18924 | 17 19130 |

            - **Enable wires followed to the latch:** FIRQ D0 (19084 -> V 4814 -> 20063), D2 (20798 -> V 3402 -> 20239), D3 (18211 -> V 6126 -> 18351), D4 (loop 18072 - x 6145 - 18142), D5 (19259 -> V 5264, step -> V 5290 -> 20900); IRQ D0 (18105 -> V 7702 -> 18244), D1 (19083 -> V 6801 -> 18350), D2 (20061 -> V 6972 -> 18803), D3 (17933 -> V 6182 to y 17873, the height of latch 19 17560's Q), D5 (17130 -> V 4668 -> 17375). Not to the end: IRQ D4 (16885 -> V 5372 -> 18142 -> bend down x 4840), FIRQ D1 (19610 -> V 3968, step to x 3990).
            - **Flags together:** NOR3s 22 18504 (IRQ D0-D2) + 18 17772 (D3-D5) -> NAND2 20 17664 -> 17722, bend -> **20 17804** with 17896 -> V 7363 -> 18035 = FF90 D5. NOR3s 16 19552 (FIRQ D0-D2) + 18 19654 (D3-D5) -> NAND2 16 19374 -> 19469 -> V 4078 -> 16990 = **16 16932** with 17060 -> V 5425 -> ... -> 17233 = FF90 D4.
            - **To the pins:** 20 17804 -> 17861 -> V 6746 -> 16849 -> V 5460 -> 16955 -> step -> 16920 = large inverter 16 16732 -> 16815 -> pad at y 15932. 16 16932 -> 17026 -> V 4019 -> 15245 -> step -> 15212 = large inverter 14 15010 -> 15110 -> pad at y 14840. So the pad names IRQ (15932) and FIRQ (14840), until now set by the order round the die, are PROVED by FF90 D5 / D4 and FF92 / FF93.
            - **Events, partly followed:** D3 = the loop 18001 - 18141, up at x 6680; D4 = V 5988 -> bend y 12323 -> V 15527 (upper block; both followed since, see "THE TWO BORDER INTERRUPTS"); D5 = 18666 / V 6151 -> 14545 at flip-flop 19 14084 (timer, by the documented bit). D0, D1, D2 followed to their pads since, see "THE THREE INTERRUPT INPUT PINS".
            - **Still open:** what drives the read selects (FIRQ: V 4844 / V 5264 / V 4026 / V 3543; IRQ: V 4514, V 6179, V 9130, 18419 at 22 17892) and the clears (FIRQ: V 5939 / V 5376 / V 4533, V 3940 at 14 18904; IRQ: V 5316 / V 4785, 17128 / V 6939 at 19 16724, V 8664), so WHEN a flag is cleared is not known yet. **(SOLVED, next entry.)**
            - **False joins met:** row 18142 over column 18 (gap x 5390-5490), row 16954 between the output wire and event D4 (gap at column 18).
          - **WHEN THE 1987 CLEARS AN INTERRUPT FLAG: JUST AFTER THE READ (2026-12-23).** `verilog/gime87_irqclr.v`, `check_irqclr87.py` (one read stepped by the solver; three broken copies fail).
            - **Shape, once for FF92 and once for FF93:** read select -> flip-flop on the 3.58 MHz clock; "delayed select high AND select now low" -> clear. So a pulse from the end of the read to the next rising clock edge, at most one period (0.28 us). The flags stay up during the whole read.

            | | FF92 (IRQ) | FF93 (FIRQ) |
            |---|---|---|
            | OR2: number, shared term 1 | 24 17524: 17580 = number 2, 17615 | 25 17104: 17161 = number 3, 17196 |
            | NOR3 = read select, high | 24 17808: 17825, NOT E 17859, shared term 2 17894 | 24 18610: 18626, 18661, 18696 |
            | Select output | 17929 -> V 10154 -> 18417 | 18731 -> V 9924 -> 19081 -> V 9302 -> 19396 -> step -> 19431 -> V 7407 -> 19607 -> V 6838 -> 19852 |
            | Flip-flop (type 40 flipped) | 16 20142: data 20238 | 14 20282: data 20378 |
            | Its inverse output | 20727 -> V 4532 -> 20866 | 20867 -> V 3367 -> 19924 |
            | NOR2 "ended" | 16 20806 (20831 = select) -> 20901 -> V 4075 | 15 19862 (19889 = select) -> 19960 -> V 3573 |
            | NOR2 clear, low active | 16 19688 (19819, 19784) -> 19749 | 15 19060 (19085, 19120) -> 19155, bends to 19121 and 19085 |

            - 19784 and 19120 = V 3940 = the inverter 15 20794 of the chip reset (20867 <- V 3430): a reset clears the flags too.
            - **Clock:** 20343 / 20203 at the clock pin (+61; mean picture of the type 40 cells: the row with the gate contact) = V 2804 -> 12125 -> 12072 -> 12192 -> V 17230 = driver 10 9650 = crystal/8.
            - **IRQ select, the hidden sideways steps:** 18419 -> V 8190 -> step left under row 17826 -> V 8165 -> 17791 -> V 7348 -> 17373 -> V 6720 -> step left under row 17198 -> V 6698 -> 16813 -> V 6179 -> 17653. 18419 -> V 9060 -> step right under row 18802 -> V 9130. (IRQ D5 through V 4514 -> step -> V 4559 was not joined on the photo to the rest.)
            - **Why the polarity is sure:** with the flip-flop's other output the clear would be on all the time between reads and no flag could ever be set; a select that is high during the read follows from the NOR3 and from NOT E at its input.
            - **What it means:** an event that comes during the read sets its flag at once, so the CPU normally still sees it (except in the last moments before E falls); one that comes in the 0.28 us after the read of its own register is lost, unless its line gives a new rising edge later. Not tested on a real chip.
            - **1986:** its clear is one NOR3 with no flip-flop read there (V 5201 / V 13519, "clears while read"), so it looks different; how the 1986 keeps the bits steady for the CPU is not read. **(WRONG, there is no such difference: next entry.)**
            - **Not named:** shared term 1 = 17196 / 17615 = V 12115 = 16218 = V 13056 (lower run) = 19080, loop to 19187 at column 26; shared term 2 = 17894 = V 11480 = 17371 (NOR3 25 17268) = 20373 = 17685. Page FF90-FF9F and NOT R/W by use.
          - **THE 1986 CLEARS ITS INTERRUPT FLAGS THE SAME WAY: AFTER THE READ (2026-12-23).** The flag cells' second shared input, unread until now, is the real clear. What was called the clear (V 5201, V 13519) is the read select. Coordinates of the 1986 metal photo.

            | | FF92 (IRQ) | FF93 (FIRQ) |
            |---|---|---|
            | Read select | NOR3 column 17 11478 -> V 5201 | NOR3 column 17 11350 -> V 13519 |
            | To the flip-flop's data | V 8899 -> 16370 over column 13 -> V 11596 -> 15963 over 12 -> V 12060 -> 16106 over 11 and 10 -> V 15017 -> 14434 | 18657 over column 10 -> V 14829 -> 15341 |
            | Flip-flop | column 9 14048 | column 9 14954 |
            | Inverse output | V 14965 (13944) -> 14574 | 14853 -> V 14605 -> 13419 |
            | NOR2 "ended" | column 9 14553: 14538 = select, 14574 -> 14609 | column 10 13398: 13384 = select, 13419 -> 13455 |
            | Bend | x 14955, 14609 to 14643 | x 13630, 13455 to 13489 |
            | NOR2 clear | column 9 14658: 14643, 14679 -> 14714 -> V 14863 | column 10 13491: 13489, 13525 -> 13559 -> V 13629 = V 13611 |
            | Clear, to the flags | 16316 over 10 -> V 13787 -> 17048 over 11 -> V 12002 -> 15684 over 12 and 11 -> V 10858 -> 16683 -> V 9867 -> 17730 -> V 8612 -> 16958 -> V 7958 = V 7973 -> 4674 -> V 5688 | V 13611 |

            - V 14833 (14679 and 13525) = output 14748 of the inverter column 9 14763, input 14785 = V 15627 / 15637: the chip reset by its place, as on the 1987.
            - **Clock of both flip-flops:** buffers column 9 14463 and 15370, V 15504 -> 15350 over 8 -> V 17506 -> 15244 -> V 18243 -> 14654 = F2 (2026-12-21 dot clock section) = crystal/2, 14.3 MHz. The 1987 uses 3.58 MHz. So the pulse is at most 0.07 us here, 0.28 us there; that is the only difference found.
            - **The write gates' third input ("write wire", V 8492) is not R/W.** The NOR3s 17 11350 and 17 11478 share it as well: 11416 and 11555, joined by a bend at x 6525 -> V 6547 -> 11208 over 16 -> V 7616 -> 11138 over 15 -> V 8492 -> 11110. A wire that must be low for reads and for writes is NOT E by use; the 1987 has NOT E there, traced to the pin. R/W must then come in through the numbers (the second decoder for reads). Neither is traced on the 1986.
            - **False join found:** "V 10858 -> 16800 -> V 13583" is two wires. The vias (10850,16694) and (10850,16730) have bare chip between them; the lower one is data bit 3 (V 13587). The clear goes up from there.
          - **THE THREE INTERRUPT INPUT PINS ARE FOLLOWED TO THEIR FLAGS, 1987; A FALLING EDGE COUNTS, ON BOTH CHIPS (2026-12-23).** Every bend looked at in the metal photo.

            | Pin | Pad wire | Input cell (missing from cells87.csv) | Event wire |
            |---|---|---|---|
            | IL0 cartridge | 16695 -> x 2390 -> 18286 over 14 and 15 -> bend x 4105 | column 16, in 18353, out 18490 | 18492 -> V 4699 -> 19015 = FIRQ D0 gate 17 18956 -> V 5403 -> 18910 -> V 6124 -> 18769 over 19 -> bend x 6975 -> 18699 over 20 -> V 7671 -> 18175 = IRQ D0 gate 21 18084 |
            | IL1 keyboard | 17690 -> x 2275 -> 19822 over 14 | column 15, in 19820, out 19682 | V 3998 -> 19540 = FIRQ D1 gate 15 19478 -> bend x 5430 -> 19468 over 18 -> V 6127 -> 19153 = IRQ D1 gate 19 19062 |
            | IL2 serial | 18686 -> x 2245 -> 20250 -> x 2610 -> 20660 over 14 -> step x 3566 | column 15, in 20622, out 20484 | x 4110 down -> 20728 = FIRQ D2 gate 15 20666; x 4110 up -> 20412 over 16 -> step x 4700 -> 20376 over 17 -> bend x 5460 -> 20306 over 18 -> bend x 6115 -> 20341 over 19 -> V 6973 -> 20130 = IRQ D2 gate 20 20038 |

            - **The input cell is THREE inverters in a row, so it inverts.** The first has a very wide N and a very small P transistor (a low threshold, for TTL levels). The second and third share their supply strip and look like one two-finger inverter, but each gate has its own contact, and a short metal piece (3752,19742) carries the second's output to the third's gate. First read as two stages; the board showed the mistake.
            - **1986: the same cell,** same transistors, in columns 15 (5095 -> 5235), 16 (3102 -> 3241) and 19 (3098 -> 3240). Columns 15 and 19 were looked at, 16 by its spacing.
            - **Edge:** event = NOT pin. The flag's clock is event AND enable, and it sets when that rises: enabling with the event already true sets it at once (Luc, both chips). So a FALLING edge at IL0, IL1 or IL2 sets a flag.
            - **Agrees with the board** (Ty Sopko's schematic): IL1 = 7404 after a 74LS30 of the key lines, so low while any key is down; IL2 = 7404 of the serial line; IL0 = /CART directly. And with GKEY (Daniel Spears, 1987) and Luc's section 10 (both chips).
            - **Luc's open question** (the flag was also set on release, bounce or not?): by the gates a release gives a rising edge at IL1 and sets nothing. So it must be the key bouncing.
          - **THE TWO BORDER INTERRUPTS ARE SIGNALS ALREADY READ, 1987; LUC DION'S CYCLE COUNTS FIT THE DIE ON BOTH CHIPS (2026-12-23).**
            - **D3, vertical border = PH, the picture/border latch itself.** 18001 and 18141 (gates 19 17910 and 19 18084) -> bend x 6680 -> 17931 over 20 and 21 -> **bend down at x 8640** -> 17965 over 22 -> V 9390 -> 17685 -> V 10138 -> 16916 = output of 24 16792.
              - **FALSE JOIN:** row 17931 does not cross column 22. The row right of it (17930 -> V 9950 -> 19675) is NOT L2 of the lines-per-row decoder, from the inverter 24 19620; its input is V 10166 -> step at y 17195 -> V 10185.
            - **D4, horizontal border = the picture window latch, two clocks late.** V 5988 -> (5988,12360) -> 12323 -> V 15527 -> 11486 = V 15526 = flip-flop 7 4070, the same wire as the sideways input of the border OR 8 11396.
            - So, as on the 1986, both interrupts are the two halves of the border switch. Both are levels; the flag takes their start.
            - **Against Luc's runs** (gime-measurements, data/frame/M2_1986.txt, M2_1987.txt, CoCo text, 1.79 MHz; one cycle = one count). K is the wait where the second event is first seen, so the real gap is K + a constant. The constant from the runs over one full line: 114 - 73 = 41 for HS, 114 - 66 = 48 for HBORD.

              | Gap | 1986 | die | 1987 | die |
              |---|---|---|---|---|
              | HBORD to HS (92, 93; + 41 - 114) | 19 | 112 - 93 = 19 | 20 | 113 - 93 = 20 |
              | HS to HBORD (47, 46; + 48) | 95 | 95 | 94 | 94 |
              | VBORD to HS (45, 56; + 41) | 86 | strobe not read | 97 | 113 - 16 = 97 |

              The two directions are separate runs and agree. The 1987's count 16 is where E rises and the row step comes. That the latch's strobe is the same moment was open; this supports it.
            - **1986, a lead (READ since, see the next entry; one count off):** 86 puts the strobe V 17501 at count 26 in narrow modes, 28 cycles after HS. Luc's section 3 table: HS to VBORD is 8 cycles shorter in wide modes on the 1986 and the same on the 1987. The two picture starts (27 and 19) are 8 apart. So on the 1986 the strobe is likely the picture start.
            - **How long HBORD lasts:** Luc sees 55 of 114 cycles, the die gives 50 for narrow modes (picture 64). The likely reason: his probe enables the bit and reads FF92 a few cycles later, and a level that starts in between counts too. That program is not published, so not checked. Daniel Spears' 27 to 30 us is 48 to 54 counts.
            - **Serial edge confirmed:** Luc (section 2): EI2 sets when FF22 bit 0 goes from 0 to 1. The board inverts that line on its way to IL2, so the pin falls, as read.
          - **THE 1986 TIMES THE VERTICAL BORDER AND THE ROW STEP BY THE PICTURE START (2026-12-23).** The 1987 uses the rise of signal E (the visible line, count 16; not the CPU's E clock) for both.
            - **Strobe V 17501, back to its source:** (17492,14335) -> 14338 over 8 (passes the timer's flip-flop) -> V 15477 -> (15470,10767) -> 10767 over 9 -> V 14239 -> 9651 over 10 -> V 13303 -> 10240 over 11 -> V 12457 -> 10308 over 12 -> 10306 over 13 -> V 10221 -> 10650 over 14, 15 -> V 7307 -> 10265 = **output of the two-way switch 16 10096** (type 150). On the way it is also an input of 11 9381.
            - **V 7307 is also the clock 9460 of the row step flip-flop,** column 16 9433. So the 1986 has the 1987's circuit here: one switch, one clock for the frame latches and the row step.
            - **The switch:** select 10089 = V 6496 (the TEST pad's buffer). Data 10124 = V 6308 and 10232 (a loop to the NOR2 below, 10299). A second one, 16 10482, has the line clock V 7823 on the same pin as V 6308 and gives V 5497. The same pair as the 1987's 34 17246 and 35 13756. So V 6308 is the normal input, by that pattern and by the measurements below; the level of V 6496 is not read.
            - **V 6308 = V 4341:** via (6308,15808) -> 15808 -> the load pin of the gate 17 15738 -> 15806 -> V 5420 -> 18877 -> V 4344. That is **the load pulse of the FF9F counter = picture start,** decoded at 27 (narrow) or 19 (wide).
            - **CORRECTED: 18 18993 is not a double NOR2.** All its diffusions have contacts, so no transistors stand in series: a two-stage buffer. Input 19122 = V 5324 (the start NAND2), output 18982 = V 4341. Row 19050 (V 4188, V 5566) and row 19090 have wires on both sides. Taken as passing, not settled by eye. A NOR with V 4188 = NOT h4 would rise at 16 in every mode, which the measurements exclude.
            - **Against Luc Dion's runs** (gime-measurements, CC BY 4.0):

              | HS to VBORD, cycles | 1986 narrow | 1986 wide | 1987, both |
              |---|---|---|---|
              | Luc, section 3 (fixed probe) | 64 | 56 | 53 |
              | die, counts from sync | 29 (to 27) | 21 (to 19) | 17 (to 16) |

              The 8 between the widths fits exactly, and so does the 1987 not caring about the width. Between the chips the die gives 12 and 4, Luc 11 and 3: one count too many. **(Next entry: sync reaches its pin late, and that was not counted.)**
            - **For emulation, 1986:** text row, start address load and vertical border interrupt change at the left edge of the picture, so 8 counts earlier in 40/80 column widths. 1987: at count 16 always.
          - **THE ONE COUNT BETWEEN THE DIE AND LUC DION'S CHIP-TO-CHIP NUMBERS: DELAYS THAT WERE LEFT OUT, NOT A MISREADING (2026-12-23).** The size fits here, the exact value is in the next entry.
            - The table above counts from decode to decode. Two things come after the decodes:
              - **Sync reaches its pin late, on both chips:** latch set part way into its count (1986: second half, by NOT CK/16; 1987: second or third quarter), then two flip-flops.
              - **1987: signal E is late too.** (E is the visible-line signal of flip-flop 7 5934, once per line, NOT the CPU's E clock.) Its latch opens in count 16, the flip-flop takes it at a later edge of crystal / 16: at 16.5 or 17, which one is not read.
              - **1986: the picture start is not late.** Gates only from the counter to the strobe V 17501.
            - So on the 1987 the two delays cancel, on the 1986 only sync is late and the gap from sync shrinks.
            - **Numbers:** Daniel Spears (gime-data, CC BY-SA 4.0), 1987, 32-column text: /FS 137 dots after /HS, VBORD 2 dots before /FS, so 135 dots = 16.9 counts. With E at 16.5 or 17 that puts sync 0.6 or 1.1 counts late. The same delay on the 1986 gives 29 - 0.6 to 1.1 = 27.9 to 28.4 and a chip difference of 11.0 to 11.5; Luc sees 11 in whole cycles. ASSUMED: the same delay on both chips.
            - **(WRONG, corrected in the next entry: V 10681 and V 8620 have nothing to do with sync.)** The clock of the 1986 sync flip-flop 13 11685 was first given as 12054 <- V 10681. That row has its own via at x 10664 and never enters the cell.
          - **THE SYNC PIN IS TWO DOT CLOCKS LATE, SO IT MOVES WITH THE VIDEO MODE; ALL MEASURED SHIFTS FIT (2026-12-23).** `tools/syncphase.py`.
            - **1986, read:** buffer 13 12007 has its input on **12015** -> (11439,12015) = V 11441. The same wire is the input of the buffer 13 13926 (second sync flip-flop, 13 13999) and of 12 10062 and 10167 beside the flip-flop 12 10232 (horizontal border). **V 11441 = the DOT CLOCK** ("After the colour gates": rows 10066, 10167, 12015, 13926).
            - So sync and the horizontal border both go through flip-flops on the dot clock. They move together, and the gap between them does not change with the dot rate (Daniel Spears saw that).
            - **Calculated:** the latch opens in the second half of its count, then two rising edges of the dot clock (gates of `gime_dotclock.v`). Shift of /HS against 128-pixel graphics, in dots of 69.8 ns. Measured by Daniel Spears on a 1987 (gime-data, CC BY-SA 4.0; 2 colours in all graphics modes):

              | Mode | Dot rate | Calculated | Measured |
              |---|---|---|---|
              | graphics HRES 0-1 | 3.58 MHz | 0 | 0 |
              | graphics HRES 2-3, text HRES 0-3 | 7.16 | 4 earlier | 4 earlier |
              | graphics HRES 4-5, text HRES 4-7, CoCo mode with HRES 4-7 | 14.3 | 6 earlier | 6 earlier |
              | graphics HRES 6-7 | 1.79 (no rate chosen, the slowest) | 8 later | 8 later |

            - HRES 6-7 with 2 colours is no documented mode. That it falls to the slowest rate is read from the 1986 gates. The 1987 does the same, so **the 1987 has the same dot rate table, and its sync flip-flops (clock 11 4818) run on the dot clock: by this fit; TRACED since, see the next entry.** The latch must open at the middle of the count there too, so the 1987 strobe b is the third quarter, not the second.
            - The CoCo mode line fits as well: HRES2 goes to the rate gates without a CoCo 3 gate, as read.
            - **The one count between the chips is closed.** The sync delay is the same on both, so it drops out. What stays: signal E rises at 17, one count after its decode (16.5 would give 11.5 and 3.5). 1986 minus 1987, from sync to vertical border: narrow 29 - 18 = **11**, wide 21 - 18 = **3**. Luc Dion measured 11 and 3 (64 / 56 against 53).
            - Luc's 1986 rows for 160 and 80 dots (55 and 54 cycles, not 56) fit: the slower rates bring sync 0.5 and 1.5 cycles later.
          - **THE 1987 DOT CLOCK IS READ: THE SAME GATES AS THE 1986, AND SYNC AND THE HORIZONTAL BORDER RUN ON IT (2026-12-23).** Until now this was only a fit to Daniel Spears' numbers. Traced from the flip-flops back to the crystal divider, every joint looked at in the photo unless marked.
            - **One clock wire:** driver 11 4798-4936 (called 365 + 361 in the cell map; one gate contact at (18755,4920)), output 4817 -> V 18070 up to 4643 (buffer of the sync flip-flop 10 4678) and V 18067 down to 5620 (buffer of the second one, 10 5656). 4643 -> over column 10 -> bend x 17520 -> 4469 over column 9 -> bend x 16600 -> 4539 over column 8 -> bend x 15592 -> 4435 (7 4396) -> V 14852 -> 4959 (7 4920): the two horizontal border flip-flops. So sync and horizontal border move together on this chip too.
            - **WRONG before:** "clock <- 4851 <- 12 3560 <- V 21798, part of the crystal clock's drivers". That is a data wire: V 21798 comes from the pad RAMD6, and row 4852 only passes over column 11.
            - **Driver input 4922** -> V 18407 -> 6003 = output of NAND2 11 5916. Its inputs:
              - 6038 -> V 19398 -> 6143 -> S bend at x 19510 -> **6178** = output (three vias) of the two-stage driver 12 6022-6190, input 6038 -> V 20055 -> 5096 = 13 5036, the **crystal / 2** stage. (False join: V 19514 passes under the S bend and ends in the via (19514,6213). Another wire.)
              - 5968 -> V 18098 -> 8656 = output of NAND4 10 8640, the four rate gates:

              | Input | Gate | Takes |
              |---|---|---|
              | 8726 | inverter 10 8814 | sel14 (V 17510) |
              | 8761 | NAND2 10 8884 | sel7 (8901), crystal/4 (8971) |
              | 8796 | NAND3 10 8326 | sel3 (8343), crystal/4 (8377), crystal/8 (8412) |
              | 8691 | NAND4 10 8150 | none (8273), crystal/4 (8307), crystal/8 (8238), NOT crystal/16 (8203) |

              none = NOR3 10 8502 of sel14 (8552), sel7 (8587), sel3 (8622). **Gate for gate `gime_dotclock.v`.**
            - **Divider wires:** crystal/8 = V 17230 / 17238. NOT crystal/16 = 8203 -> V 18199 -> jog y 7960 -> V 18237 -> 7016 -> 6946, the clock wire of signal E. crystal/4 = buffer 10 9444 (input 9530) <- V 18277 <- 10123 <- V 19396 -> **shift of one place at y 7850 to 8050** -> V 19417 -> 7644 -> V 19418 -> jog y 7540 -> V 19395 -> 7156 = 12 7096, the crystal/4 stage.
            - **Trap:** at y 7850 to 8050 all wires between x 19360 and 19500 step left by one place. V 19396 below is V 19417 above, not V 19391.
            - **(READ since, see the next entry.)** **Still by use, not traced:** which of sel14, sel7, sel3 is which. The names follow from their place in the four gates; sel14 = 11 7872, a NAND3, as on the 1986. Their gates back to FF99 are not read.
            - Still by fit: the strobe's quarter of the count, and E at 17.
          - **THE 1987 PICKS ITS DOT RATE WITH THE SAME GATES AS THE 1986, AND FF99 BIT 4 STILL REACHES THEM IN THE OLD MODES (2026-12-23).** The three select wires followed back; joints seen in the photo.
            - **Selects:** sel14 = NAND3 11 7872 (7993). sel7 = NAND4 5 7592 (7612 -> V 13700 -> 6913 over 6 -> V 14658 -> 7087 over 7 -> bend x 15700 -> 7121 over 8 -> V 16425 -> 7750 over 9 -> V 17125 -> jog y 7890 -> V 17075). sel3 = NAND3 6 7908 (8030 -> bend x 14875 -> 8099 over 7 -> V 15388 -> 8518 over 8 -> V 16221 -> 8762 over 9 -> V 17182).
            - **Their gates, inputs by wire** (names a1 to c3 as in `gime_dotclock.v`):

              | 1986 | 1987 gate, output | gfx | HRES2 | HRES1 | CRES1 | CRES0 |
              |---|---|---|---|---|---|---|
              | a1 / a2 | NAND5 11 7290, 7471 | 7436 | 7401 | 7366 | not: 7331 | 7296 |
              | a2 / a1 | NAND5 11 8000, 8028 | 8063 | 8098 | 8133 or 8202 | not: 8168 | the other |
              | a3 | NAND2 11 7628, 7714 | not: 7749 | 7679 | | | |
              | b1 | NAND5 6 7534, 7714 | 7682 | not: 7647 | 7612 | not: 7577 | not: 7542 |
              | b2 | NAND5 7 9198, 9217 | 9252 | 9286 | not: 9321 | not: 9356 | 9391 |
              | b3 | NAND4 6 8918, 9078 | 9043 | 9007 | 8973 | 8937 | |
              | b4 | NAND2 5 7244, 7333 | not: 7368 | not: 7298 | | | |
              | c1 | NAND5 6 8698, 8728 | 8763 | not: 8798 | 8833 | not: 8867 | 8903 |
              | c2 | NAND5 6 7290, 7472 | 7437 | not: 7403 | not: 7368 | not: 7333 | not: 7298 |
              | c3 | NAND4 6 7732, 7891 | 7856 | 7821 | not: 7786 | 7751 | |

            - The whole table hangs together by shared wires alone: HRES1 = V 13816 / 13822, NOT HRES1 = V 14050 / 14660, HRES2 = V 14638 / 18510 / 18522, NOT HRES2 = V 13987, CRES1 = V 14684, NOT CRES1 = V 14598 / 17903 (inverter 6 8048), CRES0 = V 13872 / 14499, NOT CRES0 = V 14571 (inverter 6 9862), gfx = V 13740 / 13731 and V 19107.
            - **HRES2 = FF99 D4, NO GATE:** latch 36 13556, true output 13561 -> V 20286 -> 12873 (one row, x 16639 to 20293) -> jog x 16630 -> 12846 -> V 14622 -> V 14638. As on the 1986. So in CoCo 1/2 modes FF99 bit 4 changes the dot rate on the 1987 as well.
            - **HRES1 = FF99 D3, gated:** latch 29 13790, 13807 -> V 15091 -> 13354 = NAND2 28 13300 (other input 13424 = V 14756 = CoCo 3 mode), 13389 -> V 13851 -> 13668 = NAND3 27 13546, output 13564 -> V 13907 -> jog y 13260 (at the edge of the supply bus) -> V 13817. Its other two inputs, 13633 (NAND2 28 13440) and 13598, are the old mode terms, as on the 1986.
            - **Measured already, fits:** Luc Dion (gime-measurements) saw FF99 bit 4 act in CoCo 1/2 modes the same way on both chips: PMODE 4 shows only bit 7 of each byte, 32-column text shows 64 characters. Daniel Spears (gime-data) found sync 2 dots earlier in CoCo mode with that bit set, on a 1987.
            - **(FOLLOWED since, see the next entry.)** By use, not followed to their latches: CRES0, CRES1, gfx, txt. In a1 / a2 the pins 7296, 7366, 8133 and 8202 are not told apart; the names above come from what the other gates need.
          - **THE 1987 MODE WIRES CRES0, CRES1 AND GRAPHICS ARE FOLLOWED FROM THEIR LATCHES TO THE RATE GATES; SAME GATES AS THE 1986 (2026-12-24).** The names given by use in the entry above are confirmed.
            - **CRES1 = CoCo 3 mode AND FF99 D1:** latch 37 15536, inverse 15761 -> V 21631 -> via (21593,15342) = inverter 37 15326, output 15375 -> metal 2 bend at x 21630 -> 15237 = NAND2 37 15222 (other input 15307, taken as CoCo 3 mode, not followed), output 15272 -> V 21631 (upper piece) -> 15167 = strong inverter 37 15082-15180, output 15097 -> V 21184 -> 12225 over column 13 -> V 14691 -> 8937 -> V 14684. V 21631 is two wires: metal 1 is missing from y 15290 to 15330, where only the metal 2 bend shows.
            - **CRES0 = attributes on:** latch 20 13826, inverse 13915 -> V 7609 -> 13427 = inverter 21 13404, output 13461 -> V 8394 -> 13775 = NAND2 22 13756 (13844 = V 9231 = CoCo 3 mode, by use), output 13809 = NAND3 23 13754 (13843 and 13878 = the two CoCo 1/2 terms), output 13774 -> V 10364 -> 14263 = buffer 24 14242 (type 314, two inverters) -> 14332 -> V 11114 -> 12131 -> V 12047 -> 10300 -> V 12928 -> 9707 -> V 13872. As on the 1986, this one wire is CRES0 for the rate gates and also goes high in the CoCo 1/2 four-colour modes.
            - **Graphics:** latch 21 14114 (FF98 D7), inverse 14194 -> V 7702 -> 13915 = inverter 21 13892, output 13950, bend to 13984 = NAND2 21 13964 (14053 = CoCo 3 mode), output 14019 -> V 7786 -> 14544 = NAND2 21 14522; its other input 14614 = NAND2 21 14638 (14648 = COCO; 14718 taken as A/G, not followed). Output 14579 -> V 8424 -> 13740 = buffer 22 13650 -> 13670 -> V 9224 -> bend at y 13255 -> V 8950 -> metal 2 from y 11660, up beside the font ROM -> V 8943 -> 6287 -> V 9692 -> 5448 -> V 10731 -> 7473 -> V 11471 -> 7159 -> bend x 13078 -> 7263 -> V 13740 -> jog y 8450 -> V 13731 -> 9043 -> V 14886 -> 9251 -> bend x 15707 -> 9180 over 8 -> V 16083 -> 7576 over 9 -> V 17127 -> 7121 over 10 -> bend x 18570 -> 7087 = input of inverter 11 7068 = V 19109 = V 19107.
            - **Text** for the gates of columns 11 and 12 = output 7121 of inverter 11 7068. The driver of V 13930 (text for NAND2 5 7244) is not looked for.
            - **Traps met:** row 7121 is graphics west of x 18570 and text east of it. Row 7193 of 3 7138 bends into 3 7208 and does not reach V 11498. The vias (9695,6286) and (9700,6320) are two wires.
            - **Still open:** in a1 / a2, which pin is HRES1 and which CRES0.
          - **1987 GRAPHICS PIXELS READ: SHIFT REGISTER LOGIC AND COLOUR TERMS, `verilog/gime87_gfx.v`, `check_gfx87.py` (proved equal to the 1986's; a copy with one wrong input fails) (2026-12-24).**
            - **Built differently, same function.** Load: eight 4-to-1 selectors (type 56) as on the 1986. Shift by 1, 2 or 4: six more type 56 selectors with CRES0 and CRES1 as selects, where the 1986 has NOR2s and NANDs; bit 6 = NOR3 6 6722u, bit 7 shifts in ground.
            - **Selects of the load cells:** S1 = shift OR CRES0 = OR2 5 4488 (4540, 4575) -> 4610 -> V 13841 -> 3947 -> V 12212. S2 = shift OR CRES1 = OR2 5 4660 (4715, 4750) -> 4785 -> V 13813 -> 3562 -> V 13077 -> V 12299. shift = V 12816 / 12818, source not followed.
            - **Load cells, output -> flip-flop (type 54):** q0 3 3296 -> 3633 -> 3 4240u; q1 4 3924 -> 4264 -> V 12230 -> 3 5184u; q2 4 3508u -> 3593 -> 4 4346; q3 4 3088 -> 3423 -> V 12355 -> 4925 -> 4 4906 (closed 2026-12-24); q4 6 5776 -> 6109 -> V 14470 -> 6 5358u; q5 5 3542u -> 3629 -> V 13049 -> 5 3962; q6 5 4800u -> 4890 -> V 13045 -> 6599 -> flip-flop column 5 6184-6599 (closed 2026-12-24; NOT 7 3386); q7 6 4380 -> 4712 -> V 14443 -> 6 6196.
            - **Byte wires, named by the pattern only:** d0 V 13900, d1 V 14012, d2 V 13467, d3 V 13926, d4 V 12184, d5 V 12814, d6 V 12002, d7 V 12240.
            - **Shift cells (data +194 = 1 step, +159 = 2, +124 = 4, +55 = ground):** sh0 5 3088u, sh1 6 3506, sh2 6 3960u, sh3 6 3090u, sh4 6 4800, sh5 6 6858u, sh6 6 6722u (6844 = NOT q7, 6809, 6768 -> V 14046 -> 5167).
            - **CRES = 3 gives palette 0 by the die:** the load cells then always take the shift input and the shift cells take the grounded input, so the register fills with zeros. Luc Dion measured palette 0 on both chips and Daniel Spears' 1987 test shows an all black picture there.
            - **Colour terms:** bit 0 = NAND2 1 3614 (graphics 3633; q0 = 3 4144 -> 4227 -> V 11271 -> 3738 over column 2 -> bend at x 10585 -> 3703). E1 = NAND3 + inverter 3 6750-6926 (6845, bend at x 12345 up to 6810 = V 12844 = V 13955 = CRES1; 6810 = graphics; 6775 = V 12321 = CoCo 3 mode) -> 6915. E0 = NAND3 + inverter 2 7346-7522 (7438 -> V 11300 -> 7543 -> V 12071 -> bend at y 7925 -> V 12047 = CRES0; 7473 = graphics; 7508 = CoCo 3 mode) -> 7368 -> V 11297 -> bend at (11500,6620) -> 6600. Bit 1 = OAI21 3 6508: NOT((E0 OR E1) AND q1) (6600, 6635, 6530), two NAND4s on the 1986. Bit 2 = NAND2 3 7314 (7403 = E1, 7333 -> V 12293 -> V 12325 -> 4785 = q2). Bit 3 = NAND2 3 6650 (6739 = E1, 6670 = q3).
            - **cells87.csv is wrong at both enables:** 3 6860 (t365u) and 2 7346 (t365) are only the output halves; the NAND3 halves are missing from the list.
            - **Traps met:** row 6635 east of x 11520 is E1, the piece west of it is E0 and bends up to 6600. Row 4785 west of x 12310 bends down and is not q2.
            - **Still open:** the shift source, the byte wires back to their latches, the clock and clear pins of type 54, the flip-flops of q3 and q6. The terms' outputs (V 10511, V 11469, 7787, 7158) are not followed into the final colour gates.
          - **THE LOAD PULSE FALLS IN THE SAME CRYSTAL CLOCK ON BOTH CHIPS (2026-12-24).** Count the 8 clocks with crystal/8, /4, /2 as bits 2, 1, 0: the pulse is low during **counts 6 and 7** (CORRECTED later the same day, was "count 5"; see "LOAD PULSE AND DOT CLOCK, SOLVED"). Edges only; gate delays are not compared.
            - **1987 clock:** V 20307 feeds both users. (CORRECTED: it is not the output of inverter 12 5744, that is NOT bank select; its source is the crystal's input buffer 11 3378, see "LOAD PULSE AND DOT CLOCK, SOLVED".) (1) 3281 -> clock driver 13 3128, two inverters in a row: 3350 = NOT V 20307 (their link is the metal 1 strip at x 20750), 3141 = V 20307 again -> the divider stages, pins +61 (3141) and +131 (3350). (2) shifts to V 20293 under row 8063 -> 9704 = input of the two-inverter buffer 12 9580-9745: 9669 = NOT V 20307, 9634 = V 20307 -> the ring's flip-flops (type 54), pins +86 (9669) and +156 (9634).
            - **Same edge:** in both cells the third gate of the first n stack is the clock (acid photo: stage 13 5593, contact (20632,5618) from row 5655; type 54 13 11154, contact (20632,11212) from row 11310). Both wires are V 20307 in phase, so both first latches are open while it is high and both outputs change when it falls. Only this gate's place is read, not the whole flip-flop.
            - **1987 ring:** 12 11166 gives NOT crystal/8. First flip-flop 13 11154 repeats it one clock later. Latches 13 10222 and 13 9908 are open on opposite halves, the first while the clock is HIGH, **so they add one whole clock (CORRECTED, was "add no clock")**. 13 9478 repeats it three clocks later. Pulse = NAND(second tap true, first tap inverse), so it is low for the two clocks between the two falls.
            - **1986 ring:** same rule. NAND2 column 2 14904: 14871 = V 23721 = row 14772, the inverse-output end of FF3 (first tap); 14940 = V 23750 = FF0's true output (second tap). All its flip-flops change on the falling edge of CK, the divider's too (`tools/clkring86.py`).
            - So a byte is loaded in the same crystal clock of the count on both chips, in every mode. That closes the open item of the next entry.
            - **Not settled:** the sense of 10576 (flip-flop 11 10072 to the pair 12 11166 / 12 11258). It matters only for starting up, not for the running pulse.
          - **COVERAGE, NOW WITH A KEPT SCRIPT (2026-12-24, corrected the same day): `tools/coverage.py [revision]`.** Cells named as a definite part or cited as a span in NOTES.md and verilog/; one cell per row; memories, font ROM, pads and taps left out. **1986: 57% of 1631 cells, 70% by area. 1987: 45% of 1410, 49% by area.** The same script on commit 85ec440 (the morning's count) gives 49% (64%) and 38% (41%).
            - **Update, same day:** the script now uses a heading that names one chip before years in the text. **1986 57% (70% by area), 1987 49% (53%).** The commit before (a8d4c15) counted the same way: 57% (70%) and 46% (49%).
            - The first version said 38% and 43%. It missed cells written as "column C, part, Y", latches cited by number, and most of the plain 1986 sections.
            - Cells described only as a group ("eight latches") are still not counted, so the figures are more likely low than high.
            - It replaces the 31% and 47% below, whose script was not kept. Do not compare across the two methods.
            - Which chip a row belongs to is decided by the layouts where they allow it (1165 rows of 2072), else by the line or section; 334 rows could not be decided and are left out, so both figures are more likely low than high.
            - Check: 69% of the 1986 spans sit on cell edges of the 1986 map and 2% on the 1987's (shifted copies: 4%). For the 1987 only 20% (shifted: 3%), as its cell map is automatic and its spans in these notes are often rounded; the 1987 figure is the weaker one.
            - It counts what is written down, not what is proved.
          - **COVERAGE RECOUNTED, BOTH CHIPS (2026-12-24).** The old measure (two or more rows of a cell cited) is weak: shifting every cited row by 1700 to 2900 px still gives 28 to 33% on the 1986 against 36% unshifted, and later versions of the count also took in 1987 citations. So the 25% and 39% figures should not be used as a trend. New count, cells named as a definite part (gate, latch, flip-flop ...) in these notes or the Verilog, memories, font ROM, pads and taps left out: **1986 503 of 1630 cells (31%, 41% by area), 1987 666 of 1410 (47%, 49% by area).** With the two-row cells added, an upper bound: 50% and 66%. It is a text search, so tables are partly missed. The 1987 cell map is automatic.
          - **THE 1986'S SECOND SET IS READ: ALL SLOT GATES ARE THE SAME ON BOTH CHIPS (2026-12-24).** `gime_fetch2` in `verilog/gime_fetch.v`; `check_fetch87.py` now proves both sets equal between the chips, in every mode and at every count (a broken copy fails). Photos: `tools/look86.py` and `tools/metalcrop86.py`, plain metal crops of every wire end.
            - **First register, second byte = NAND6 column 1 17137** (-> V 24208 -> 16265):

              | pin | gate | term |
              |---|---|---|
              | 17172 (bend x 23712, 17245) | column 2 NAND6 17240 | graphics, NOT HRES2 (17381, V 22763), NOT HRES1 (17417, V 23530), CK/32 (17346), CK/64 inverse (17310, V 23258), CK/128 inverse (17276, V 23228) |
              | 17208 (V 24120) | column 1 NAND4 17071 | text (17035), NOT HRES2 (17000), CRES0 (16964), CK/32 (16928) |
              | 17243 (V 24282) | column 0 NAND3 15613 | CRES0 (15509, V 24468), HRES2 (15545, V 24618), text (15580, V 24647 = V 24638) |
              | 17279 (V 24306) | column 0 NAND4 17069 | graphics, HRES2, NOT HRES1, NOT CK/32 (the gate of the first set) |
              | 17313 (V 24111) | column 1 NAND3 19095 | graphics (19127, V 23498), HRES2 (19162, V 23413), HRES1 (19198, V 23711) |
              | 17348 (V 24151) | column 1 NAND5 17417 | graphics (17452), NOT HRES2 (17489), HRES1 (17525), CK/32 (17557), CK/64 true (17592, V 23566) |

            - **Third register, second byte = NAND2 column 1 16230** (-> V 24405 -> 15790): 16267 = NAND5 column 1 16335 (text 16369, NOT HRES2 16404, NOT CRES0 16439 = V 23740, CK/64 true 16474, CK/32 16510); 16195 = NAND4 column 2 16090 (NOT CK/32 15952, NOT CRES0 15987 = V 23740, HRES2 16018, text 16055).
            - **Senses:** CK/64 true = 16191 -> V 22730 -> buffer column 3 17101/17170 -> V 22612 -> V 23566; inverse = 16261 -> V 22490 -> buffer column 2 17521/17592 -> V 23258. CK/128 true = 15499 -> V 23204 (first set), inverse = 15568 -> V 23233 -> buffer -> V 23228 (second set). By the flip-flop pin table.
            - **p = NAND3 column 2 13195-13305,** output 13305 over column 1 -> V 24281 -> inverters 15161 and 15475: NOT N1 (13197 -> 13199 -> V 24495 -> 14495), first ring tap (13231, V 23204 = FF3 14697), and 13266 -> V 23352 -> 13442 = inverse output of the latch column 2 13360-13665, the second of the two between FF3 and FF0. The 1987's p has the same three inputs.
            - **Strobe taps, column 1 NAND5 15578:** N1 (15403), FF3 (15438), FF0 (15472), FF2 (15508), FF1 (15543): the 1987's again.
            - **THE 1986'S BYTE SWITCH IS READ (2026-12-24), same select gate as the 1987.** `gime_bytesel` in `verilog/gime_fetch.v`. Eight copies of one cell, a two-way switch with an output inverter: from the end, output +0, third register +35, first register +140, select +175.

              | bit | cell | output | third | first |
              |---|---|---|---|---|
              | 0 | column 5 | 17375 -> V 19561 -> 13024 -> 13014 -> 12940 -> V 17108 | 17409, latch 30 | 17515, latch 3 |
              | 1 | column 4 | 18040 -> V 20775 -> 12562 -> jog x 19240 -> 12485 over 6 and 7 -> V 17297 -> 12099 over 8 -> jog x 15910 -> 12063 -> V 15723 | 18074, latch 33 | 18180, latch 20 |
              | 2 | column 7 | 17825 -> V 17447 | 17859, latch 29 | 17965, latch 19 |
              | 3 | column 6 | 16188 -> V 18860 = V 18870 (one wire across the picture seam) -> 10706 over 7 -> V 17080 -> 10460 over 8 -> V 16525 | 16223, latch 26 | 16325, latch 2 |
              | 4 | column 7 | 17093 -> V 17097 -> 13675 -> 13668 (q3's 2-colour load pin) | 17129 <- V 18203 <- 17862 <- V 19227, latch 28 | 17234 <- V 19230 <- 17341 <- jog <- 17379 <- V 22660, latch 4 |
              | 5 | column 7 | 18033 -> V 17382 -> 13780 -> V 17223 (13704-13793) -> 13710 over 8 -> jog x 15850 -> 13740 -> via x 15721 -> 13637 -> 13629 (q3's 4-colour load pin) | 18069, latch 34 | 18175, latch 12 |
              | 6 | column 6 | 16676 -> V 18209 -> 13330 -> 13318 | 16712, latch 21 | 16816, latch 11 |
              | 7 | column 6 | 16431 -> V 18452 -> 13917 -> V 15533 -> 13591 (q3's 16-colour load pin 13597) | 16467, latch 25 | 16569, latch 10 |

              - **Select = NAND4 column 3 17203:** graphics (17240, V 21345), HRES1 (17275, V 22791), HRES2 (17311), NOT N1 (17346, V 22514 = V 23560). Output 17203 -> V 21873 -> 18216 over column 4 -> bend x 20665 -> 18180 -> V 20481 -> 17550 over column 5 -> V 19524 -> 16850 over column 6 -> V 18577 / 18569. It lands on eight select pins. Low picks the third register, high the first (sense by the t150 rule).
              - So the third register feeds the pixel register only at 128 and 160 bytes per row, in the half with N1 = 0. In every other graphics mode it is the first register alone.
              - **Trap:** V 20481 is two wires end to end, with vias at 17513 and 17548. The upper one (17517, 16187, bend x 19235, 16120, V 18483, 15873) is S, the text foreground pixel, already named in the text colour bit notes below (S reaches bit 3 by this very route).
              - **`check_fetchseq.py` now runs both chips:** in all four graphics widths the 1986 also gets every byte once and in order. A select stuck high fails. A swapped half passes on both chips, so that sense rests on the wires.
              - **The data bit names D0-D7 now have an independent check:** all eight switch outputs reach the wire that the load pattern predicted. (Bits 1, 3 and 5 followed later the same day. The first version of this table had wrong ends for them: row 12557 of column 7, row 13010 and row 13885 are other wires.)
          - **1987 SECOND BYTE FOUND: THE PATH FROM RAM TO THE PIXEL REGISTER CLOSES (2026-12-24).** `verilog/gime87_fetch.v` now has both sets of terms and both clock gates. `check_fetchseq.py` runs them with the load gates clock by clock: in all four graphics widths the pixel register gets every byte once and in order. Copies with a wrong h2, a wrong h1, without g64 or without the second set fail. A copy with the select's half swapped still passes, so that sense rests on the wire alone. ASSUMED in the run: the RAM bus shows a word's first byte at the strobe and its second at p.
            - **Both clock gates are AND-OR-INVERT, NOT(p AND second OR strobe AND first), the 1986's form.** X: 12 9012-9194, pins 9040 p, 9075 second, 9110 strobe, 9180 first, output 9145. W: 11 9850-10050, pins 9878 p, 9913 second, 9948 strobe, 10018 first, output 9983. Acid photo: two pairs of n gates in series, four p gates. The cell list had cut them up; 12 9128 and 11 9976 are only their last parts.
            - **Strobe:** NAND5 12 9942 = crystal/16 (9948) and the ring's four taps: 9984 (V 20474, 13 11572), 10018 (13 9380), 10053 (row 10088 west, V 19340, 12 10630), 10088 (row 9984 west, V 19310, 11 10492), all true outputs. With NOT crystal/8 delayed by 1 to 4 clocks, all four are high for one clock. **CORRECTED: count 5, clock 13 of 16** (was "count 4, clock 12"; "LOAD PULSE AND DOT CLOCK, SOLVED"). Inverters 13 9268 (-> 9320 -> V 20449 -> 9110) and 12 10142 (-> 10193 -> V 18996 -> 9948).
            - **p:** NAND3 13 9130 = first tap (9215), latch 13 9908 inverse (9180, V 21050), NOT crystal/16 (9250, V 20966): clock 1 of the next 16, 4 clocks after the strobe. Inverters 13 9058 (-> bend x 20530 -> 9040) and 13 8990 (-> 9041 -> V 20568 -> 9600 -> V 18993 -> 9878).
            - **X, second set = NAND6 12 9338** (output 9355 -> V 19492 -> 9075):

              | pin | gate | term |
              |---|---|---|
              | 9390 (V 18992) | NAND6 11 9014 | graphics, NOT HRES2, NOT HRES1, h0, NOT h1, NOT h2 (V 18249 -> V 18293 -> 11 3088) |
              | 9565 (V 20401) | NAND5 13 8048 | graphics, NOT HRES2, HRES1, h0 (8098 -> bend -> 8063), h1 (V 20594) |
              | 9495 | NAND4 12 9756 | graphics, HRES2, NOT HRES1, NOT h0 (the gate of the first set) |
              | 9530 (V 20427) | NAND3 13 8258 | graphics, HRES2, HRES1 |
              | 9425 (V 19518) | NAND4 12 8848 | text, NOT HRES2, CRES0, h0 |
              | 9460 (V 19572) | NAND3 12 8664 | text, HRES2, CRES0 |

            - **W, second set = NAND2 13 8896** (output 8936 -> V 20250 -> 10507 -> V 19368 -> 9913): 8901 = NAND5 13 8686 (text, NOT HRES2, NOT CRES0, h0, h1); 8971 = NAND4 11 9548 (text, HRES2, NOT CRES0, NOT h0; output 9704 -> V 19021 -> 10542 -> V 20332).
            - **What it means, by the terms:** in the 160 byte mode W takes the first byte and X the second. In the three slower modes X takes both, one after the other. In coloured text W takes the first byte (the character) and X the second (the attribute). In plain text W takes both.
            - **NOT CRES0 route:** 9320 over 10 -> up at x 18135 -> 9283 -> up at x 18355 -> 9250 -> via -> V 18423 (also 9599) -> 8446 over 11 -> V 19519 -> 8098 over 12 -> V 20369 -> V 20345 -> 8622 -> down in metal 2 at x 20345 -> 8761. So **pin 8447 of NAND3 11 8432 is NOT CRES0, not hue 0,** and 11 8432 (text, HRES2, NOT CRES0) and 13 8500 (text, NOT HRES2, NOT CRES0) are text gates. The "Hue 0" line of the composite entry is corrected.
            - **1986:** its second set is read since and is the same, entry above.
            - Text timing after the latches is not run here.
          - **1987 FETCH SLOTS: THE SAME EIGHT TERMS AS THE 1986 (2026-12-24).** `verilog/gime87_fetch.v`, proved equal to `gime_fetch.v` by `check_fetch87.py` (a broken copy fails). This settles both conflicts of the next entry. They came from false joins of the tracer, each a row taken to run on across a column where it ends in its own via, and from one missed inversion.
            - **A latch is OPEN when its clock wire is LOW (acid photo).** Latch 4 6476u: the data path's n gate is on the wire of contact (12512,6733), its p gate on that of (12400,6708). The buffer 4 6804 is two inverters in a row, input 6844; its first output drives the n gate, its second the p gate. So the latch follows the data at input 0 and holds at 1. Buffer 2 3418 looks the same. It fits the register strobes, which are low while written.
            - **The missed inversion:** 12 9128 (X) and 11 9976 (W) invert (CORRECTED: they are the last parts of two AND-OR-INVERT gates, entry above), the drivers 5 6934 and 5 7780 are two in a row. So a clock wire is low exactly while one of its terms fires.
            - **V 19050 = NOT HRES2, followed:** 8657 -> bend down at x 14655 -> bend at y 8798 -> over 6 -> V 13988.
            - **X's third term is g64, not a ring strobe.** Pin 9284 of 12 9198 goes down V 19601 to 9774 = output of NAND4 12 9756: 9809 graphics (V 19106), 9844 HRES2 (V 20131), 9879 NOT HRES1 (V 19156), 9914 NOT h0 (row 9564). The strobe 10123 of 12 9942 leaves on V 19996 -> 9285 east (13 9268) and does not meet this pin (it reaches the clock gate another way, entry above).
            - **W's fifth term is t32, not h0.** 10057 -> V 15373 -> 9635 over 8 -> **via (16590,9635)** -> V 16601 -> 9984 (passes over the flip-flop 9 9914) -> V 17118 -> 9425 = output of NAND5 10 9234: 9250 NOT h0, 9285 NOT h1 (V 18112, V 18945), 9320 NOT CRES0 (V 14581), 9355 NOT HRES2, 9390 text (V 18453, V 19185). The switch pin 9635 of 9 9572 is another wire, h0.
            - **The switch's select is a gate, not HRES2.** 7507 over 6 and 7 -> via (15645,7502) -> V 15649 -> 7646 over 8 -> bend up at x 16500 -> 7610 = output of **NAND4 9 7454**: 7470 = NOT crystal/16 (V 17246, 8203), 7505 = HRES2 (V 16566), 7541 = HRES1 (V 15705 -> 7611 over 7 -> V 13822), 7576 = graphics (V 16083 -> 9180 over 8 -> bend -> 9251 -> V 14886 -> 9042 -> V 13731). So latch W feeds the pixel register only in graphics with HRES2 = HRES1 = 1 (160 bytes per line), in one half of each 16 clocks; latch X at all other times. The passes over column 8 (7646) and over the flip-flop (9984) are read from the rows' edges and the names they join, not seen inside the cells.
            - **Row 6946 is two wires:** the west part, V 17443 to the via (18452,6946) and V 18463, is HRES1; NOT crystal/16 starts at the via (18490,6946). So pin 7366 of 11 7290 is HRES1.
            - **SOLVED for the 1987, entry above. The old text:** a slot brings two bytes. In the 160 byte mode the other half selects X, but no term read so far opens X in that mode, and in the slow modes the first byte's way is not clear either. The 1986 has a second set of slot gates that was not read (NAND6 column 1 17137, NAND2 column 1 16230), so the two chips are compared on the first set only. Next: where the 1987 strobe 10123 goes, and that second set.
          - **1987 SCREEN BYTE WIRES FOLLOWED BACK TO THE RAM DATA LATCHES (2026-12-24). Structure read; its clock terms, select and conflicts are CORRECTED in the entry above.**
            - **Each bit of the pixel register's byte comes from a two-way switch (type 162) with two latches behind it.** Both latches of a bit share one data wire. d0-d7 are therefore one byte with one select and two clocks, no longer named by the pattern alone. Bit 2 is followed to the pad (RAMD2 -> V 20074 -> ... -> 10056 -> V 12757 -> 9567 and 9986); the other seven data wires are not followed to their pads.

              | Bit | Switch | Latch on clock X (pin +45) | Latch on clock W (pin +150) | Shared data wire |
              |---|---|---|---|---|
              | d0 | 3 4880 | 2 4556u | 2 5080 | V 11270 (4855, 5100) |
              | d1 | 3 6938 | 4 8606u | 4 8188u | V 12903 (8484, 8902) |
              | d2 | 5 7372u | 4 9278 | 4 9698 | V 12757 (9567, 9986) |
              | d3 | 3 6102 | 4 6058u | 4 7350u | V 12815 (6354, 7647) |
              | d4 | 2 3936 | 2 3100 | 2 4240 | V 11529 (3388, 4261) |
              | d5 | 3 3098 | 2 3508u | 3 3728 | V 11412 (3807, 4017) |
              | d6 | 3 4648u | 4 6476u | 4 6940 | V 12733 (6773, 7228) |
              | d7 | 4 5438 | 4 7770u | 4 5638u | V 12929 (5936, 8065) |

              Pin 6147 of d3's switch: its row bends up at x 12350 to 6077 = Q of 4 6058u (photo). The tracer had missed the bend.
            - **(WRONG, the select is NAND4 9 7454, see the entry above.)** **Select = HRES2 (FF99 D4):** V 11497 / 11498 / 12901 -> 7612 -> bend at x 13070 -> 7577 = switch 5 7372u -> via (14040,7570) -> V 14048 -> bend -> 7507 over 6 and 7 -> V 16566 -> 9111 -> V 15711 -> 9286 -> V 14638 = HRES2. **False join:** row 6981 over column 11. The left part ends at via (18515,6981) = V 18522 = HRES2, the right part is V 19221 = h0.
            - **(Terms 9287 and 10057 below are WRONG and the sense lacks one inverter, see the entry above.)** **Clock X** = V 12960 / V 12982 / V 11299 = output 6949 of the double inverter 5 6934-7100, input 7087 -> V 13607 -> V 13617 -> 9287 -> V 14446 -> 8204 -> V 15572 -> 8448 -> bend -> 8482 -> V 17046 -> 9600 -> V 17918 -> 10054 -> V 19278 -> 9145 = inverter 12 9128 <- 9216 = **NAND3 12 9198**. So X = NOT(9252 AND 9287 AND 9322) = OR of three terms:
              - 9287 = NAND5 12 9942: three pins read as start-up ring taps (9984, 10019, 10088), 9948 = V 19078 = crystal/16 by its older name; 10055 not followed. By its shape the strobe that comes once per 16 crystal clocks, like the 1986's NAND5 15578.
              - 9252 = NAND5 11 8570: graphics (8726), NOT HRES2 (8690, by use), HRES1 (8655 = V 18998), NOT h1 (8586), NOT h0 (8620).
              - 9322 = NAND6 11 8770: graphics (8795), NOT HRES1 (8831), NOT HRES2 (8865, by use), NOT h0 (8901), NOT h1 (8936), h2 (8970 = V 17506).
            - **Clock W** = V 12187 / V 12203 / V 11412 = output 7785 of the double inverter 5 7780-7940, input 7926 -> V 13664 -> 8484 -> V 14887 -> 8867 -> V 15389 -> 9496 -> V 16142 -> 9950 -> V 17260 -> 9774 -> V 18508 -> 9983 = inverter 11 9976 <- 10018 -> V 18308 -> 11309 -> V 17173 -> 10193 -> bend x 15680 -> 10230 = **NAND5 7 10048**. (Row 7717 of clock W bends down to 7785; it is not the pin 7717 of 5 7592.) Its inputs:
              - 10057 <- V 15373 <- 9635 -> bend x 17365 -> 9704 -> V 18137 -> 7784 = **h0** (V 19338). The same wire is an input of the CPU speed switch 9 9572.
              - 10090 = NAND4 6 9966: text, CRES0, NOT HRES2, NOT h0.
              - 10125 = NAND4 6 10142: text, NOT CRES0, HRES2, NOT h0.
              - 10195 = NAND3 6 10318: text, CRES0, HRES2. 10160 = NAND3 6 10458: graphics, HRES2, HRES1.
            - **Wire NOT h0** (V 14416, V 18194): 9250 / 8274 / 8099 / V 17273 <- 9635 (right of column 10) = buffer 10 9548 (two inverters, seen in the acid photo) <- 9565 <- V 17944 -> jog y 7850 -> V 17932 -> step LEFT hidden under row 6806 (acid photo) -> V 17957 -> 5201 -> bend x 19605 -> 5653 = one output of the pair 12 5630 beside the h0 stage; the other output, 5690, is V 19338 = h0.
            - **Same as the 1986:** a strobe from the ring, window gates per mode out of HRES, CRES0 and the divider, two registers.
            - **CONFLICT 1 (SOLVED, entry above):** as read, W = NOT h0 OR terms, and two of the terms contain NOT h0 themselves, so they add nothing. Either one sense is wrong or the terms are really idle. Both outputs of 12 5630 and the buffer 10 9548 were looked at; the pins of 7 10048 too.
            - **Sense of type 162, read from the transistors of 3 6102 (acid photo):** one series pair has the select and pin +45 as gates, the other NOT select and pin +150; an inverter follows. So **pin +45 passes at select 1, pin +150 at 0**, the 1986 rule. The byte is latch X at select 1 and latch W at select 0.
            - **CONFLICT 2 (SOLVED, entry above):** two of X's three terms hold NOT HRES2 (named by use), so they act only while X is not selected; W's two always-on terms hold HRES2, the same way round. Possible ways out, none checked: a clock line at 1 HOLDS its latch instead of opening it, or V 19050 is not NOT HRES2.
            - **So not yet answered:** whether the 1987 takes its video data in the same clock as the 1986. Next: which level opens a latch (type 85, with the two-stage buffer 340 before it), then V 19050 to its source.
          - **1987 LOAD SIGNAL READ: SAME GATES AS THE 1986, AND THE SAME PLACE IN THE COUNT (2026-12-24).** `verilog/gime87_load.v`, proved equal to `gime_load.v` by `check_load87.py`.
            - **Route, back from the pixel register:** shift = V 12816 -> hidden step under row 6845 -> V 12844 -> step at y 7680 -> V 12821 -> 8101 over 4 -> V 12160 -> 8275 = output of inverter 3 8256; input 8310 = **LOAD** -> V 12128 -> 9917 over 4 -> V 12985 -> 9811 over 5 -> bend x 14040 -> 9776 over 6 -> V 14595 -> 9985 -> bend x 14870 -> 9950 over 7 -> bend x 15515 -> 10090 over 8 -> bend x 16505 -> 10160 over 9 -> V 17088 -> 11135 over 10 -> bend x 18570 -> **11099** over the tap 11 11082 -> V 19432 -> 10788 = output of the large inverter 12 10780. Its input 10926 <- 11031 = NOR2 12 10944 = NOR(10995 = pulse, 10961 = NOT enable).
            - **NOT enable:** 10961 -> V 20157 -> jogs at y 8840 and 8620 -> 7889 -> bend x 20580 -> 7924 = NOR2 13 7838. Behind it two NAND3 (12 7350, 13 7524) and six gates:

              | Gate | Inputs | Loads |
              |---|---|---|
              | NAND6 11 6814 | gfx, NOT HRES1, NOT HRES2, NOT crystal/16, h0, NOT h1 | every 64 clocks |
              | NAND5 12 7862 | gfx, NOT HRES2, HRES1, NOT crystal/16, h0 | 32 |
              | NAND4 12 7698 | text, NOT HRES2, NOT crystal/16, h0 | 32 |
              | NAND4 13 7208 | gfx, HRES2, NOT HRES1, NOT crystal/16 | 16 |
              | NAND3 13 7674 | text, HRES2, NOT crystal/16 | 16 |
              | NAND3 13 7384 | gfx, HRES2, HRES1 | 8 |

            - **Names:** NOT crystal/16 (row 6946), h0 (row 7854) and NOT h1 (row 7016) were known before from other entries. The HRES wires here (V 20137, V 20480, V 19024, V 20190, V 19164) are named by use: only this naming gives six sensible gates. They are not followed to the latches.
            - **The 1986's open sense of CK/64 is settled:** column 2 buffer 17521 takes V 22490 = row 16261, the inverse output by the flip-flop pin table (clear 280 below it, Q 72 below it). So both chips load a 16 or 20 byte row at crystal/16 = 0, h0 = 1, h1 = 0, once in 64 clocks.
            - **Pulse:** NAND2 12 11048 (11065 = second stage's data, 11134 = NOT first stage) of the start-up ring: flip-flop 13 11154 -> latches 13 10222, 13 9908 -> flip-flops 13 9478, 12 10212, 11 10072 -> back to the pair 12 11166 / 12 11258 with crystal/8. The 1986 also uses a NAND2 of two ring taps, but the ring's parts differ.
            - **(CLOSED, see the entry above: the same clock on both.)** Was open: in which of the 8 clocks the pulse falls.
            - **Traps met:** row 11135 east of x 18590 is another wire (pin of 11 11118). Row 7784 is two wires: west of x 19330 it is V 19338 (h0 to its buffer), east it bends down at x 19362 to a via at (19362,7819) = V 19024. The output 8515 of NAND6 12 8278 bends into the next cell, 8551; it is not one of the six gates.
          - **Delay line, where it stood (SOLVED above):** its input is NOT(clear OR likely test). With the clear line a plain reset again, eight delayed copies picked by the count still have no known purpose. OPEN. What drives V 16968 is the next step there. No sign that it clears the horizontal counter in mid line, so nothing new for the missing sync count.
          - **FALSE JOIN in the net data, n81042:** at (18818, 16870-16918) the column 33 row 16912 steps UP to column 34 row 16878 (n87889). It does not meet the via (18850, 16912), which joins column 34 row 16912 to V 18850. In the same way the left row 16878 steps up to 16840. V 18850 is an OUTPUT wire: strong buffer in column 34 -> V 18850 -> row 21715 -> row 21745 -> x 12180 -> two gates of the pad driver at x 10900.
          - **Selects are shared by both copies.** Followed on the photo: s0 = 8344 -> 9 7819 -> V 17302 -> row 7156 over column 10 -> V 18202 going up. s1 = 7542 -> 9 7646 -> V 17355 -> row 7190 -> V 17907 -> row 6807, to the right. s2 = 7471 -> row 8447 over column 9 -> V 17128, 17150 -> row 9040 over column 10 -> V 18275. Sources not reached. The net data joins s0, s2 and h1 into one wire (n71311); that join is FALSE, on the photo they are three wires.
          - Outputs: copy 1 -> 8 7890 -> column 9 7995, an input of the two-way switch 9 7848. Copy 2 (row 7297) not traced. Copy 2 seems to have nothing on its 4th and 8th data input (net data only).
          - **Meaning SOLVED: hue. See "THE 1987 COMPOSITE IS READ".**
        - The start goes through THREE clocked cells before the latch: NAND2 8 6824 -> 8 4818 (type 54, data 5238) -> 8 3664 (type 40, data 4085, out 3668) -> 7 3386 (type 54, data 3385) -> inverter 7 3804 -> row 3877 -> latch 8 4172. The first two take the clock n74693, the third the strobe itself. The 1986 has two. The end is direct in both.
      - **PATTERN, 1987 against 1986:** all gates early in the line have the same number on both chips (8, 10, 15, 19), all late ones are one higher here (94, 102, 110, 114 against 93, 101, 109, 112). The late ones are the gates that take h1 and no h0. If that one wire (row 7749 / 7401, n77109) were h0, they would read 93, 101, 109, 113, the 1986 numbers, and Luc's sync width would fit; but the burst would then open at 9. **(The end gates' wire is h0 after all; what was checked here is row 7749 = h1, which is right but is not the end gates' wire. See "THE 1987 LINE ENDS AT 113".)** **CHECKED IN THE PHOTO: IT IS h1.** (20595, 4050) via; (20582, 10856) via; row 10856 passes over column 12 (the buffer there, 10780-10940, has its output on row 10788, a separate net); row 11239; via (18474, 11240); two parallel wires jog side by side at y 7993 and 8028 and keep their order; via (18492, 7750); row 7749 over column 10; via (17178, 7750). So 114, 110, 102, 94 and the burst's 10 stand, and the sync count stays unexplained.
      - **A measurement that would tell:** the gap from sync end to burst start. 1986: 2 counts = 1.12 us. 1987: 2 counts if everything early in the line is late together, 1 count (0.56 us) if only the sync end is late.
      - **Pins:** type 340 is an inverter with its input on the middle row (+36 upside down, +40 to +48 upright): up to six copies share one wire there. Type 80's data pin is on its first row (+0 to +3).
    - **A SECOND RIPPLE COUNTER next to E's flip-flop: four stages found, more bits before them likely. (Now settled, see the bullet above.)** Order from the clocks, joints looked at in the photo: column 10 6718 -> column 8 6004 -> column 7 5166 -> column 10 6212 (last; its inverse clocks nothing). Each has its data input on its own inverse.
      - NOT(first) row 6946 of column 9 -> via (16567, 6946) -> V 16567 -> row 6460 = clock of 8 6004 (also row 6283 of column 9). NOT(second) row 5656 -> corner x 15424 -> row 5623 = clock of 7 5166. NOT(third) row 5691 -> V 16576 -> row 6004 over the NAND8 -> V 17445 -> row 6668 = clock of 10 6212.
      - One clear for all four (column 10 rows 7017 and 6422, column 8 6215, column 7 5377), driven by the AND2 column 10 5396, output row 5515. One of its inputs (row 5411) is a wire with many latch clears, by use the chip's reset; the other (row 5480) goes to column 11 5237. So the counter clears itself at some end count, like the 1986 horizontal counter.
      - Decodes: NAND8s column 9 5846, 6158, 6546 (upside down), 6856. Output = end row with the metal strap, the 1986 rule, checked on the mean of 22 copies in metal. 5846 takes last, second and NOT third (64 + 16, not 32); 6158 takes last, NOT second, NOT first. That fits 93 and 101, the 1986 window ends. (Low bits since found, see above.)
      - The first stage's clock (row 6771) goes to at least a dozen decode gates in columns 9 to 13 as well, as a counter bit of its own would. Likely driver: the inverter column 11 3088, input row 3106 <- column 12 3699, not proved.
      - NOT(first), row 7121, jogs up at x 18620 into the inverter column 11 7068 (photo), so rows 7087 and 7121 of that inverter are NOT first and first. The wide gates in columns 11 to 13 use them.
    - Columns 31 to 33: E only passes over (mean pictures of types 85 and 90, 126 and 128 copies in metal, show no pin at its rows).
    - Row 17402 is an input of column 34 17246 (type 126, a two-way switch). Its other input, row 17297, is the RAM selectors' phase wire V 18568. Its select (row 17437) is shared with other switches in columns 34 and 35: looks like test-mode output selection, not proved.
    - The switches' polarity is not read.
    - **Switch pins (types 150, 162, 126; the same circuit as 1986), from the select end:** select +0 (rows 18311, 18241, 18031, 19255), one input +35, the other +140, output +175. From the mean of 43 copies in metal. (An earlier version put the sum at about +105: wrong place; the sum's pin is +35 by the 1986 map.)
  - **The other inputs come from flip-flops, not from the adder:**
    - A5: row 18173 -> V 14053 (one wire; the tracer cuts it at 17877) -> 16601 over column 26 -> metal-2 corner at x 12435 to row 16566 -> V 10898 -> row 16322 -> 17405 -> 17440 -> 17162 -> corner at x 7645 to row 17128 -> 15976 -> **column 18 16180**, output.
    - **(A6's route here is WRONG after 16566, and A8's after V 15682: see "1987: A6 AND A8 IN BLANKING ARE READ". A6 = b2, A8 = b0.)**
    - A6: row 19114 -> V 13149 -> 16566 over column 26 -> V 12468 / 12433 -> 14577 -> the inverter column 26 14520 -> row 14575 -> V 13123 -> 14996 -> corner at x 14197 to row 15030 -> **column 28 14470**, its inverse output. So A6 gets that flip-flop's Q. It is NOT a stage of the chain below: its data input (row 14543) is not its own inverse, and its clock (row 14507) comes from the clock buffer column 27 13686.
    - A7: row 18102 -> V 15634 -> 19603 -> 18695 -> 18730 -> 17266 -> 16391 -> 15974 -> 16044 -> 15935 -> 15557 -> 14930 -> **column 18 14924**, output.
    - A8: row 17891 -> V 15918 -> row 17963 -> V 15682 / 15714 -> via (15715, 18415) -> row 18415, the wire that also enters the AND2 column 30 18538. Not followed to its flip-flop.
    - **A5's and A7's flip-flops are stages 2 and 4 of a FOUR-STAGE RIPPLE COUNTER:** column 16 15986 -> column 18 16180 -> 15552 -> 14924. Each stage has its data input on its own inverse and is clocked by the inverse of the stage before. One clear for the last three (row 15139). No clock was found on the last inverse (row 14860). Stage 1's clock: row 16047 <- inverter column 16 14520.
      - **Pins (1987, types 40, 19 and 26 alike), from the inverse output:** Q +68, clear +280, D +489, clock +525. The same spacing as in 1986 (72, 280, 490, 524). For type 40 the inverse output lies 64 to 82 px outside the cell, in the inverter (type 328) beside it. Tool: tools/rip87.py.
      - Stage 3 (15552) IS the source of A6 (corrected 2026-12-24).
    - **THEY ARE THE LOW FOUR BITS OF THE LINE COUNTER, b0 to b3 (confirmed by its decodes).** So A5's other input is line bit 1 and A7's is line bit 3.
      - Wires (vertical ones between columns 18 and 19 separated on the photo; the tracer has them as one net): NOT b0 = row 16640 -> corner x 6210 -> row 16535 -> column 22 15653 -> 15660; NOT b1 = row 16708 -> corner x 6965 -> row 16674 -> 16499 -> 17091 -> 17056; NOT b2 = V 5885 (15488 to 16255) -> row 16256 -> 17163 -> 16706 -> 16677; b1, b3 as above.
      - Column 24 NAND4s (output row 16601 for the first, 16250 for the second; corrected, the values do not change): 16582 = NOT b0, NOT b1, NOT b2, b3 = **8**. 16232 = NOT b0, b1, b3 and row 16357 = **14** if that row is b2 (by elimination). 17034 = NOT b1, NOT b2, b3 and a NOR2 output (row 17057). 1986 decodes 8, 9 and 14 too.
    - **HIGH HALF, a0 to a4 (same method):** a0 column 19 16180 (Q 16187 -> 15591 -> 15907 = row 16743 of column 22); a1 column 22, inverse 15240 = 15731 (n57586 and n57620, one wire by the pin rule); a2 column 23, inverse 14753, clock 15276 = NOT a1; a3 = the wire 15799 (n56550), flip-flop not found; a4 column 21, inverse 16325, clock 15799.
      - Column 22 gates: 16152 = NOT a0, NOT a1, NOT a2, NOT a3, a4 = **16**; 16616 = a0, row 16812, NOT a2, NOT a3, NOT a4 = **3** if row 16812 is a1; 14870 = NOT a0, NOT a1, NOT a3 and row 14928 = **4** if that is a2. 1986 decodes 3, 4 and 16 too.
    - **THE LINES-PER-FIELD DECODER IS COLUMN 20 15676, and setting 10 is NOT CONNECTED on the 1987 either.** Rows are the 1986 ones turned round: y87 = 29726 - y86, seven of them within 6 px. The two "10" outputs (1986 rows 13298 and 13856 -> 16428 and 15870) are capped at both ends in the photo, as in 1986. **CONFIRMED on both chips by Luc Dion** (reported 2026-12-22; Luc filmed it on 8 November, before this was read on the die): the 1986 and the 1987 behave the same. Picture or border stays latched, depending on when FF99 is written, the vertical border interrupt never comes, and the video address is never reloaded, so it runs on through all of RAM. That fits the 1986 circuit, where one wire is border switch, border interrupt and start address load: a frozen latch gives no new edge and, if frozen in the picture, no load. On the 1987 the behavior is measured; the gates around the decoder are still not read. (Rows 16534 and 16674 only pass over this cell: NOT b0 and NOT b1.)
    - Not placed: column 25 15220 (toggle, inverse 15804); column 19 14084, which clocks column 18 13458.
  - **MEANING OPEN.** With E off, A3 and A4 of the row start are held at 0 and A5-A8 come from flip-flops. A1-A8 is the row address of the memory chips, so memory refresh is a fair guess. But a plain refresh count would use neighbouring bits, and here A5 and A7 are bits 1 and 3 and A6 is a separate flip-flop. So this is weaker than first written. Needed: E's driver, and the data inputs of column 28 14470 and of A8's source. **(2026-12-24: the 1986 does the same, all four bits read: b1, b2, b3, b0 on A5-A8. It is refresh. See "1986: A5-A8 OF THE VIDEO ADDRESS ARE READ". The 1987 is read too: b2 on A6, b0 on A8, see "1987: A6 AND A8 IN BLANKING ARE READ".)**
  - **FALSE JOINS in nets87j here:** (15884 / 15918, 17892) are two wires; V 18568 (row 17297, row 19111, the second select of the RAM selectors) is not V 18627 (rows 17960, 17402).
  - **NAND4 (types 207, 204, 217): output at +155 from the cell's start, at the end with ONE contact on the series strip; inputs +17, +51, +86, +121.** Upside down, count from the other end. This corrects an earlier line that had it the wrong way round. Same rule as in 1986. Evidence: with 435 joins across cells, no wire gets two outputs this way, and 13 did the old way; the transistor photo agrees; and b3 is then one wire through both column 24 gates.
    - By the same count, not by transistors: NAND5 type 161 output +155, type 157 +190, NAND3 type 253 +17. Others open. NAND8 type 88 stays at +17.
  - **Wires cut by dirt: 216 joined again** (maps/heal87.csv). tools/heal87.py finds facing wire ends; those in the open channels (275) were each looked at in the photo.
  - tools/cross87.py joins the two ends of a row over a gate, one from each side (a row holds at most one pin); tools/gates87.py then lists the NAND gates of some columns with input names; tools/orient87.py checks which way up each gate is; tools/tips87.py shows where a wire was lost.
- **THE COUNTER FLIP-FLOP: 35 copies, in three groups of 12, 7 and 16** (tools/meancell87.py from column 29 15172: 35 copies match 0.68 or better, the next 0.50). A 795 px cell, clock inverter included, not in the 1986 set. Columns 14-17: 12. Columns 23-25: 7. Columns 26-37: 16. The 1986 chip's loadable counters have 12 (timer), 7 (FF9F) and 16 (start address A3-A18) stages. INFERRED from the numbers and from the places (the adder's operand A wires leave toward columns 23-25, B toward the right), not from register addresses. (The 12 are the timer, READ since by data, load and event wires.)
  - Links (called ripple at first; for the 7-stage group they are carries, see "1987: THE CLOCK OF THE FF9F COUNTER IS READ"): the -2 end of one goes to the +104 pin of the next: 14 14159 -> 15 13356 -> 15 15101 -> 15 15973 -> 14 17092; 15 14229 -> 14 15276; 24 20199 -> 25 20095 -> 25 18941 -> 23 18452; 23 20164 -> 24 18802; 30 15660 -> 29 15172 -> 28 15102.
  - Pin rows by statistics (tools/pins87.py 700): +35, +70, +489, +524 are only passed over. Others not named yet.
  - So the 1987 row step logic should sit around the first six of the 16.
- **START ADDRESS BITS A3-A6 PLACED (2026-12-22, night).** Adder operand B followed all the way back to a counter flip-flop, for four bits:
  - A3 = column 33 17721, through an AND2 (column 29 20668; output 20685, bit 20720, enable 20792).
  - A4 = column 35 16009, through an AND2 (column 29 20842; bit 20895, enable 20965). Same enable, V 15590.
  - A5 = column 35 16883 (mirrored), direct. A6 = column 37 17931, direct.
  - **All four leave the flip-flop at +763, so +763 is the output Q.** (I had taken it for the clock. The guess that +308 is Q, from the wire at column 33 18901, was wrong too: that wire is A5 passing over.)
  - The traces of A4, A5 and A6 use automatic joins; the doubtful joints were looked at in the metal photo and are real: (20187, 18797), (20181, 17855), (20186, 18588-18656), (19387-19405, 17366).
- **A7 = column 33 18593, A8 = column 34 17791.** A7 by its use: column 35 18702 is a NAND5 of one select, A4, A5, A6 and this output, the 1986 term m16 a4 a5 a6 a7, and the same select meets A4 alone at column 35 19270 (m16 a4). A8 is what is left over, INFERRED.
  - Not explained: A7's adder input (column 28 19009) = inverter column 29 19050 <- NAND2 column 31 18608 (in 18657, 18693). 18693 = V 17230 upper -> V 17205 -> 18799 / 18415, NOT row 19601: at (17230, 18700) four wires each shift one track, and jogs87.py pairs them wrongly.
- **1987 ROW STEP LOGIC READ: columns 35-37, `verilog/gime87_vrow.v`, `check_vrow87.py` (proved over every state and row length).**
  - **The same terms as the 1986, one gate different.** Selects: m16 = V 20105 (row 18761) and row 17577 of column 37; m32 = row 18380; m64 = rows 19532, 16634, 17933; m128 = row 18555; x5 = V 19563 and V 20971; NOT x5 = inverter column 35 19838. Named by the arithmetic, drivers not traced. Inverses: A3 column 33 18422 (out 18448), A4 column 35 16710 (out 16738), A5 column 35 16880 (out 16948), A6 column 37 18632.
  - A8 = NAND8 column 35 18152, all eight inputs: 18204 x5 m64 a4 a5 a7; 18238 x5 m128 a5 a6; 18274 x5 m128 a7; 18309 nx m128 a7; 18349 m64 a6 a7; 18378 the m32 term; 18414 m16 a4 a5 a6 a7; 18448 NOT HVEN. Full, as on the 1986.
  - **THE 40-BYTE FIX: column 36 18156, an OAI21** (acid photo: two inputs in parallel, in series with the third). Inputs 18169 = NOT A3, 18204 = NOT A4, 18273 = NOT A5; output 18239 = **a5 OR (a3 AND a4)**. The output runs right to x 20975, turns down in the same metal to row 18413 and enters the NAND4 column 36 18294 (with m32, a6, a7), where the 1986 has plain a5. All joints looked at.
  - It agrees with Luc's measurement that the 1987 has no 40-byte fault.
  - **PREDICTION, a new fault: 32-byte rows on the 1987.** The gate has no x5 input, and m32 is not gated by x5 (the same wire meets NOT x5 at column 36 18852). So in 32-byte rows a3 AND a4 also carry, from a[7:3] = 11011 only: that row is followed by a step of 32 + 256. Address bits 3 and 4 only stay set there if the screen starts 24 bytes past a multiple of 32 (FF9E low two bits both 1), which is why nobody need have met it. Test: `hwtest/ROW32.BAS`, 8th row D = fine, G = one carry too many. The 1986 should show D.
    - **CONFIRMED on real chips by Luc Dion (2026-12-22).** First letters of the 24 rows: 1986 AABBBCCDDDEEFFFGGHHHIIJJ, 1987 AABBBCCGGHHHIIJMNNNOOPPT. Both strings come out of the model exactly (start 24, step 32, plus 256 after a row with a[7:3] = 11011; letter = address / 80): jumps into rows 8, 16 and 24 on the 1987 only. With the start at 0 both chips are normal, also as the gates say.
  - Not followed to a gate: x5 m64 for A4. m32 a5 for A6 is very likely column 36 17106 (a5 at 17123, output 17157 into the NAND6 17236), its other input 17193 not followed. Row clocks not read on this chip.
  - Traps met: rows can turn a corner and run vertically in their own metal layer (x 20186, 20240, 20465, 20975), which nets87.py does not follow; the via rule joined two wires at (20404, 19600).
- **Traps:** weak matches (below about 0.6) in maps/cells87.csv are wrong in places: "type 313" at column 28 19594 and column 27 19260 are three bare supply strips each. Rows over such strips are one wire (tools/jogs87.py now joins them, and wires that shift by one track, which nets87.py missed). Later the script also got shifts of up to four tracks and wires that run straight on through a via: now 1450 shifts, 1081 vias, 344 strips. **The via rule is a lead, not a proof:** with the via positions moved off the wires it still accepts 208-432 pairs against 1410. Look at a joint before relying on it.
- **The 630 px block is a FULL ADDER, and it is the VIDEO ADDRESS adder, not the row step adder** (2026-12-22). One single cell (column 28 18912) and two double cells (28 19681, 29 19401), about 1240 px tall: five bits found. (CORRECTED: the second half is NOT a plain mirror image. The gates stand in the same order, mirrored about row +1240, but the carry stage in the middle, where the two bits meet, is laid out differently: match 0.54 on the first bit's carry stage, 0.62 on the second's, against 0.73 to 0.87 for the rest. The transistors were read on the single cell; the carry stage of the double cell is not read.)
  - Read on the photo averaged over the copies (tools/meancell87.py): 19 N and 19 P transistors, all paired into gates. NAND, NOR, INV of a and b; NAND = XNOR; INV; then NAND + OAI21 + INV = sum; AOI-type gate + INV = carry. The short metal links are inferred (`verilog/gime87_adder.v`, `check_adder87.py`).
  - **Nine four-way selectors** (1986 type 56) stand in columns 26 (3), 27 (2), 30 (2) and 31 (2) around it, one per RAM address pin. Their wires sit at the 1986 offsets: S1, +35, +105, +140, +175, output +315, S2 +384. Neighbours share S1 and S2 wires. Which pin is which: not traced. (Nine more copies of about this type stand in columns 3-6 and one in column 11; use not read.)
  - **The link, checked on the photo:** sum row 19708 of column 29 -> via (15881, 19708) -> up -> via (15881, 19322) -> column 30 row 19322 = +175 of the selector at 19130, the "low half, video" input. In 1986 that input gets the low video address bits from the video address adder.
  - **Pins, from which rows carry a wire in all three upright copies (LIKELY, not proved):** +27 input (wire leaves left, via beside the poly contact at +48), +97 input (leaves right), +551 input (via left, beside the poly contact at +575), +307 sum (leaves right). The single cell's +551 (net 69465, V 14026) runs to row 20336, the middle of the double cell at 28 19681.
  - **Leads for the row step logic (NOT READ):**
    - Tall gaps of about 700 px, each with a clock inverter (type 328) at its foot: columns 28 15050, 29 15172, 30 15660 and 16454, 31 16344, and 1450 px (two?) in column 26 15332. Probably one flip-flop type that is not in the 1986 set. The first three share a wire on two rows each, 139 px apart (nets 71484 and 73529, joined over column 29), as a reset would. Seven would fit the FF9F offset counter, six the row start bits A3-A8; not decided.
    - Three NAND8s (type 88): column 28 16338 and 17138, column 29 17104. In 1986 the A8 toggle gate ended in one.
    - **Column 28 16000 (type 75) is a fourth 8-input NAND, not a decoder** (acid photo: eight N gates in one series stack with contacts only at the ends, eight P gates in parallel). It shares four wires with the two latches at column 29 15990 and 16408, and two of those four also reach the NAND8 at 28 16338. Its row 16286 runs to the NAND8 at 29 17104; which row is the output is not settled. So this looks like a detector over many stored bits, and this part of the block may not be the row step logic at all. (An earlier version guessed a 2-to-4 row length decoder. Wrong.)
    - (Settled: the rows at columns 26 and 27, 19260 to 19400, only pass over supply strips.)
  - Tool: tools/at87.py lists every wire end at a cell and where the wire goes.
  - Not done: the other four sums, which address bit each is, the carry chain, the upper bits.
- **So the guess that a ready-made adder cured the 40-byte row fault is NOT supported.** The 1987 row step adder is found since, in columns 35-37, and one extra gate there is the cure (further up).
- NOT done: pins of the cells, wires inside the cells, and joining a wire that passes through a cell column.
- The wires are wider apart and cleaner than on the 1986 pictures, and three separate chips can vote. Cells look alike in kind (NMOS left, PMOS right).

## First look at the 1987 die (gime87metalsmall.jpg, 2026-12-20)
- The 1987 die is a complete re-layout, not a revision of the 1986 masks. It is nearly square (24171x24122 in gime87metal.jpg), while the 1986 die is 28708x24298.
- The ROM is at the top left, with the SRAM below it. The two 16x6 arrays now lie horizontally, one above the other, with decoders at both ends.
- The logic is in two fields. There are about 14 standard-cell columns at the top right and about 26 across the bottom, with a horizontal routing channel between them. The 1986 die has 20 columns that run the full height.
- Most pads are bonded. The pads don't line up with the 1986 pad positions, so the 1987 pinout has to be mapped separately.
- Comparing the logic between the two will have to be done at the netlist level. The layouts can't be overlaid.
- 50x sharpness (2026-12-20): at full resolution the frames are soft. An edge spreads over 40-60 px, so the useful resolution is about 1/4 of the pixel count. At 1/4 scale (2.5 px per metal px) they are clean and show the vias clearly, better than an upscaled gime86metal.tif, which has sharpening ringing. So work at 1/4 scale. The grid mapping from archive 1 drifts by about 100-200 metal px by archive 11, so each archive needs its own registration before stitching.
- Per-archive registration (`tools/reg50.py`, saved to `tiles86/reg50.json`): consecutive archives sit about 1600-1690 metal px apart, but archive 4 is only 958 px above archive 3. That points to extra overlap at that boundary (perhaps a re-shoot) or a bad fit for archive 3; check before stitching the lower half. The x offset creeps from 524 to 771 between archives 1 and 11, so the stage was slightly rotated or skewed.

## SRAM outputs from the 50x stitch (2026-12-20) — `tiles86/sram_bottom.png`, `maps/sram86_outputs_bus.png`
- `tools/stitch50.py x0 y0 x1 y1 out.png` stitches quarter-scale 50x frames over any metal-coordinate box (2.52 px per metal px). It flat-fields each archive and aligns each frame to gime86metal.tif within +-40 px. The seams are clean, and the vias and wire edges are sharp.
- Each of the 12 SRAM columns (6 per array) sends 2 vertical wires down. About five horizontal lines just under the arrays connect columns of the left array to the matching columns of the right array, which looks like a shared write-data bus (CPU data into both arrays).
- The remaining lines split by direction. From the left array they turn left, toward the 11-column logic block and the Z (DRAM address) pads. From the right array they turn down and right, toward the video side.
- (WRONG, see 2026-12-22: it is the other way round.) Working guess: left array = MMU, right array = palette. Not proven. The video DACs (right edge, metal y 12900-17400) are fed by short wires from the rightmost logic column, not directly from the SRAM, so the palette path goes through latches. Confirming it means tracing through that logic.
- Full stitch `tiles86/romsram86.png` (22932x17640, 2.52 px per metal px) covers metal x 16300-25400, y 3000-10000, built from 420 frames: the SRAM, the ROM with its decoders and sense logic, and the top of the logic columns. A preview at 1/4 scale is in `maps/romsram86_50x_quarter.png`. The band above y of about 3100 is empty because only 20 frames of archive 14 were kept.
- Cell identification: the metal images can't show it, because routing runs over the cells. acid1 at its native resolution shows diffusion, poly gates and contacts clearly. So identify cell types in acid1 (and acid2/acid3) and take the wiring from the 50x metal stitch.

## Cell-catalog go/no-go test (2026-12-20) — `tools/cells86.py`, `tools/cellrepeat.py`
- Test column: acid1 x 10560-11100, y 2400-15500. It is the full-height logic column above the SRAM in metal orientation; acid1 is turned 180 degrees from metal. The diffusion mask (bright and unsaturated: max >140, saturation <0.2) picks out active areas cleanly. Each cell has a left and a right diffusion half, at local x 95-235 and 285-420.
- Splitting the column at diffusion-free gaps failed. Gaps also occur inside cells, and abutting cells share diffusion. That gave 117 pieces of 21-490 px and no clean grouping.
- The repetition test works. Of 85 arbitrary 120-px windows (not aligned to cells), 44% have a match elsewhere in the same column with NCC >0.9, and 72% one with NCC >0.8; vertical flips are used. Two of three matches checked by eye are identical cells. The third, a vertical flip with NCC 0.95, is a near variant whose gate lines differ. So NCC alone over-merges; cell identity needs a stricter test (the contact pattern and the gate count).
- Verdict: GO. The cells clearly repeat, and acid1 shows each one's transistors and contacts. Next: find the cell boundaries by finding motifs (repeated units that tile the column), run that over several columns, then classify each unique cell from its transistors.

## VLSI Technology (VTI) cell library documents (2026-12-20) — `docs/vti/`
- Tip from Discord (Exile In Paradise, quoting Mark Siegel, the Tandy CoCo 3 executive): the GIME was built from VLSI library pieces.
- Downloaded from bitsavers (components/vti):
  - 1986_VTI_Gate_Array_Design_Manual.pdf: the VGC series, 2 µm double-metal CMOS, dated 15 Nov 1985. Table 4-1 is the macro library (NA02-NA06, NOR02-04, INV11/12/03, BUF02, INV0xT, XOR02, AOI/OAI21, AOI222, AOI33, LA01/LAE01/LAE02/MEM01/02 latches, DFP01-05/DFP74 flip-flops, JKN02/76, TF02, MX02/MX04/MXE04, DC24/DC139, ADD01, plus the I/O buffers). Data sheets for each macro start around page 127. The text is in `ga86.txt`.
  - 1988_VTI_Cell-Based_Design_Users_Guide.pdf: the portable library names are shared between standard cells and gate arrays. The 2 µm standard-cell series is **VSC10** (library pvsc010d); the 1.5 µm one is VSC100. Also VCC10 compiler cells, VMC10 megacells and VDP10 datapath. Text in `cbd88.txt`.
  - 1986_VTI_ASIC_Data_Book.pdf: megacells (VL65C02, VL68C45 CRTC, etc.), not basic cells. Text in `asic86.txt`.
- Implication: the GIME's standard cells are almost certainly VSC10 cells with these portable names and functions. Once the acid1 cell clusters exist, each type can be matched to a VSC10 function (by transistor count, inputs and structure) instead of being derived from scratch.

## Cell library build, first pass (2026-12-20) — `cells86/`, tools cellpieces86/cellcluster86b,c/cellmerge86/cellngram86/cellsim
- Columns: 20 found in acid1 (`tools/cols86_acid1.json`: centre x, plus rough y ranges, which aren't reliable). 9 short columns run y 2300-15500 and 11 full-height ones y 2300-21400. Strips are saved as `cells86/colNN.npy` (540 px wide) with diffusion masks `maskNN.npy`.
- Pieces: 2985 diffusion pieces separated by gaps. Even after 2D-shift NCC clustering they leave 800+ types, because a piece is often a partial cell or a cell plus a neighbour.
- Key finding: the gaps between consecutive pieces peak sharply at 21-25 px (the spacing between cells). Gaps inside cells are spread over 4-19 px. Merging pieces across gaps <20 px gives 1736 cells (`cells86/cells.json`).
- Cell clustering at NCC >0.7 with flips: 575 types. 195 recur, covering 78% of cells and 55% of the area; 39 types have 10 or more instances. The groups look clean by eye (`maps/cell_types_top16_86.png`). They range from single-gate inverters up through 2-3 gate NAND/NOR shapes, 5-6 gate complex gates and a large latch/flop-like cell.
- Remaining problems:
  1. Some duplicate types still need merging.
  2. The big unmatched "cells" (the 95th percentile is 561 px) are several cells fused where the spacing is under 20 px. Split them by template-matching the known types inside them.
  3. Then count gates and transistors per type and assign VSC10 names from the 1985 VGC macro table.

## Cell library, pass 2 (2026-12-20) — `maps/cells86_catalog.html`, `cells86/templates/`
- Fused chunks were split by template matching (`tools/cellsplit86.py`), giving 2423 cells (`cells86/cells2.json`).
- Re-clustering and merging at 0.62 (`types_cells2.json`) gives 483 types; 242 recur, covering 90% of cells. The top 100 types cover 71% of the area. The big merged types look pure; members differ only by flip.
- The top 100 types are averaged into clean templates (`tools/celltemplates86.py`). 32 are composites (tiled by smaller templates, `tools/cellcomposite86.py`) and 8 duplicate another type under a flip. That leaves **60 primitive library cells**. They range from a thin 1-gate strip (tie/tap?), inverters, NAND2/NOR2 and 3-input gates, up to 5-6-gate complex gates, latch-sized cells (~395 px) and flip-flop-sized cells (560-650 px).
- Not yet done: VSC10 names for each primitive (transistor topology by hand, then the VGC macro table), and coverage of the remaining types beyond the top 100.

## Cell naming, pass 1 (2026-12-20) — `cells86/library.json`
- Convention: the wider (left) diffusion half is taken to be P; contacts between gates mean parallel, none mean series. This is the assumption behind every name below; if it is backwards, swap NAND↔NOR and AOI↔OAI.
- Confident from structure:
  - TAP/FILL strip (T3, 543 instances);
  - INV (T7);
  - NA02 (T10, T11, T93; 105 instances in all);
  - NA03 (T24, T31, T58);
  - NA04 (T5, T44).
- Probable: folded/high-drive INV/BUF (T4, T43), AOI21 (T20, T56).
- Low confidence: NOR02 (T27, T36), NOR03/OAI21 candidates.
- Sorted by size only, not read yet:
  - complex gates, 150–250 px (14 types);
  - latch-sized, 275–430 px (10 types);
  - flip-flop-sized, 520 px and up (11 types).
- The six single-instance cells over 700 px are probably merges or unique blocks, not library cells.
- Reading the sequential cells properly needs the metal layer (50x stitch), since their function depends on how the transmission gates are wired.

## Wire-tracing go/no-go (2026-12-20) — `tools/trace86b.py`, `maps/trace86_test_{src,nets}.png`
- Test region: below the ROM output block, stitch px 10800–16800 × 13300–17640 in tiles86/romsram86.png (about metal 20590–22970 × 8280–10000).
- In the 50x stitch the two metal layers are clean and Manhattan:
  - one layer runs horizontally and looks grainy; the other runs vertically and looks smooth;
  - vias are square pads with a ring, about 20 metal px;
  - some corners have no via (one layer bending).
- v1 (L/T junction = connection) over-merges, because the lower layer is broken at every crossing.
- v2 bridges crossing gaps and joins layers only at template-matched vias. Routing-channel nets now come out right by eye. Problems:
  - the via detector over-fires (2088 hits, only 22 land on an H/V pair);
  - via-less bends are missed;
  - over the cell columns, wires fragment against the transistor structure.
- **Verdict:** channel wiring can be automated with more tuning. What is not shown yet is attaching wires to cell pins (metal down to poly/diffusion through contacts), and a netlist needs exactly that. Hand-assisted tracing of specific paths looks feasible.
- Coverage: full-res 50x frames exist only for archives 9–14 (about 71 GB). Other areas need their archives unpacked again.

## Wire-to-pin test (2026-12-20) — `tools/overlay86.py`, `maps/pin86_test_overlay.png`
- Test patch: stitch px 13840–15240 × 14460–15500 (metal about 21790–22350 × 8740–9150), over acid1 column 3 (centre x 6636), y about 15150–15560.
- In the 50x frames the cells are out of focus (the focus is on the top metal), but the horizontal metal tracks and their contact dots are readable.
- acid1, turned 180° at scale 1.00, registers to the stitch by gradient NCC. The match peak is low (0.20), but in the overlay the cell outlines and channel wires line up within a few metal px.
- The cell under the patch is an NA04-type cell (4 series gates on one half, 4 parallel on the other, plus a tap); its gate-poly "ears" sit at the left edge. The four poly ears (stitch-local y about 480/570/650/730) line up with four horizontal metal tracks (y about 490/575/665/745) that end in contacts there.
- So inputs can be read geometrically: register acid1 to the stitch, take the cell type from the catalog with its gate-ear offsets, and the H track at each ear's y is that input's net.
- Outputs (diffusion-contact metal) were not checked; they should follow the same way.
- **Verdict:** GO for semi-automated pin attachment. Combined with the channel tracer, a netlist of any stitched region looks feasible but laborious: the via detector needs tuning and per-type pin offsets need recording. Coverage is limited by which 50x archives are unpacked.

## ROM interface and address split (2026-12-20)
- Organisation (from rom86_decode's mapping): 128 chars × 8 rows × 5 bits. Word line = ch>>1 (64 lines, 6 address bits); a 16-way column select = (glyph row r0–r2, ch bit 0) picks 5 of the 80 bits.
- The interface block below the ROM (metal about x 20540–23630, y 7290–8760; acid1 x 5075–8170, y 15540–17010) is not standard cells. It is custom ROM periphery:
  - 6 large multi-finger drivers, 3 on each side: word-line predecode for ch1–ch6;
  - 4 identical centre slices fed by the 8-line fan from the ROM centre: the 4 column-select bits.
- The centre slices' input wires leave the block at the bottom (stitch x about 13830, 14180, 14955, 15305) and turn, running down between the logic columns at metal x about 22500–22600, past the bottom of romsram86 at metal y 10000.
- Consequence: the ROM stores only rows 0–7 of each glyph. Behaviour for lines-per-row above 8 (rows 8–11 blank, underline, wrap?) is decided by logic outside the ROM, and those 4 wires lead to it.
- Quarter frames for the strip under the ROM (metal x 19400–25400, y 9500–22500; archives 2–10) are being extracted by `tools/procq50.sh` into tiles86/q.

## Tracing the ROM column-select wires (2026-12-20) — stopped
- Quarter frames for metal x 19400–25400, y 9500–22500 were extracted (archives 2–9, 534 frames, tiles86/q). `tiles86/strip22.png` stitches metal x 21500–23400 × 7200–22000.
- The 4 column-select wires are found and followed out of the ROM block:
  1. V 21788 → H y 8669 → V x 22328 (verified by eye);
  2. three others drop and turn to V x about 22563, 22595, 22627.
  All then run down the channel between the logic columns at metal x about 22000 and 23000.
- Below y about 8900, the channel holds 10–20 parallel vertical wires, and the stitch has ghosted or blurred seams (frame registration, worst near y 11000, 14500 and 19000). See `maps/channel22_band.png`.
- `tools/trace86c.py` (pre-closing, bridging, L/T junction rule) either breaks these wires at stacked crossings or over-merges them, depending on the settings. Following the 4 wires by eye over about 13,000 metal px through seams isn't reliable.
- Needed to continue:
  1. better 50x registration (per-frame against neighbours, not just against the metal image), to remove the seams;
  2. a tracer that uses real via detection and per-layer texture.
  Each is a substantial job.

## Wrap-up (2026-12-20)
- Package write-up: `FINDINGS.md`. Hardware test for text rows 8–11 / underline vs lines-per-row: `hwtest/LPRTEST.BAS` and `hwtest/README.md`.
- VCC's "text modes 3–63" are unreachable: for text, Bpp = 0 and only Stretch 0/1 occur. The real hardware question is lines-per-row behaviour.
- To resume: the two jobs in FINDINGS.md, "Remaining jobs" (50x frame-to-frame registration; robust via/texture tracer).

## Job 1 done for the ROM strip: frame-to-frame registration (2026-12-21) — `tools/realign50.sh`
- Pipeline: `tools/realign50.sh x0 y0 x1 y1 name` runs four steps:
  1. `mosaic50.py`: pairwise matches, then a per-row stage-model solve;
  2. `anchor50.py`: ties the mosaic to metal coordinates (similarity: scale, rotation, shift);
  3. `sharp50.py`: per-frame sharpness, so blurred frames give way when blending;
  4. `stitch50.py` with `POS=`/`FSCALE=`/`FROT=`/`SHARP=`.
- The metal reference `g2.npy` now lives in tiles86/ (it used to be in the scratchpad).
- Result: `tiles86/strip22d.png` (metal x 21500–23400, y 7200–22000). Every seam is clean, and the cell columns run straight through the whole strip.
- What was wrong before:
  1. The old stitch fitted each frame separately to the low-resolution metal image (±40 px). In periodic routing that put frames 10–35 px off, which caused the ghosting.
  2. The stage is rotated about 0.23° relative to the camera: each column step also moves about +1.9 px in y. The actual column step is 476 metal px, not 479.4.
  3. The archive offsets in reg50.json were off by up to 36 px.
  4. The 50x pixel scale differs from 2.52 qpx per metal px by a fraction of a percent (anchor fit 1.004–1.010; not well constrained by one narrow strip). The mosaic sits about 0.28° rotated relative to gime86metal.tif.
- Stage behaviour the solver now models:
  - Each stage row is its own sweep with its own offset, and the columns share one step per archive.
  - Inside archive 7, the stage jumped +67 px in x (and +77 px in y) between rows 1 and 2, then +19 px more before row 4. This, not the archive boundaries, caused the 14500 smear.
  - Archive 7's bottom row sits directly above archive 6's top row (no x jump at 6/7, unlike reg50's +136).
  - Archives 3/4 overlap by about 990 px, a re-shoot. Archive 4's bottom-row frames 9–13 are blurred (sharpness 0.3×), and archive 3 covers that area sharply.
- Matching:
  - Horizontal neighbours use an overlap template (±40 qpx search).
  - All vertical neighbours, within or across archives, use a thin edge strip with a wide search (±520 qpx in x, 760 qpx deep), because the stage can jump between rows.
  - Archive boundaries need at least 3 agreeing links.
- Fit: about 485 pairs, residual median 0.19 metal px, none rejected.
- Absolute placement against gime86metal.tif is good to about ±20 metal px. Per-archive metal correlations are weak (ncc about 0.15) and some are wrong, so the fit drops outliers. For cell overlays, use local registration (`overlay86.py`) as before.
- Coordinates changed: strip22d.png is not pixel-aligned with the old strip22.png (positions moved by up to about 200 px). Earlier coordinates in "Tracing the ROM column-select wires" refer to the old stitch.
- Still to do for job 1: run `realign50.sh` on the ROM/SRAM region (archives 9–14) and anywhere else needed. Larger boxes should work the same way.

## Registration fixes and tracer v4: the four ROM column-select wires traced (2026-12-21)
- **Two bugs found in job 1** (strip22d.png was wrong despite its clean-looking seams):
  1. Strip-matcher template was nearly frame-wide, so it could slide only about ±80 qpx (±32 metal) in x, whatever XS said. Archive 7's rows 3→4 really jump +71 metal px in x. Those pairs therefore failed, the upper block floated on the priors, and a false "+19" was solved. Fixed in mosaic50.py with a template kept XT = 320 qpx clear of the frame sides; all six pairs now match at (+69, −320) with NCC about 0.9.
  2. The anchor fit forced a similarity (one rotation). Archive-level correlations can't pin rotation, and the fit added 0.29° of tilt in the wrong direction. Now `NOROT=1` (translation and scale only); realign50.sh uses it and applies no FROT.
- New checks, run by realign50.sh at the end:
  - `angle50.py`: wire tilt of the stitch against the metal image, on both axes, using the column- and row-stacking angle.
  - `check50.py`: local patch offsets against the metal image down the box.
  - If tilt remains, `deskew50.py` removes it.
- **Result: `tiles86/strip22e.png`** (metal x 21500–23400, y 7200–22000).
  - Tilt error −0.02° (vertical wires) and +0.03° (horizontal wires).
  - Local offset against metal is a constant (+4..+12, 0..+6) along the whole 14,800 px, so the origin is taken as (21508, 7202).
  - strip22d.png is superseded.
- **Tracer v4: `tools/trace86d.py stitch.png ox oy out`** (half resolution). Output: `tiles86/strip22e_nets.npz` / `_nets.png`.
  1. Matched cross-profile filters per direction, smoothed along the wire, give wire evidence that survives crossings.
  2. Ridges become centreline segments; horizontal = upper layer, vertical = lower layer.
  3. Collinear pieces are joined by their end positions, including stubs overlapping a longer piece on the same track.
  4. Vias: a ring-template NCC, then a radial check (dark centre, bright ring, fall-off).
  5. A via links wires inside a cross-shaped window (±5 px across, ±14 along) only if at least one wire ends at it. When both pass straight through, it is a crossing that looked like a via; that rule removed the last false merge.
  6. L-bends with no via are joined and flagged.
  - Pitfall: a square 12-px via window merges half the strip.
- `tools/follow86d.py nets.npz out.png x,y ...` lists and renders the net at each seed (half-stitch px).
- **The four column-select wires** (left to right where they leave the ROM interface, at metal x 21787 / 21925 / 22237 / 22375, y about 8225) are each a clean three-leg route: H to the right, a long V down, then H to the left. All end at the right edge of cell column 3 (metal x about 22213):

  | leaves ROM at x | first H y | long V x, y range | ends at (x, y) | cell there (acid1 rot180, provisional) |
  |---|---|---|---|---|
  | 21787 | 8671 | 22560, 8682–15454 | (22213, 15464) | type 152 (unnamed) |
  | 21925 | 8619 | 22318, 8610–18035 | (22211, 18044) | near "INV/BUF high drive" (17964–18037) |
  | 22237 | 8562 | 22621, 8555–15849 | (22219, 15846) | type 22 (580-px tall chunk) |
  | 22375 | 8508 | 22591, 8504–14592 | (22219, 14591) | AOI21 (14571–14688) |

  The ends sit on the narrow contact strip at the cells' right edge, which is probably the output.
- **Cell attribution is not confirmed.**
  - Local acid1↔stitch registration fails over this column: the routing hides the cells, and NCC is about 0.1.
  - acid1↔metal registration fails too.
  - The plain rot180 mapping matched within a few px in the earlier wire-to-pin test, but that was 6000 px away.
  - Next: register on a feature both images show (the column's edge rails, or a nearby open cell area), then read the driving cells and their inputs.
- Which net carries which select bit (r0–r2, ch0) is still open. It needs the ROM-side order from the interface slices ("ROM interface and address split").
- ROM/SRAM region: `romsram86b.png` came from the buggy matcher and rotation; `romsram86c` is being redone with the fixed pipeline.
- **ROM/SRAM redone: `tiles86/romsram86c.png`** (metal x 16300–25400, y 3000–10000, archives 9–14). All archive boundaries are linked, with pair residual median 0.27. Wire tilt error is 0.00° on both axes. Local offset against metal is a constant of about (+7, +24) everywhere, so use origin (16307, 3024) for tracing. `romsram86b.png` is superseded.

## acid1 ↔ metal registration and the column-select drivers (2026-12-21)
- **acid1 → metal, die-wide fit: `tools/acid86_to_metal.json`.** metal = rot180(acid1) + (dx, dy), with dx and dy affine in metal x and y.
  - The fit is the edge NCC of 1/4-scale tiles: 320 of 331 tiles agree, median residual 1.8 px.
  - The correction is about (+18, −11) near cell column 3. There is a tiny rotation (about 0.03°).
  - Local registration fails over routed columns (NCC ≤ 0.1; the routing hides the cells), so always use this fit.
- **West stitch: `tiles86/west22.png`** (x 19400–22600, y 13000–19000). Origin (19416, 13002) after the check50 offset; tilt error ≤ 0.02°.
- **Ends of the four column-select wires, with the corrected mapping:**
  - **Net 3** (ROM x 22375) ends exactly on the right-hand contact column (four contacts) of the AOI21 at metal y 14560–14677 (`maps/colsel_net3_aoi21.png`). That is the AOI21's shared output node, so this AOI21 is the likely driver.
  - **Net 0** ends on the right-edge diffusion bar of type 152 (y 15327–15517).
  - **Net 2** ends near a contact on the right side of type 22 (y 15701–16280).
  - **Net 1** ends 19 px below the high-drive INV/BUF (17952–18025), just above a tap cell. Not resolved.
- **The same tracks continue west of the column**, after a 48-px break at x 22171–22219 (the column-edge strip, which is dim in the 50x images):
  - net 3 to x 21376, then a rounded same-layer bend downward (the tracer misses rounded no-via bends);
  - net 0 to x 21341, then a via, a V down to 15746, and a via into the next cell column west, ending near x 21244 (`maps/colsel_net0_west.png`);
  - nets 1 and 2 stop inside column 3 at x 22019 and 22075.
- Reading: the wires from both sides land on the cell's output contact column, so each net is likely one cell output fanned out east (to the ROM) and west. This is not yet proven. The two sides could be different nets reusing a track that a cell boundary splits.
- Tracer limits found:
  - no rounded same-layer bends;
  - wires fade over the column-edge strip (the "rail bridge" test looked for a bright rail and found none: the strip is dim);
  - the area over cells is fragmented.
- **AOI21 close-up** (`maps/colsel_net3_aoi21_zoom.png`: acid1 on top, west22 stitch below, metal coordinates marked). The cell spans x about 21930–22240.
  - In the stitch, four horizontal metal rows cross the whole cell: y ≈ 14557, 14592, 14627, 14660, on a pitch of about 34 px. Net 3 is the 14592 row.
  - The right contact bar (x ≈ 22225) has contacts at y ≈ 14567, 14637 and 14672, none on 14592 itself.
  - So these rows may be the cell's own metal straps, not channel tracks passing over. If so, a wire "ending" over a cell means it joins a strap, and pins must be read from strap-to-contact geometry, not from where the tracer stops.
  - The gate-poly lines are faint at this zoom. Next: per-type pin maps (where each strap touches a contact or gate) from the cleanest instances of each type, then apply them by position.

## Pin maps and the real ends of the select wires (2026-12-21)
- **New stitches:** `tiles86/eastA.png` (x 19400–25400, y 9500–16000; origin about 19404, 9503) and `tiles86/eastB.png` (y 16000–22500; origin about 19403, 16004). These cover cell columns 2–5.
  - Tilt error ≤ 0.03°; offsets within ±10 px with a slight x-scale gradient.
- **`tools/pinmap86.py type out.png`** averages a type's acid1 instances and their 50x metal crops, using the same flip and shift. A second pass re-aligns each metal crop ±12 px to the average.
  - `tools/pinview86.py` outlines the averaged metal on the averaged acid.
  - Maps are in `cells86/pinmaps/`: t205 NA04, t328 INV/BUF high drive, t266 AOI21, t361 INV.
  - The limit is acid alignment (about 40% of instances pass NCC 0.55), not stitch coverage.
- **What the maps show:**
  - Routing tracks run over the cells on a fixed grid locked to the cells: pitch about 34 px, at cell y ≈ 28, 62, 97, 135, 165 for NA04.
  - There are two vertical metal straps per cell, on the two contact columns. The left strap is continuous (likely a power rail); the right one is broken into pieces.
  - So a wire over a cell is normally a passing track. A wire connects to a cell only where it ends in a pad.
- **Correction to the previous section:** wires 0, 2 and 3 have no pad where they reach column 3 (the nearest pad is 19–50 px away). They cross the column and continue west, so their column-3 "driver" attributions (AOI21, type 152, type 22) are withdrawn.
- **Real terminal pads (no routing wire beneath, so they drop into a cell):**
  - **Net 1** (ROM x 21925): pad at (22217, 18043), column 3 centre +126. It sits at the right end of a 2-contact horizontal diffusion strip catalogued as TAP/FILL (18050–18062), between a high-drive INV/BUF above and the next cell (`maps/colsel_net1_pad.png`).
  - **Net 0** (ROM x 21787): via net 0's west route, pad at (21251, 15739), column 4 centre +143. It sits at the right end of the same kind of 2-contact strip, between an NA02 (15640–15719) and type 310 (`maps/colsel_net0_pad.png`).
  - Both signal nets land on the "TAP/FILL" kind of strip. Either these strips are not all taps (543 were catalogued that way), or the pad reaches cell metal that runs to a neighbouring cell's contact. In-cell metal is invisible in both images (acid1 has it stripped; the 50x focuses on top metal), so this is unresolved.
  - Nets 2 and 3 still need their west continuations traced (the tracer lost net 2 inside column 3, and net 3 at a rounded bend at x 21379).

## Select wires converge on column 4 (2026-12-21)
- **Tracer:** corners may now join an H end and a V end up to 16 half-px apart, if the L path between them stays on bright metal (`gsm` ≥ 0.6 × wire level). This catches rounded same-layer corners without the false merges a plain radius caused.
- **Other photo sets:** acid2 (same orientation as metal, about (+47, −10) from the rot180 of acid1 locally) is a cleaner etch at the same depth as acid1. It shows no cell metal either.
- **Layer reading (likely):** vertical = metal 1 (power rails, cell straps, vertical routing); horizontal = metal 2 (tracks over the cells). So the cells' own metal is metal 1, which shows in the 50x photos only where no track covers it.
  - The moderately bright band at column centre +80..+140 (x 22170–22220 for column 3) averages about 95, against about 145 for a solid wire. It is broken strap pieces, not a continuous rail.
- **Where the four select wires really land** (ROM-side x in brackets):

  | Net | Path | Ends |
  |---|---|---|
  | 0 [21787] | crosses column 3; V at x 21349 | pad at (21251, 15739), column 4 |
  | 1 [21925] | | pad at (22217, 18043), column 3 (centre +126) |
  | 2 [22237] | crosses column 3; passes a pad at (21249, 15843) in column 4 | continues west to x 20310, then V down to 17585, H west to 20176 |
  | 3 [22375] | crosses column 3; rounded bend at x 21379 | pad at (21251, 14657), column 4 |

- Three of the four have pads on one pad column in column 4: x ≈ 21250, centre +143. So the column-select source is very likely the column-4 cell group at y 14450–16100. Bottom to top in metal y:
  - type 171 (14452–14638)
  - pad, net 3 (14657)
  - type 63 (14696–15090)
  - type 319 (15138–15219)
  - type 431
  - NA02 (15288–15371)
  - type 152 (15430–15616)
  - NA02 (15640–15719)
  - pad, net 0 (15739)
  - type 310 (15745–15826)
  - pad, net 2 (15843)
  - type 191 (15849–16023)
  - INV (16046–16093)
- **Pattern:** every pad (net 1's included) lands in a gap between cells, within 5–20 px of a cell's end, often on a 2-contact "TAP/FILL" strip. Two readings:
  1. outputs are brought out on metal-1 strap ends between cells;
  2. the acid1 → metal y mapping is off by about 15–20 px locally.
  
  Registering cell outlines directly against the 50x image (where a cell gap shows) should decide it.

## Correction: the column "pads" were supply rails, and the select wires keep going (2026-12-21)
- After local registration (acid1 vs 50x on vertical edges only, which avoids the periodic tracks), the correction at column 4 is (−22, −13) on top of the die-wide fit; x agrees in 8 of 11 windows and y in 5. The cell outlines then line up with the 50x photo along the whole column (`maps/col4_select_group.png`).
- **Every column has two continuous metal-1 supply rails**, about 35 px wide: centre −85 and centre +115. For column 4 that is x 21010–21045 and 21210–21240, at dark fraction ≤ 0.12 over 5,600 px of height. For column 3 it is x ≈ 22170–22220 (the "dim strip").
- The H wires all broke at rail edges: the ridge filter has no dark flank there. The "terminal pads" at rail edges (column 4 x ≈ 21250; column 3 x 22217) were rail corners, not vias.
  - The "convergence on column 4" in the previous section is withdrawn; so are the pad attributions.
  - The tap strips under them are just where substrate ties meet the rail.
- **Tracer fix:** rails are detected per 600-px window (x runs ≥ 20 px wide that are dark in ≤ 15% of rows). An H gap is bridged if ≥ 60% of it is rail, up to 90 half-px. Wires are never joined to the rail. On west22: 147 rail bridges.
- **The select wires now** (west22):
  - **Net 0** (ROM x 21787): crosses columns 3 and 4; V at 21349 → H y 15737 west to 20418 → V down to 17028 → H west to x 19422, the stitch edge.
  - **Net 3** (22375): crosses column 4; V at 20748 down to 14737 → H y 14726 west to 20182. It also picked up some rail-texture fragments near x 21000–21050 (over-merge; to be cleaned up).
  - **Net 1** (21925): crosses column 3's left rail → H y 18041 west to 21456 → V at 21460 from 18030 down to 18996 (stitch edge), with branches H y 18148 west to 21111 and H y 18180.
  - **Net 2** (22237): still stuck inside column 3 at x 22075; 21950–22027 should be the left-rail bridge, and that window's rail mask misses it.
- So the column selects come from further away: west of x 19400 and south of y 19000. Following them needs stitches beyond the quarter frames extracted so far.
- **Rail detection tuned:** a rail is a run ≥ 34 half-px wide (≈ 27 metal px); ordinary 18-px wires used to pass as rails. Segments more than half on a rail are dropped as texture (west22: 205 H and 353 V dropped; 123 rail bridges). The routes above came out clean with this setting.
- **Local acid1 corrections** (vertical-edge registration on top of the die-wide fit): column 4 is (−22, −13) and column 3 is (+16, −13), consistent over 7 windows. The x difference between neighbouring columns means local x-scale error in one of the big images, so always use per-column corrections.
- **Net 2 (ROM x 22237) really ends inside column 3** (`maps/colsel_net2_end.png`, 50x above, corrected acid1 below):
  - Its track crosses the right rail and runs west to x 22075, then stops. West of that the track is empty (dark) until the left rail.
  - At the end, the 50x photo shows a narrow vertical metal-1 strap at x ≈ 22060 crossing the track. It sits over a contact column at x ≈ 22050 in acid1 (contacts at about y 15790 / 15845 / 15895).
  - So the most likely reading is a hidden via onto the strap, and the strap is the drain node of the cell there. The type-22 chunk at about 15688–16267 (corrected) is a merged multi-cell piece; it needs splitting to name the driver.
- **The cell at net 2's end looks like a flip-flop** (`maps/colsel_net2_driver_t22.png`, column 3, y about 15780–16180, corrected):
  - It is dense, with two similar halves (15780–15960 and 15990–16180), the usual master/slave pair.
  - The wire ends on the metal-1 strap over the upper half's left contact column (x ≈ 22044–22070), the likely Q output.
  - Catalogue type 22 is 7 identical 579-px chunks, probably the flip-flop plus a neighbour merged the same way each time.
  - Other large repeating types (26 ×17 at ~560 px; 53/54/56 at ~396 px; 10/12 at 647 px; 75 at 326 px) are probably the sequential cells. They are missing from the 60-cell primitive library and should be split and named next.
- All 4275 quarter frames are now extracted (`tiles86/q`, 962 MB), so any region can be stitched with realign50.sh.

## Cross-stitch following and the four routes (2026-12-21)
- New stitches:
  - `tiles86/westW.png`: x 15400–19700, y 13000–22000, origin about (15402, 13002);
  - `tiles86/south22.png`: x 19400–22600, y 18500–22000, origin about (19416, 18503).
  - All of them are traced (`*_nets.npz`).
- **Bridging rules learned the hard way:**
  - Bridging any gap that doesn't go dark merges everything, because tracks over cells rarely go dark.
  - A ±20-row local brightness test also over-merges (metal 1 between tracks is bright).
  - What works: detect rails in tall windows (RW = 2000, runs ≥ 34 half-px, ≤ 15% dark) and bridge only across them.
- **`tools/followx86.py mx,my`** follows a net across all traced stitches in metal coordinates. It lists merged segments and every open end with the nearest pad.
  - Bug found: a sample on a crossing picked up the crossing wire from the other stitch, so all four nets merged (≈ 450 segments each). Lookups are now same-layer only.
- **Routes** (`maps/colsel4_routes.png`, on the metal image):
  - **x 21787 (red):** V down to 8675 → H right → long V at 22553 down to 15476 → H west across column 3 → V 21343 → H 15737 across column 4 → V 20422 down to 17037 → H 17027 west → V 19230 (16215–17207). Two stubs at y 16223 and 17200 end at x ≈ 19154–19163, at column 6's right rail. Probably rail crossings not bridged there; unresolved.
  - **x 21925 (green):** 73 segments over y 16000–21445, a tree of paired horizontal tracks hanging off two long verticals in the channel between columns 3 and 4 (x 21785, 21843). **Suspect an over-merge** through a false via or bend; it needs checking before use.
  - **x 22237 (blue):** ends at the column-3 flip-flop (x 22073, y 15845), as found before.
  - **x 22375 (yellow):** H 14591 west across columns 3, 4 and 5 → ends at x 19785 in the channel between columns 5 and 6, nearest pad 35 px. The end is unresolved (perhaps a vertical in the channel that the tracer missed).
- All 4275 quarter frames are now in `tiles86/q`.

## Pin rule fixes the green over-merge (2026-12-21)
- **Cause:** the x 21925 tree came from two false short verticals at (22001, 20900–20954) and (22029, 20912–21016) in a blurred part of south22. One is on column 3's left rail and one is inside column 3's cell area. Ridge strength did not separate them from real jogs, even when scored only in the gaps between tracks.
- **Rule** (trace86d): a vertical shorter than 250 metal px whose centre lies within a cell column (centre −105..+135, fit-corrected) is a *pin*, the cell's own metal 1. It is excluded from via and bend links and from collinear joins (stored as `pin` in the npz). Bends dropped by about half.
- **Result:** green collapses from 73 segments to 15. Red, blue and yellow are unchanged. `maps/colsel4_routes.png` is redrawn.
- **Green net (ROM wire x 21925)** fans out:
  - V 22314 down to 18035 → H 18043 west across column 3 → V ≈ 21456 down to 20913, with branches:
    - H 18148 ends at x 21111, in column 4's cell area: instance 419, type 68 (2 instances in the die);
    - H 18180 ends at the column-4 right rail (21221), same instance;
    - H 19577 ends at x 20954, west of column 4, beside instance 413, type 86 (6 instances);
    - H 20905 ends at x 22179, inside column 3: instance 297, type 85 (33 instances), at the boundary with type 110.
  - One of these cells drives the net; the rest are other loads.
- New `tools/whichcell86.py x,y`: metal point → column, side (rail, cell, channel) and the cell instance. It confirms the blue end is instance 332, type 22.
- Pin maps t85, t86 and t68 are built (pinmap86 now also uses westW and south22); `maps/colsel_net1_endcells_t85_t86_t68.png`. They are not read yet.

## Reading type 85 (2026-12-21)
- **Library:** type 85 (33 instances, about 290 acid px tall) is listed as a dup of type 53, latch class. It has the same height as type 86 (6 instances), the green net's other latch-height end.
- **Acid average** (`cells86/pinmaps/t85_acid_top_x4.png`, `t85_acid_bottom_x4.png`):
  - **Top (y 0–210):** 5 horizontal poly strips (y about 36, 50, 85, 100, 134), each crossing both diffusion columns. That is 5 shared gates, so 10 transistors. On the right column the contacts sit at y 15, 120 and 150, with none between gates 2 and 3, so gates 1–4 form a series stack. Poly contacts sit in the middle at (237, 57), (182, 75), (228, 108), (180, 160) and (232, 158).
  - **Bottom (y 220–300):** a folded 2-finger output inverter, identical to library type 340, INV (2x, folded). Its gates are at y 245 and 277, the source and drain contacts at y 230, 260 and 290, and its output is the middle contacts (y 260). Its two gates are joined by a long hatched poly strip across the cell.
  - **Reading:** 10 transistors plus a buffered output fits a latch (clock inverter, input TG, feedback TG, storage inverter) with a 2x output buffer. A 2:1 mux with a buffered output (select inverter, 2 TGs, inverter) is not ruled out; it would need about 3 strips, and the 4-series stack argues against it.
- **The green wire's landing on instance 297 is not confirmed.**
  - The 50x is blurred there (`maps/colsel_net1_end_col3_metal_acid.png`), and no via was found within 22 px of the end.
  - Mapped into the average (flip 1), the end falls near image (113, 28): the top-left contact pair (97/113, 15), ±15 px.
  - None of the green net's four ends has a confirmed via (nearest pads 12–46 px).
- **Next:** find the sharpest raw 50x quarter frame covering each end and look for the via directly. Then map the via onto the cell pin.

## Raw-frame look at the net ends (2026-12-21)
- New **`tools/rawview50.py stitch mx,my out.png [R]`**: crops the point from every raw quarter frame that covers it (placement from `<stitch>_posa.json`) and sorts them by local sharpness.
- **Green, end at (22179, 20905), column 3 / type 85:** all 4 covering frames are equally out of focus (`maps/colsel_net1_end20905_raw.png`). The blur is in the original photos, so this end can't be confirmed from the 50x set.
- **Green, end at (20954, 19577):** frame 4,71 is sharp (`maps/colsel_net1_end19577_raw.png`). The H wire ends in a rounded cap with a dark ring, a **via**, at about (20947, 19575), with metal 1 going down from it. The tracer missed this via (nearest detected pad 28 px). The stitch blends this frame with a blurred one (3,242), and that blend washes out via rings.
- **Blue end at (22073, 15845)** and the green ends at y 18148 / 18180: there is only one frame each in the stitch's position set, and they are moderately blurred. No via is visible with confidence (`maps/colsel_ends_raw.png`).
- **Lesson:** via evidence is lost twice, first by focus in the photos and then by blending. Better stitch: per area, take the sharpest frame, not a weighted blend.

## Tracer fixes from the raw-frame look; green via at y 19577 (2026-12-21)
- **Local-focus frame selection** in stitch50 (`LOCSH=8`, focus = fine/mid band energy with a median floor) made little difference here. The stitch was already using the sharp frame, so the real problem was the via detector.
- **Via detector** (trace86d): the pad-edge test now uses the darkest quarter of the outer ring instead of its mean. At a wire end, the wire fills one side of the ring, so the mean never falls. The missed via at (20947, 19575) is now found 0.9 px from the wire end. Raw via counts roughly double, but linking vias rise only about 5%.
- **Bends:**
  - Only vias that join both layers now block a bend.
  - A corner is a bend only if neither wire carries on past it (a collinear piece within CONT = 28 px on the far side means a T or a crossing).
  - Without the second rule, the blue V at x 22610, broken where horizontals end against it, merged three nets.
- **Cell span corrected:** cells span about ±190 around the column centre, and the rails (−85, +115) lie *inside* the cells.
  - The pin rule and `whichcell86`'s labels now use ±190.
  - The (20954, 19577) end is inside column 4, not in the channel.
- **Routes after all of this:**
  - Red, blue and yellow are unchanged (red lost the y 17200 stub and yellow the V 22231 stub, both false bends).
  - Green: 15 segments, including the column-3 branch.
- **Green via (20947, 19575)** (`maps/colsel_net1_via19577_metal_acid.png`): in the sharp frame, metal 1 runs down from it over a diffusion strip at x 20935–20960 with a column of contacts (y about 19580, 19610, 19640).
  - In the type 86 average (`cells86/pinmaps/t86_via_mark.png`), it falls at about (341, 78): the lower end of the right-edge contact strip beside the folded output inverter.
  - That strip has no gates crossing it, so it looks like a well/substrate tap, which cannot be a signal pin. Either the x registration is about one contact pitch off, or the metal 1 under the via goes elsewhere. **Unresolved.**
- **Type 86 is type 85 mirrored:** output inverter at the top instead of the bottom, same logic block. Both latch-height ends of the green net are the same cell family.

## Is the y 19577 via on a type-86 pin? (2026-12-21)
- **Column 4's continuous rails** (south22, measured over 1400-px windows): x 20999–21035 and 21192–21221, so about −93 and +96 from the centre at 21110. There is also a continuous narrow vertical at 20920–20937 at the cell edge. The strip at 20947 does not touch a rail.
- **Mapping into the type-86 average was off by (−25, −14)**: the column-4 local correction was not applied. Corrected, the via falls further out than the right-edge strip, next to the edge vertical.
- **Same spot in 4 copies** (`maps/colsel_t86_pin_4copies.png`, sharpest raw frames):
  - Copy 413 (ours): the H wire ends there with a via cap.
  - Copies 308 and 415: H tracks pass straight over; no end, no via.
  - Copy 723: frame registration is off (empty field).
  - So no wire lands at this spot in the other copies. Either the pin is a vertical metal-1 strip reachable from several tracks, or this via isn't a cell pin at all.
- In the sharp frame of 413 there is no obvious metal-1 strap running down from the via over the contact column, so acid↔metal is still off by a contact pitch or so here.
- **Conclusion:** naming a pin needs acid↔metal registration well under 10 px. Local registration is about ±20 px and features are about 20 px. This is the limiting factor, not tracing.

## Net↔cell graph around the select wires (2026-12-21)
- `followx86.py` is now importable (`follow(mx, my)` returns merged segments, open ends and pieces).
- New `tools/netgraph86.py out.json name=x,y ...`:
  - takes the seed nets and the cell instances where they end (|dx| ≤ 190 from a column centre);
  - then takes every other net with an end in those cells, followed across the stitches;
  - drops the gap ends at unbridged rails.
  - Output: `maps/colsel_netgraph.json`.
- **Where the select wires end:**
  - **Red:** t85 latch 638 (column 6) and t5 (the unique 746-tall flip-flop-class cell 640, column 6).
  - **Green:** t85 latch 297 (column 3), t86 latch 413 (column 4), t68 419 (column 4).
  - **Blue:** t22 flip-flop 332 (column 3).
  - **Yellow:** no cell end found (its ends are in channels; unresolved).
- **Latch banks:** several nets each end in many type-85/86 latches. That is shared control (enable/clock), so these latches form register banks.
  - **Bank A** (columns 2–4, y 17,500–21,100): latches 199, 201, 208, 210, 297, 300, 305, 308 (t86), 319, 413 (t86). That is 10 latches.
    - n9 reaches 8 of them; n5, n7, n131 and n133 reach subsets.
    - Every one of these control nets also ends at a t149 (56 instances, 191 tall, unnamed), probably the enable buffer/inverter.
  - **Bank B** (columns 6–7, y ≈ 17,000–17,600): latches 636, 638, 723 (t86).
    - Two nets, n217 and n218, each reach all three. That fits a true/complement enable pair (G, GN) for transmission-gate latches.
- **Reading:** green's and red's ROM select lines come from latch banks with a common enable, i.e. from a register. Blue's comes from a flip-flop.
  - A row counter would be flip-flops (toggling).
  - Latch banks with a shared enable look like CPU-written registers.
  - **Not yet established which.**
- **Next test:** a CPU data-bus bit is a high-fanout net that ends at the D input of one latch in each register bank across the die. Seed netgraph at bank A's latches and look for nets that leave the bank and reach latches in other banks (bus) versus nets that go to local logic (counter or adder).

## Bank A wiring: register or counter? (2026-12-21)
- `netgraph86.py out.json cells=i,j,...` now seeds the graph from cell instances. Output: `maps/bankA_netgraph.json`.
- **n4 is a control spine:** V x ≈ 22460 from y 9765 to 21024, with horizontal taps every 300–500 px. It reaches 8 bank-A latches (199, 201, 210, 297, 300, 305, 308, 319) and 3 t149s.
  - Its north end (23016, 9776) is in column 2, at the edge of a folded 2x inverter (instance 278, type 340, metal y 9808–9874) and type 203 (instance 279).
  - A 2x buffer driving the clock or enable of a latch bank fits.
- **Two groups of five latches, each wired 2-of-3:**
  - Group 1 {199, 201, 297, 300, 319} with nets n0, n3, n98: 199 and 201 are on n0+n3, 297 and 319 on n3+n98, 300 on n0+n98.
  - Group 2 {208, 210, 305, 308, 413} with nets n55, n56, n165: 208 and 210 are on n55+n56, 305 and 413 on n55+n165, 308 on n56+n165.
  - Each of these six nets is one vertical spine with taps. Each also ends at t149, t179 or t214 cells (the likely drivers).
  - Every latch is on 2–3 multi-latch nets (the n4 spine plus two of its group's three). A latch with a shared D bus, G and GN would show exactly this count.
  - The 2-of-3 pairing is unexplained, and over-merging of parallel tracks is not ruled out.
- **Data-bus test:** apart from n4 and the select lines, none of the latches' multi-latch nets leaves the bank (spans ≤ 2.2k × 3.6k px).
  - A CPU data-bus bit should run far, to other registers and toward the pads.
  - So these inputs look **local** (generated nearby, by the t149/t179/t214 cells), not bus-fed.
  - Caveat: the traced area is only x 15.4k–23.4k, y 7.2k–22k.
- **Green (n96) joins latches 297 (group 1) and 413 (group 2) plus t68 419, and the ROM.** It is a single latch signal shared between the two groups.
- **Red (n317)** goes from the ROM to t85 latch 638 (bank B) and t5 640.

## Verifying the bank-A nets (2026-12-21): routes yes, cell attachments mostly no
- **Tap-to-spine junctions:** in n4, n0, n3, n98, n55, n56 and n165, about 75 junctions.
  - Almost all are a tap *ending* at its spine with a two-layer via within about 4 px.
  - The one pass-through (n56, H y 17174 across V x 22824) shows a via ring at the crossing in raw frame 5,181 (`maps/bankA_n56_crossing_raw.png`). It is genuine.
  - **The routing of these nets is real.**
- **Net ends inside cells:** only 10 of 53 have a via within 8 px.
  - Many ends cluster at the same x relative to their column (about +155..+170, +100, −150), near cell edges and bright vertical bands.
  - These are mostly places where the tracer lost an H track, not pins.
  - In one raw check (x 23107, the column-2 east edge), tracks end in plain rounded caps and only some have via rings.
- **With via-confirmed ends only, the bank structure disappears:**
  - n4 keeps 2 latches (210, 319);
  - n3, n55, n165, n26 and others keep 0 or 1;
  - the 2-of-3 pattern has no confirmed support.
- **Withdrawn as unverified:** "bank A of 10 latches with shared enable", the 2-of-3 pairing, and "inputs are local, not bus-fed". Each rested on unconfirmed ends.
- **Still standing:** the four select routes; the green via at (20947, 19575) on instance 413 (t86); n4 as a long spine fed from near a 2x inverter in column 2, with confirmed vias into latches 210 and 319.
- **The real bottleneck is terminal confirmation.** An end only counts if a via is seen, and a via can only be seen where the photos are sharp. Needed:
  - (a) report and use only via-confirmed terminals;
  - (b) for unconfirmed ends, try to continue the track across the band that stopped it (generalise the rail bridge to any narrow bright vertical band, with an image check that the H track is present on the far side).

## Band bridging and via-confirmed graph (2026-12-21)
- **trace86d:** H gaps up to BANDGAP = 60 half-px are also bridged across a narrow bright vertical band. The band must be bright (≥ thr) in ≥ 90% of rows over ±BANDH = 80 rows, for ≥ 60% of the gap's columns.
  - It adds about 40–60 bridges per stitch.
  - The four select routes are unchanged (14 / 15 / 7 / 15 segments), so there is no over-merge.
- **netgraph86:** a net end counts as a cell connection only with a via within VIACONF = 8 px. Other ends go to `unconfirmed`. Cell-seeded graphs take only via-backed pieces. Output: `maps/colsel_netgraph2.json`.
- **Confirmed-only result:**
  - red → t85 638 and t5 640;
  - green → t86 413 (blue's t22 332 and green's t85 297 / t68 419 are unconfirmed);
  - yellow → none.
  - The graph shrinks to 31 nets.
- **Eyeball check of red's two "confirmed" ends** (19154, 16223) and (19163, 17200) (`maps/colsel_red_ends_raw.png`, frames 6,75 and 5,189): both are blurred. No via ring is visible. The track seems to continue across a narrow dark gap.
  - So the loosened via detector (darkest-quarter edge test, counts doubled) is **too permissive to serve as confirmation**.
  - The strict one misses vias at wire ends.
- **The only visually verified select-wire terminal so far:** green's via at (20947, 19575) on t86 413.
- **Needed:** a via classifier good enough for confirmation. Train or calibrate it on hand-checked examples: true vias (green 19575, the n56 crossing and the spine junctions) and false ones (red's two ends, crossings). Use NCC score plus ring and sector tests, and record a confidence per via.

## Via classifier (2026-12-21)
- **Labelled sets** (by eye on stitch crops):
  - `tiles86/via_cands.json` + `via_labels.json`: 102 detector hits and crossings; 36 vias, 57 not, 9 ambiguous. Sheet: `maps/via_label_sheet_junctions.png`.
  - `tiles86/via_cands_end.json` + `via_labels_end.json`: 96 random H-wire ends; 23 with a via pad, 62 not, 11 ambiguous. Sheet: `maps/via_label_sheet_ends.png`.
- **Model** (`tools/viaclf86.py`, weights in `tools/via86_clf.json`):
  - Features: template NCC at the best position within ±12 half-px (about ±10 metal px), plus ring/sector features. Fitted by logistic regression.
  - Leave-one-out at p ≥ 0.7: precision 1.00 on both sets; recall 0.94 (junctions) and 0.91 (ends).
  - NCC dominates: vias 0.84, others 0.50.
  - `viaclf86.py stitch x,y` prints p and the pad position.
- **Wire ends come in three kinds:**
  - (a) a round via pad 5–15 px in from the traced end;
  - (b) a **plain rounded cap with no ring**, about wire-width;
  - (c) a track lost in texture.
  - (b) is common (e.g. 0, 10, 16, 33, 48, 63, 84, 88 on the end sheet).
- **Green's "via" at (20954, 19577) is a plain cap** (`maps/via_green_end_vs_pads.png`: left is green's end, the others are labelled end-vias). p = 0.01. My earlier reading of a "dark ring" in raw frame 4,71 was the cap's dark outline. **Withdrawn.**
- Red's two ends p ≈ 0; blue's and green's other ends p = 0; junction vias p = 0.99; the n56 crossing p = 0.51 (borderline).
- **Result:** none of the four select wires has a terminal with a visible via. Their cell connections are all unconfirmed.
- **Open question: what is a plain cap?** A metal-2 wire cannot end without a via. So either caps are metal-1 wire ends that go down through a contact (invisible from the top; a real pin), or the via is there but not resolved. Telling these apart decides whether caps count as terminals.

## What plain rounded ends are (2026-12-21)
- **Sheet:** 96 H ends that the classifier scored below 0.2 (`tiles86/cap_cands.json`, `maps/via_label_sheet_noviaends.png`).
  - 20 are clean plain caps: 4, 6, 21, 22, 26, 33, 39, 42, 43, 48, 53, 54, 62, 65, 67, 72, 74, 78, 82, 85.
  - 3 were vias the classifier missed: 1, 20, 70.
  - The rest are texture or lost tracks.
- **Position:** all 20 caps are at a column's outer edge, |dx| = 141–184 from the centre (cells span ±190). The lost-track ends are spread over all dx.
- **Edge band:** 18 of 20 caps stop 13–21 metal px short of a narrow continuous bright vertical band (14–18 px wide) just outside them. That band runs along the column edge (for column 4: x 20920–20937).
- **Continuation:** for 14 of 20 caps, no piece of the same track resumes within 90 px past the band, so they are real terminations. 6 might resume (gaps of 27–75 px).
- **Texture:**
  - cap wire body: grain 1.37, brightness 155;
  - wires ending in confirmed vias: 1.29, 144;
  - edge bands: 0.78, 189.
  - So the cap wires look like ordinary H tracks, and the band looks different.
- **Reading:** a cap is an ordinary H track that ends at the side edge of a cell, just inside the band, with no visible via. That is consistent with a cell's edge pin/port. It is not established which layer joins it, or how.
- **The select-wire ends:**
  - green (20954, 19577) is a cell-edge cap (column 4, about −134 after the local correction);
  - the ends at (21221, 18180), (19154, 16223) and (19163, 17200) sit on the right rail (+95..+112): tracks lost at a rail, not terminals;
  - (21111, 18148), (22073, 15845) and (22179, 20905) are mid-cell in blurred areas;
  - (19785, 14724) is in a channel.
- **Next test (registration-light):** for a type with many copies (t85, 33), collect cap positions in cell coordinates (side plus y offset within the cell, flip-corrected). If caps recur at the same few offsets across copies, they are the cell's pins, and their offsets give a pin map from metal alone.

## Edge pins from metal alone (2026-12-21)
- New `tools/edgepins86.py TYPE [null]`:
  - For every copy of TYPE in the stitched area, it takes the H-track ends that run *inward* from the cell's side edge (|dx| 140–186 from the column centre, the cap band).
  - Positions are converted to cell coordinates (flip-corrected; side swapped for horizontal flips) and counted once per copy in 17-px bins.
  - `null` repeats this with 300 random sets of same-height windows in the same columns.
- **Type 85 (15 copies in the stitched area, height about 290):**
  - **left side:** y 34–51 in **10** of 15 copies; y 85–102 in 7; y 17–34 in 6 (probably the same pin as 34–51, smeared);
  - **right side:** y 221–238 in **8**; y 187–204, 255–272 and 85–102 in 7 each; y 153–170 in 6.
- **Null:** the maximum copies in any bin was ≤ 8 in all 300 random sets (mostly 4–6). P(≥ 10) = 0, P(≥ 8) = 0.003.
  - So the type-85 positions are real recurring terminals, i.e. **edge pins**.
  - Candidates: L ≈ 40, L ≈ 93, R ≈ 93, R ≈ 160, R ≈ 195, R ≈ 230, R ≈ 263. That is about 7, plausible for a latch (D, G, GN/enable, Q, QN, maybe reset).
- Type 86 has only 4 copies in the area, too few to test.
- This gives pin positions without acid↔metal registration (it needs only the cell's y span, ±15 px), sidestepping the blocker.
- **Next:** build edge-pin maps for the common types. Then make a pin-level net graph: a net end in the cap band of a cell is assigned to the nearest pin of that type's map. Within a net, the driver is the one output pin, which should be the same pin of a type every time it is used.

## Edge-pin maps for all common types (2026-12-21)
- New `tools/pinmapsall86.py` → `cells86/edgepins.json`. It covers every type with ≥ 6 copies in the stitched area. Pins are bins above the 99th percentile of a per-type null.
- **The null had to be fixed.** Random-y windows ignore the routing grid that real cells are aligned to, so chance looked too low. It showed up as a fake "L y 60" pin in four unrelated types.
  - The null now starts windows at real cell edges in the same columns.
  - The type-85 statistic from the previous section used the flawed null and is superseded.
- **What survives the fair null:**
  - **t328** (INV/BUF high drive, 33 copies): pins L 26 (13) and L 60 (14). Two pins, as an inverter should have: a good sanity check.
  - **t85** (15 copies): only L 42 (10). The right-side 7–8 counts are now within chance.
  - All other types: nothing significant (6–23 copies each).
- **Limiting factor: copies.** Only x 15.4k–23.4k, y 7.2k–22k is stitched and traced, roughly columns 2–8. Columns 0–1 and 9–19 are not stitched; that is over half the cell area.
  - t85 has 33 copies die-wide but 15 here; t149 has 56 but 23 here.
  - Stitching the rest would roughly double the counts and make most types testable.
- Select-wire ends vs pins: none of the four wires ends in a cap band at a mapped pin (green's 297 end is mid-cell, red's 638 end is on the rail). No pin-level attribution yet.

## Whole cell area stitched and traced; edge-pin maps don't generalise (2026-12-21)
- **`tools/stitchall86.sh`:**
  - traced eastA and eastB;
  - stitched and traced northW (x 15.4–19.7k, y 8.6–13.1k), w1n/w1s (x 11.3–15.5k), w2n/w2s (x 7.1–11.4k) and w3n/w3s (x 3.7–7.2k), with n = y 2.8–12.5k and s = y 12.4–22.1k.
  - It took about 11 minutes in total.
  - Origins: `tiles86/stitch_origins.txt`. `followx86.ST` includes them all.
- **Anchor failures fixed:**
  - northW (scale fitted as 1.144) and w1s (archives 4–8 anchored on noise, NCC ≈ 0.15) were re-anchored with the new `anchor50 FIXSCALE=1.0139` (the median of the good regions), with NCCMIN 0.2 for w1s.
  - check50 then gives consistent offsets: w1s (−25, +4), northW (+150, +75). Both were re-traced with corrected origins; w1n also (+10 x).
  - The other regions are within ±10 px.
- **Pin maps over the whole area** (`pinmapsall86.py`, now any cell inside any traced stitch; 62 types with ≥ 6 copies):
  - **All inward ends:** copies roughly tripled (t328 97, t149 55, t85 29), but each type still has at most one "pin", right at the chance limit, and the same offsets (L 60, R 26) recur across unrelated types. That is grid occupancy, not pins.
  - **Clean plain caps only** (`CAPONLY=1`: dark field 6–16 px past the end): only **t85 L ≈ 35–42** is robust (16 of 29 copies vs chance 11). t328 R 60 (22 vs 21) and t307 L 26 (13 vs 12) are marginal. Nothing else.
- **Conclusion:** statistical edge-pin mapping gives one solid pin (t85 left, y ≈ 40) and otherwise does not work. Edge track ends are dominated by grid occupancy and lost tracks; most real pin contacts are not plain caps at the cell edge. Terminal identification is still the bottleneck.

## Second look: the terminals ARE visible (2026-12-22)
Supersedes "terminal identification is the bottleneck", "plain caps have no via", and "in-cell metal is invisible".
- **What was missed:** H wires overshoot their via. The pad sits about 25 px *inside* the rounded cap; the classifier was only searched ±10 px around the cap, and the edge-pin maps counted wire ends, not vias.
- `tools/viascan86.py` (dense scan, 13 stitches, about 1 min) → `tiles86/vias_all.npz`. `tools/viapins86.py` → `cells86/viapins.json`.
- **Port columns:** in nearly every column, vias pile up at about −140 and +145 px from the centre, with almost none over the rails. Their midpoint registers each column in x from the metal alone.
- **Track grid:** pitch 34.90 px (34.84–34.91) in all 16 columns measured. Usable as a y ruler.
- **Pin maps (same grid-aligned null idea, 99%):** 19 of 55 types have pins. t180 6/6 copies at five places; t86 6/6; t149 31/55 (chance 14). `maps/viapins_t180_6copies.png`: six copies look the same, with in-cell metal 1 and contacts visible.
- **Select-wire ends** (`maps/viapins_select_ends.png`):
  - red (19163, 17200): continues over the rail to a via pair in t85 638;
  - green (22179, 20905): via at (22143, 20907), p = 0.98, in t85 297. **Same pin as red** (dx ≈ +52, y 262 / 272 in cell coordinates; `maps/viapins_t85_mean_red_green.png`);
  - green (20954, 19577): via about 25 px in from the cap; the 0.34 score is the classifier failing on this pad style, by-eye reading only;
  - yellow (19785, 14724): not an end; a rounded corner the tracer missed;
  - red (19154, 16223) looks like it continues too; blue (22073, 15845) and green at y 18148 / 18180 are still unread.
- **Not done:** whether that t85 pin is the output (needs the acid overlay); classifier recall on in-cell pads is low; column 16 straddles w2/w3 and is not covered.

## Clean metal pictures of the cells, aligned to the transistor level (2026-12-22)
- `tools/metalcells86.py` → `cells86/metal/tN.npz` + `index.json` (about 1 min). `tools/acidcells86.py` gives the acid1 average in the same frame. `tools/metalsheet86.py` → `maps/metal_cells86.jpg` (all types), `maps/metal_acid_t328_t149.png` (overlay).
- **Result:** 77 types with ≥ 4 copies; 892 of 923 copies used. Split-half correlation ≥ 0.85 for 70 types. Control: *different* types of equal height already give about 0.7, so only values well above that mean anything.
- **What made it work:**
  - x: match each column's supply-rail profile per 500-px block, linear in y per stitch. Residual 0.6 px median. The columns drift 8–17 px along their length. All columns have the rails the same way round.
  - y: **a constant −20 px error** between the acid cell list and the metal. Upright and upside-down copies were displaced in opposite directions, about one track pitch (35 px) apart. Share of copies fitting, by offset: 0.55 at 0, 0.82 at −18, back to 0.59 at −12.
  - Orientation: 90 of the copies needed turning over relative to the acid library (21 of t149).
- **Acid ↔ metal:** hand-marked contacts in t149, t205 and t151 give the same offset, about (dy +1, dx +16..23) in 1.26-scale px; dx is the rail centre vs the acid column centre. Two automatic versions of this test failed first (bad contact detector); an automatic check over all types is still to do.
- **t85 = t328 + t149** (high-drive inverter on the 191-tall cell, joined by one poly wire). It is a composite, not a cell. The pin shared by red and green is in the t149 part.
- **Not settled:** the function of t149. Its red/green strap has a poly (gate) contact right beside the via pair, so that pin may be an *input*. The earlier "latch drives the ROM" reading needs the strap traced first.

## Type 149 read: a D latch with clear; green's driver (2026-12-22)
- Read from the metal and acid averages (positions in `tools/latch149.py`). Left strip: Y-D-CB-supply-C-FB-Y, then CLR in series Y-X. Right strip: supply-D-C-X, X-CB-FB-supply, CLR supply-X. Inverter X → FB; FB also goes to type 328's gate in type 85.
- Ports: D = M2 row with via (308,43) onto poly pad (274,40); C = left port (66,123); CB = right port (418,92) and pads (203,92), (268,118); CLR = right port (418,202).
- Switch-level simulation: all 16 input cases for each N/P assignment give a legal, short-free state. Transparent for C one way, holds the other way, CLR forces one value.
- The 1 inferred link (metal 1 hidden under metal 2) is CB pad to pad; the rest is visible.
- **The red/green pin (dx +52) is D, an input.** Withdrawn: "the selects come from this pin".
- **Green's driver:** type 328 output rows at y 19580 and 19650, column 4 (`look86.py 4 19440 19690`). Its gate poly goes down to the latch at y ≈ 19670–19860.
- Red (19154, 16223): the row reaches a gate pad at (19037, 16220) among others. Input or output not decided.

## 134 latches, registers, data bus; red's driver (2026-12-22)
- `latches86.py` → `cells86/latches.json` (24 s): fit histogram is empty between 0.60 and 0.80. `latchnets86.py` → `cells86/latchnets.json` (4 s). Pin row = template row − 5 px; a row inside the cell counts as one wire.
- Internal check: pairs sharing C 111, CB 124, both 100, chance 1.5. D shared: 26 pairs, 0 in the same register (shuffle mean 4.1, P(0) 0.006).
- 11 latch pairs have one's C on the other's CB, and 4 latches have C = CB on one net: opposite-phase clocks for some, tracer shorts for others (the 4 are certainly shorts).
- **(CORRECTED: green is latch 28, bit 4; see "THE 1986 TEXT PATH".)** **Green** = Q of latch 20 (register R1: 3, 4, 10, 11, 19, 20; latch 2 joins by C only), and D of latch 14. **Red** = Q of latch 26 (8-latch register R0), and D of latch 37. Red's via at (20425, 17027) checked by eye.
- **Prediction that failed:** R1 as the 7-bit character register. Of its outputs only green reaches the ROM; the others stop locally or have no traced wire. Not disproved, just unsupported.
- Blue and yellow: no latch pin on their nets.
- Next: follow the shared D wires to their source (CPUD or RAMD pads), and trace the six word-line drivers' inputs down from the ROM.

## Yellow's corner; follower seeding bug (2026-12-22)
- Yellow: H 14724 → metal-2 jog at x 19785 → H 14793 west, capped at x 18883 in column 6. The row there has diffusion contacts and no gate pad: probably an output. Cell (y about 14780 onward) unread.
- `followx86.py` seeded on a crossing took both wires (it wrongly put yellow on latch 36's D; there is no via at (19843,14730)). It now follows one layer and says so; add H or V to choose. Corners checked by eye go in its `JOINS` list. Finding such corners automatically is still open. latchnets86 output is unchanged.
- Red's second branch, column 6 row y 16223: the row passes a gate pad near (19035,16221), whose poly gates both strips just below the output row at y 16190, but also lies over several diffusion contacts. Latch 26 already drives red, so an input is expected; the cell is not read.

## RAM data bus found; the "column-select" wires are character bits (2026-12-22)
- **Two follower bugs fixed.** (1) Stitches disagree by up to 10 px in x and 16 px in y; `tools/seams86.py` measures every overlap by matching the metal itself (median correlation 0.976 or better) and `followx86.conv` applies it. (2) The follower sampled each wire along the middle of its bounding box, but long wires lean 10-15 px, so it missed joins near their ends. It now samples the true centreline. Both-clock pairs went 100 -> 114 and shared-D pairs 26 -> 49, still 0 within a register (shuffle mean 5.4, P(0) 0.001).
- **Pads:** followed on gime86metal.tif by eye. RAMD0-3 enter from the right at y about 18840/19306, 19670, 20512, 21350; RAMD4-6 from below at x 24656, 23692 (then H 21087 to x 24534, down to column 0), 22815; RAMD7 at x 21890.
- **Bit routes** (buffer output onward): R0 H 18330 -> 18255 across column 1 -> V 23203 up -> H 18150 (latch 3 D). R1 H 20423 -> V 24178 -> H 20845 -> V 23197 up -> H 19866 (latch 20 D). R2 H 20983 -> V 24207 -> H 20810 -> V 23229 -> H 19899 -> V 22663 -> H 20070 (latches 19, 27, 29). R3 H 17910 -> V 24178 up -> H 17382 -> V 23203 up -> H 17171 (latch 2 D). R4 H 21507 -> V 24602 -> H 20777 -> V 23256 -> H 18639 (latch 4 D). R5 H 21262 -> V 23494 -> H 17452 -> H 17240 -> V 21345 -> H 16401, lost near column 4.
- **Error found:** the 2026-12-20 note assigned the interface block's 4 centre slices to column select and the 6 side drivers to word lines, from counting only. The slices' 8 lines run up between the arrays beside the row decoders, so they are word-line bits. Everything called "column select" before this section means these character-code wires.
- The other two bottom inputs: V 21616 -> H 18077 and V 21645 -> H 18112, both into column 4, same cell as green's branches at 18148 and 18180. Red's column 6 cell (row 16223) is a copy, offset 1852 px.
- Prediction to test: the six bottom inputs carry six different RAMD bits (1-6, if the font is indexed directly).
- Next: the wires entering the top of the ROM (y 3000-4700) and the bundle on its left side (x about 19500-19900): glyph row, character bit 0, and the rows 8-11 answer.

## Top of the ROM: pixel outputs, and four column-address wires (2026-12-22)
- **Pixel outputs:** five wires leave the top (x 20205, 21115 | 23100, 23970, 24250), run at y 3090-3210, and go down the left side at x 19530-19650.
- **Column address:** four metal-1 wires at x 19688, 19718, 19750, 19783 (W1-W4) go up the left side into the block between the arrays (x 21400-22400, y 3400-4700). Four wires = 16-way select = glyph row r0-r2 + character bit 0. A fifth wire (metal 2, x 19730 -> H 8280) goes to the bottom drivers: enable or clock, unread.
- **W1:** H 8590 -> V 19800 -> H 8932/8857 across column 6 -> V 18875 -> H 9240 across column 7 -> V 17463 -> H 8921 across column 8 -> V 15733 -> H 9130 to column 9 -> V 14243 -> H 9056 across column 10 -> jog at x 13430 -> H 9087 into column 11.
- **W2:** V 19706 -> H 14098 across column 8 (type 39, instance 840) -> V 16555 -> H 8711 -> V 16015 -> H 8500 across column 9 -> V 15034 -> H 9022 across column 10 -> V 13504 -> H 9122 across column 11 -> H 9085 into column 12.
- **W3:** V 19865 -> H 8967/8893 across column 6 -> V 18169 -> H 9135 across column 7 -> V 17141 -> H 8958 across column 8 -> V 15801 -> H 9060 across column 9 -> jog x 14362 -> H 9092 across column 10 -> jog x 13704 -> H 9158 across column 11 -> H 9122 into column 12.
- **W4:** H 8543 -> V 20254/20242 -> H 19083 -> V 19343 -> H 17270 = the D pin row of latch 38 (column 6); branch H 17409 into column 5 (type 135, unread).
- **Two 4-input NANDs (type 205) join W1-W3:**
  - NAND "b", column 11, instance 1235: inputs 9087 = W1, 9122 = W2, 9158 = W3, 9193 = unknown (left: V 12460 -> H 8980); output 9228.
  - NAND "a", column 8, instance 875: inputs 8888 = output of b, 8921 = W1, 8958 = W3, 8993 = unknown (V 16344, up the main channel); output 8855.
  - b -> a: H 9230 -> V 13839 -> H 8673 across column 10 -> V 14273 -> H 8185 across column 9 -> V 15437 -> H 8887. The same net also goes to H 9166, a 3-input NAND in column 8 (instance 872).
- **Reading:** W1-W3 are decoded as a group, so they are taken as glyph row r0-r2. W4 feeds a latch's D, so it is taken as character bit 0. Both are inferences. Which of W1-W3 is which bit is unknown.
- **Weakest links:** the wires cross tall flip-flop-class cells (W1 in columns 7, 9, 10; W2 in 8, 10; W3 in 7, 10; b -> a in 9, 10) where the metal-2 row is broken up inside the cell. The left and right ends are assumed to be one net. For: three wires enter column 10 on adjacent rows, leave on the same rows, and then meet at one NAND. Against: at least one row clearly has a real gap (column 12, type 190, row 9122: ends at x 11680, restarts at 11825), and in column 9 row 9128 lands on different contacts left and right. The same doubt applies to RAMD1, 2 and 4 in column 1.
- **Not found:** what drives W1-W3 (the row counter), so rows 8-11 are still open.
- Next: read one tall flip-flop cell the way type 149 was read. It settles left/right pins and shows which row is Q, which finds the counter.

## Pass-through rows proved; two glyph-row wires reach their flip-flops (2026-12-22)
- **New tools:** `ffind86.py` finds copies of any stretch of a cell column on the transistor photo, both ways up (about 25 s). `family86.py` averages the copies and counts, for each wire row, how many copies have a wire on both sides, neither, or one.
- **The library split the tall flip-flops differently from copy to copy.** Searching for the stretch itself found 35 copies of one ~390 px flip-flop (32 usable in metal, 26 in acid), a second family of 23, and small ones: 4 copies, all in column 7; 5 copies, all in column 9.
- **Pass-through test, main flip-flop** (rows from the frame top): 82, 117, 151, 187, 396 have a wire on both sides 79 times, neither 79, one side 2. In the "both" copies extra metal also shows inside the cell. These rows are not pins. Pins (stub in every copy): 222, 291, 361, 431, and the output inverter at about 13 and -60.
- **Column 1 cell** (23 copies): RAMD4 row 16 both / 6 neither / 1 one-sided; RAMD2 row 12 / 11 / 0; RAMD1 row 5 / 17 / 1. **The RAMD1, 2 and 4 links hold.** The earlier doubt is withdrawn.
- **Not the counter:** column 7's four cells share controls (V 17615, V 17334), but B's output (H 9803 -> V 18342 -> H 9589) is A's data and A's output (V 18167) is D's data: a chain, not a counter. Column 9's cells share V 14393 and V 14549; W1 crosses one of them on a row with no pin stub.
- **W1 continues:** column 11 NAND -> V 12780 -> H 8388 -> V 10747 -> H 8315 -> V 9981 -> H 8663 -> V 8951 -> H 7996 / V 7698 -> H 8973 -> V 6662 -> **H 9566, ends in column 17 on the double output inverter of a flip-flop** (instance 2094, type 12, y 9494-10141). Column 16: rows 8342, 8972, 9006. Column 17: also row 7259.
- **W3 continues:** H 9119 -> V 10744 -> H 9258 -> V 10220 -> H 9049 -> V 8383 -> H 8903 -> V 6810 -> H 9214 -> V 5258 -> **H 9317, ends in column 18 on the same output of the same cell, upside down** (y about 8830-9390). Column 16: rows 8030, 8135, 8866. Column 17: rows 7434, 8273, 8901. **Weak link:** column 12, type 190, row 9122, where the metal has a real gap (11680-11825) and the count is 15 both / 2 neither / 6 right only. That row may be a pin.
- **W2 continues:** V 11643 -> H 9642 -> V 9704 -> H 9256 -> V 8354 -> H 8729 (column 15 NA04) -> V 7498 -> H 8552 -> V 6233 -> H 8237 and 8938 (column 16). A second via at (8355, 8800) seems to add H 8799, another input of the same NA04. **Driver not found.**
- **False join caught:** the follower ties W2 to H 8098 at x 6233. The metal-2 jog (8098 -> 8203) ends at y about 8215 and the via pad at 8237 is separate (zoom: dark gap at 8222). Not fixed in the tool: the join is inside one traced net.
- H 8098 is the output of a third copy of the flip-flop (column 17, y 7607-8165). It goes to H 8202, column 16, type 151, the same gate as W2 (8237) and W3 (8135). Candidate fourth counter bit.
- **Reading:** W1 and W3 come from twin flip-flops; W1, W2 and W3 meet again at one column 16 cell (type 91: W3 8866, W2 8938, W1 8972 and 9006). This is what a row counter with its next-state logic looks like. The counter is on the left side, columns 15-18, y about 7400-10100.
- **Sources from Craig (via the user):** a GIME block diagram (RAM data into character, attribute and CPU-read latches; "row address" from the RAG block) and https://www.6809.org.uk/twilight/sock/gime.html (FF9C vertical scroll is 4 bits; FF98 selects 1, 2, 8, 9, 10 or 11 lines per row). So expect a 4-bit counter, loadable, with a selectable last row. The three-latch fan-out of RAMD1, 2, 3 and 6 fits the diagram.
- Next: W2's driver and the fourth bit; then the column 16 gates and what the fourth bit does to the ROM's pixel outputs, which is the rows 8-11 answer.

## Wire 2 closed, and a candidate fourth counter bit (2026-12-22)
- **Correction, type 190 row (column 12, y 9122).** The count "15 both / 2 neither / 6 right only" was wrong: a wide vertical strip at the right edge was counted as a wire, and lookalike cells were mixed in. `rowsheet86.py` (new) shows the row in every copy. By eye, in the copies of this cell I could judge: 11 with the wire on both sides, 7 without, none one-sided. The "gap" is the wire looking dim over uneven ground, and it looks the same in every copy that has the wire. **W3's crossing holds.**
- Treat `family86.py`'s counts for other cells with the same caution. The main flip-flop result (79/79/2) also had the extra-metal check.
- Same test on column 13's cell (y 9897-10075, row 9923, 37 matches): every well-aligned upright copy has the wire on both sides or not at all. Pass-through.
- **W2, full route.** (8355, 8800) is a real via and the vertical is unbroken from 8729, so H 8799 is W2. It ties two inputs of the column 15 NA04 together.
  - West: H 8799 -> V 7631 -> **H 9147, column 16, output of a 3-input gate** (instance 1955, y 9042-9154; vias checked at both ends of V 7631 and at (7068, 9145)). Three narrow transistors in parallel and three wide in series: NOR3, if the wide half is P.
  - East: V 8950 -> H 9292 -> V 9614 -> H 9923 across column 13 -> V 12220 -> H 10169 across column 11 (flip-flop row 396) -> V 13212 -> H 9751 -> V 13433 -> H 9613 across column 10 (upside-down flip-flop, row 117) -> V 15004 -> H 8221 across column 9 (row 187) -> metal-2 corner at (16143, 8222) -> down to y 8633 -> via (16347, 8635) -> V 16344 -> H 8993 = **NAND a's unknown input**.
  - The two ends were found separately, so this checks the whole W2 trace. No stitch covers x 15510-19850 above y 8675; that part was read by eye from the half-scale metal photo.
- **The two NANDs:** b = NAND(W1, W2, W3, X); a = NAND(W1, W2, W3, b). So b goes low for all ones with X high, a for all ones with X low (NAND/NOR would swap if the wide half is N).
- **X, NAND b's fourth input:** V 12460 -> H 8980 -> metal-2 jog at x 9704 (missed by the tracer) -> H 9012 across column 14 -> V 8445 -> H 8767 (column 15 NA04, beside W2) and H 7958 -> V 6353 -> H 8586 (column 16), 7119 (column 17), 7364 -> V 5232 -> H 8446 over a tap strip in column 18 -> jog x 4703 -> H 8478 -> V 4635 -> **H 8687, output of a flip-flop in column 19** (instance 2381, type 10, y 8615-9263). A via at (4212, 8687) probably adds V 4212 and H 8337 / 8722.
- That cell matches W1's driver (instance 2094) transistor for transistor, side by side. `ffind86.py` missed it, so its lists are not complete.
- **Reading:** W1, W3 and X come from three copies of one flip-flop in columns 17, 18 and 19, and X shares gates with W1-W3. X is the best candidate for the fourth counter bit. If so, a and b detect rows 7 and 15. Not proven: nobody has read the counter's next-state logic.
- **Open:** why W2 comes from a gate while the others come from flip-flops. A fourth copy (column 17, y 7607-8165; H 8098 -> 8202) feeds a 5-input gate in column 16 (instance 1962) together with W2 and W3. It may be the stored bit behind W2; no link found yet.
- The NOR3's inputs: H 9043 (V 6534: column 16 rows 8064, 8098, 8447, 8764; column 17 row 8342), H 9077 (V 6142: 8237, 8413, 8658, 7051; V 7499: column 15 rows 7889, 8100), H 9112 (V 7249: column 16 rows 7540, 7992, 8377, 8622, 8798; column 15 inverter 7402).
- Next: read the drivers of those three wires, then follow the outputs of NANDs a and b towards the pixel logic.

## CORRECTION: wire 2 comes from a flip-flop; the four counter bits (2026-12-22, later)
The section "Wire 2 closed, and a candidate fourth counter bit" is wrong in two places.
- **(8355, 8800) is not a via.** Beside eight known vias (square pad, round dark centre) it is a ragged smear with no ring. So W2 and H 8799 are different nets. Call the second one N. The two ends "found separately" only confirmed N's route, not that N is W2.
  - What exposed it: with W2 = NOR(P, Q, R), several column 16 gates that take W2 together with P, Q or R could never switch.
- **W2 is joined to H 8098** at (6233, 8222), which was rejected earlier as a gap. The dark line there bottoms at 124; metal-2 stepping over metal-1 edges bottoms at about 75-95, a real gap at 21 (98 on metal-1). The wire's outline also runs on past the H 8202 branch to the pad. It is a step over the end of the metal-1 wire. So the follower was right.
- **W2's driver is the flip-flop in column 17, y 7607-8165.** W1, W2, W3 and X come from four copies of one flip-flop: column 17 (y 9566), column 17 (8098), column 18 (9317), column 19 (8687).
- By the same via standard, (4212, 8687) on X is also only a smear: treat V 4212 / H 8337 / H 8722 as a separate net.
- **Logic read so far** (NAND/NOR as named; they swap if the wide half is N):
  - b = NAND(W1, W2, W3, X), column 11: low when all four are 1 (count 15).
  - N = NOR(P, Q, R), column 16 (output row 9147), goes to NAND a, NAND c and the column 15 NA04.
  - a = NAND(W1, W3, N, b), column 8. **Not W2.** The "rows 7 and 15" reading is withdrawn.
  - c = NAND(N, b, d), column 8 (instance 872, output 9235). d = NAND(a, c), column 7 (instance 775, output 8890).
  - **c and d are cross-coupled: a set/reset latch.** a low sets it; N low or b low clears it. The loop closes on row 20997 (column 8 inverter): V 17343 -> H 20997, continuous -> V 16171/16181/16193 -> H 9202.
  - d also goes to two type 91 cells in column 7 (rows 16607, 21415) and cells in columns 8 and 9 (rows 16950, 17579, 19494, 19948, 20227). Purpose unknown.
  - Q = inverter of W3 (column 17, in 8273, out 8237). P = inverter of a net on V 6266 (column 17, in 8378, out 8342; that net also has H 5723, 7085, 7400, 8692, 7856). R (V 7249) drives an inverter in column 15 (in 7402, out 7367); its own driver is not found.
- **Open:** which of W1, W2, W3, X is which counter bit; V 6266 and R (lines-per-row bits would fit, untested); what the latch does. Rows 8-11 still open.
- **Rule from now on:** call a mid-wire mark a via only if it has the square pad and round centre. `scratch/viatest.py` style side-by-side against known vias before publishing.

## Bit order: it is a ripple counter with a 4-bit preload (2026-12-22)
- **Order: W1 = bit 0, W2 = bit 1, W3 = bit 2, X = bit 3.** Each flip-flop's second output (row k = -2) runs to the same row (k = 15) of the next. Row k is out +/- 34.9k from the main output, inside the cell.
  - W1: 9494 -> V 5711 -> H 7575 (W2's k = 15; also H 7225).
  - W2: 8167 -> V 5527 -> H 8795 (W3's k = 15; also H 7329, 7154).
  - W3: 9386 -> metal-2 jog (4700, 9405) -> H 9421 -> V 4633 -> H 9213 (X's k = 15).
  - All vias pass the side-by-side check. The four cells share no clock wire, so k = 15 is read as the clock of a ripple counter. The cell's transistors are not simulated.
  - Bit 0's k = 15: H 10086 -> V 5345 -> H 11062, column 18. That is horizontal sync, inverted (see "THE MODULES ARE JOINED").
- **Preload.** Rows k = 8 and 9 are separate wires per bit, each from its own gate in column 18 or 19. All eight gates share one input, V 4664 (ten vias checked): "load".
- **The other gate inputs come from latches 129-132, column 19.** 130 -> bit 0 (V 4479), 132 -> bit 1 (V 4186), 129 -> bit 2 (V 4729), 131 -> bit 3 (V 3811). The four share CB (V 3749).
  - The complements come from small inverters, e.g. column 19 at 9454 (in, from 130) / 9490 (out) -> V 4729 -> 9806.
  - Probably the vertical scroll register (FF9C, 4 bits). Not proven: the D wires are not traced to the CPU data pads. If right, 130, 132, 129, 131 must take D0, D1, D2, D3. That is an independent test of the bit order.
- **Two merges by the follower:** V 4764 breaks between 9003 and 9037, V 4729 between 9456 and 9490. Each is two wires on one track (seen in the crop).
- **Reading the gates with this order:** b goes low at count 15. a needs bits 0 and 2 both 1 and count not 15, so rows 5, 7 or 13, further limited by V 6266 = 1 and R = 0.
- **Rows 8-11:** the ROM sees bits 0-2 only, so by itself it would repeat rows 0-3. What is open is whether logic using bit 3 blanks them.
- New tools: `cellnets86.py` (nets on the rows of a cell), `viatile86.py` (claimed vias side by side).

## CPU data bus found, D0-D7; the scroll-register test fails on one bit (2026-12-22) — D2 AND D4 ARE SWAPPED HERE, see next section
- **Path:** each CPUD pad sends three wires into the 8-slice block at (16400-19500, 3090-3650). Traced by eye, 24 wires with none left over, slices left to right are D7..D0.
- D7 and D6 leave the block to the left. D5-D0 enter the palette memory (columns fed from the top: 17105 = D5, 17240 = D4, 17375 = D3, 18425 = D2, 18290 = D1, 18145 = D0), run through it, and leave at the bottom as the register bus. Five rungs at y 8290-8400 plus one jog join each left column to its mirror on the right.
- **Bus wires, for naming any latch's data bit** (x on metal 1, y about 8700): D0 18631, D1 18256, D2 18311, D3 18561, D4 18528, D5 18717. D6 is V 15607 (via at 15622, 3858); D7 is V about 15717 (via at 15717, 3895).
- **The test.** Prediction written down first: latches 130, 132, 129, 131 (counter bits 0-3) take D0, D1, D2, D3. Result: **D0, D1, D4, D3.** Three match, bit 2 does not.
  - Bit 0: V 5556, H 14515, V 6086, H 6912, V 7831, H 5901, V 11616, H 10691, V 12649, V 13726, V 14633, V 16278, H 9866, V 18631.
  - Bit 1: V 4700, V 6283, H 7855, V 7701, V 9738, V 11357, V 12332, H 15791, V 13822, H 13069, V 14258, H 16459, V 16460, H 10774, V 18256.
  - Bit 2: V 4191, H 4813, V 5290, H 14165, V 6132, H 13888, V 7230, H 13638, V 8906, H 12909, V 10095, H 10867, V 10710, H 14177, V 12735, H 17642, staircase to H 17539, V 13851, H 14046, V 14385, H 15446, V 16606, H 15314, V 17727, H 9658, V 18528.
  - Bit 3: H 5619, V 6436, H 12912, V 7586, V 8387, V 9582, V 10820, V 12705, V 13590, H 17713, jog to H 17749, V 14377, H 17577, V 15528, H 17231, V 17701, H 9030, V 18561.
  - Bit 2 rechecked: all its joints on the full photo, every straight run for breaks, and both doubtful column crossings against other copies (type 186: both sides or neither in every copy; type 21: 4 copies, all both). V 4729 is unbroken from latch 129 down to 9456.
- **Reading:** four latches loading a counter from D0, D1, D3 and D4 is not a plain D0-D3 register. So "FF9C" is not supported as stated. Either the register is something else, or bit 2's source is still misread somewhere. Swapping the slice order does not rescue it: the D2 slice is not used by any of the four. The counter's bit order rests on the ripple links, not on this test.
- **Traps met:** at column 10 rows 18727 and 18762 are different wires (I joined them, which gave a false D6 for bit 3). The west stitches are shifted sideways up to 50 px near y 13700-14010; use g2 there. go/cellnets can merge two wires on one track.
- Next: name the data bit of all 134 latches from this bus. The pattern of bits in each register should identify the registers, including this one.

## CORRECTION: D2 and D4 were swapped; 110 of 134 latches labelled; the preload register is D0-D3 (2026-12-22)
- **The error.** Just below the palette memory two wires overlap at x 18318, y 8490-8570. On upper metal, D2's line comes down x 18318, takes a staircase right along H 8593 and drops through a via at (18525, 8593). On lower metal, D4's line comes from the via at (18598, 8493), runs left along H 8493 and turns down beside it. I had followed the wrong one of each. **Correct: D2 = V 18528, D4 = V 18311.** The other six are unchanged. The pinout was rechecked against the schematic (pin 12 = CPUD0 ... pin 19 = CPUD7).
- **How it showed up.** After labelling, three separate registers held exactly "D0, D1, D3, D4". With the swap all three are D0-D3 and no register gets worse. The swap was then confirmed in the photo.
- **The preload register now passes the test.** Latches 130, 132, 129, 131 (counter bits 0-3) take D0, D1, D2, D3, the prediction written down before tracing. So it is very probably FF9C, the vertical scroll register. Caveat: two other registers are also D0-D3, so it is the loading of the row counter that singles this one out.
- **Second bug, fixed:** `latchnets86.py` used a -5 px row offset for every latch. It is -5 for flip 1 and +5 for flip 0 (Q and Q2 stay at -5). D, C, CB and CLR now have a wire on all 134 latches (was about 90), and the clock groups grew to full registers.
- **Tools:** `busbits86.py` labels the latches (`cells86/latchbits.json`, 5 s); `registers86.py` lists the bits per clock group.
- **Result: 110 labelled, 24 not.** 74 on the CPU bus: 66 by an eye-checked wire, 7 through same-row column crossings (all five D6, two of the D5), 1 by eye (latch 71 = D3: the tracer joins its bar to a D4 wire that ends at a via at x 12755). 36 on the RAM side. No wire carries two bits, and **no register has the same bit twice**.
- **CPU-side registers** (shared clock; "?" = unlabelled):
  - 8 bits: 59, 69, 73, 71, 85, 86, 62, 63 = D0-D7 complete.
  - 8 latches: 126 D1, 124 D2, 114 D3, 118 D5, 115 D6, and 117, 121, 125 = ?
  - 7 latches: 123, 127, 122 = D0-D2, 119 D5, 105 D6, 106 D7, 120 = ?
  - 77, 79, 81, 76, 78, 82 = D0-D5. 97, 98, 103, 100, 111, 99 = D2-D7. 95, 96, 90, 89, 91 = D2, D3, D4, D5, D7. 104, 110, 113, 112 = D2, D4, D6, D7.
  - 67, 58, 52, 68, 49 = D0-D4. 53, 54, 61, 72, 60 = D1-D5. 84, 93, 83 = D3-D5. 47, 48 = D4, D7. 133, 128 = D0, D2.
  - Three D0-D3 registers: 74, 88, 87, 75; 108, 109, 94, 107; 130, 132, 129, 131.
- **RAM side:** three 8-latch registers share one wire per bit: 3 20 19 2 4 12 11 10; 31 32 27 15 40 18 17 24; 30 33 29 26 28 34 21 25 (R0-R7 in order). That matches the three RAM-data latches on Craig's diagram (character, attribute, CPU read). R5 (12, 18, 34) and latch 31 are by elimination; R7's route to 10, 24, 25 was rechecked.
  - Second stage, one latch each from the first register: 9 14 5 8 6 13 16 7 = R0-R7. From the third: 38 = R0, 37 = R3, 45 = R6, 43 = R7; 39, 41, 44, 46 are not settled.
- **Not labelled (24):** 0, 1, 22, 23, 35, 36, 39, 41, 44, 46, 50, 51, 55, 56, 57, 64, 65, 66, 92, 102, 117, 120, 121, 125. Many are probably fed by logic, not a bus.
- **Tried and rejected:** letting a wire cross a whole column on the same row (up to 330 px) labels more latches but gives wires carrying six bits at once. The limit stays at 80 px.
- **Lead for lines per row (FF98 D0-D2), not a finding:** latches 133 (D0) and 128 (D2) share a clock in column 19 beside the row counter; latch 116 (D1) is in column 17 but its clock goes to a different net. The tracer also ties the 133/128 clock to D1's vertical at (4704, 6209); that is a mark on a crossing, not a via.
- Next: find FF98's lines-per-row latches and follow them to V 6266 and R, then what counter bit 3 does to the pixels.

## FF98 found; six latches in column 16; what feeds V 6266 and R (2026-12-22)
- **Column 16 has at least six more type-149 latches** (`tools/latches16_86.py` -> `cells86/latches16.json`; each checked on the transistor photo). C rows 6350 (D5), 6945 (D0), 12940 (D3), 18810 (D0), 19265 (D3), 19580 (D1). Total now **140 latches, 116 labelled**. Not covered by the bus search: a latch in column 16 whose register or data wire is not already known. Columns 0 and 1 are still unsearched.
- **FF98 = column 16 latch at 6945 (D0), 116 (D1), 95 (D2), 96 (D3), 90 (D4), 89 (D5), 91 (D7).** Bits D0-D5 and D7 with D6 missing is FF98's documented layout (LPR 0-2, H50, MOCH, BPI, BP), and no other video register has it. So **lines per row = the 6945 latch, 116, 95**.
  - The link between the two halves is a pass-through of latch 110's cell (column 15): C on rows 6912/6915, CB on 6878/6879. Test over all 134 latches: template rows +140 and +175 carry a wire on both sides (62 and 65 cells) or neither (54 and 54); the one-sided cases checked by eye (12 of 33) all end or turn outside the cell. Same for this one.
- **A full 8-bit register:** column 16 at 18810 (D0), 19580 (D1), 104 (D2), 19265 (D3), 110 (D4), 6350 (D5), 113 (D6), 112 (D7). Probably FF90 (its D7 is COCO), because D7 selects between a lines-per-row bit and something else. FF9D, FF9E, FF9F and FF95 are also 8 bits wide, so not proven.
- 123, 127, 122, 119, 105, 106 gain D3 (12940); 120 is then D4 by elimination.
- **Latch outputs (names swapped for flip 1, see the next section):** from the output stage, Q2 follows the D input and Q is its inverse (two inverters: Q's gate is on FB, Q2's on X). This is relative to the wire at the D pin; whether the internal bus is inverted against the pads is not known.
- **V 6266 is a 2-to-1 selector** (column 16, rows 5478-5864): V 6266 = A if S = 1, else B. S = latch 112 Q2 (D7).
  - A = NOT latch 95 Q2 (FF98 D2), through the column 15 inverter 6074 -> 6038.
  - B = the wire V 7894 = H 5025/5029 = V 8362 = H 4680 = V 9766, a long net with many loads. Its driver is not found. The column 15 inverter 5025 -> 5060 makes NOT B on V 7569.
- **R (V 7249) = NAND(t1, t2, t3)**, column 16, output row 7540:
  - t3 (row 7503, V 7500, row 7365) = NAND(S, x); x (rows 7330, 7260) = NOT latch-6945 Q (FF98 D0). So R is high when S and x are both 1.
  - t1 (row 7435) = output 6772 of a wide gate on V 7460, V 7502, V 7336, V 7569, V 7311. t2 (row 7470) = output 7296 of a gate in column 15 on V 8987, V 7534, V 7569, V 7311. These inputs are not traced.
- **So two of the three lines-per-row bits steer N = NOR(NOT V 6266, NOT W3, R)**, the term that sets and clears the c/d latch at the row counter. D1's (116) use is not traced.
- **Open:** polarity (does S = 1 mean COCO set or clear?), B's driver, t1 and t2, and what the c/d latch and counter bit 3 do to the pixels. Rows 8-11 are NOT answered.
- `busbits86.py`: a same-row column crossing is now only allowed when the gap edge is within 170 px of the column centre (was 230), so it cannot jump two capped ends. Labels unchanged. A false link of latch 108 to V 6266 (capped gap at 7231/7247) was caught this way and never published.
- New tool `acidmetal86.py`: transistor photo and metal side by side for any column, with y marks.

## Lines-per-row decoder read; the "W3" net was two wires (2026-12-22, later)
- **CORRECTION, merged wires.** At x 6812 two metal-1 wires share a track. The upper one ends at the via (6812, 8866), the lower one starts at the via (6812, 8900); there is no metal between them (zoom of the full photo). Row 8900 also has a capped gap between the vias at 6780 and 6812, so H 8901 west of it is a third net (V 6779).
  - Lower wire = W3, counter bit 2 (flip-flop column 18 -> V 5258 -> H 9214 -> V 6812 -> H 8901/8903 -> ROM). Unchanged.
  - Upper wire = **L1** (V 6809: H 7434, 8030, 8132, 8273, 8866). So "Q = NOT W3" above is wrong: **Q (V 6142) = NOT L1**, by the column 17 inverter 8273 -> 8237.
- **CORRECTION, latch outputs.** In `latches.json` the names Q and Q2 are swapped for flip 1 latches: rows are D-210 (inverse output) and D-280 (true output), and flip 1 lists them the other way round. So S = NOT latch 112's data, and A = latch 95's data in true sense.
- **CORRECTION, two gate types.** The cells with a poly loop in the narrow half are plain NANDs. Averages of 19 and 15 copies show the series end strapped to the output row. 5 inputs: rows y, +35, +70, +105, +140, output +175 (column 15: 7122-7262, out 7297). 4 inputs: output y, inputs +35 ... +140 (column 15: out 6529, inputs 6563-6667). So t1 and t2 below R are NAND5, and row 7311's wire (V 7311) is an input of both.
- **The three code wires:** L2 = V 6266, L1 = V 6809 (upper), L0 = R = V 7249. L2 and L0 come from FF98 D2 and D0 when S = 1. **S = 1 when bit 7 of the 8-bit register is 0**, which fits FF90 COCO = 0 (CoCo 3 mode). L1's driver (H 7434 into column 17) and its link to latch 116 are not traced.
- **The decoder.** Seven NANDs feed one NAND8 (column 15, inputs 8344, 8379, 8414, 8449, 8486, 8521, 8556, 8588, output 8625; 8379 and 8486 are the same wire). `tools/lprdecode86.py` evaluates it:
  - 000: always. 001: bit 0. 010: bit 1. 011: bit 3. 100: bits 3 and 0. 101: bits 3 and 1.
  - First count at which each fires: 001 -> 1, 010 -> 2, 011 -> 8, 100 -> 9, 101 -> 10. **All equal the documented lines per row.** 111 has no term (documented: no limit). 000 fires at once (documented: 1 line).
  - (CORRECTED, see "HOW A ROW STARTS IS READ": 8344 is the NAND8's OUTPUT and 8625 = 8659 its eighth input, from the count-11 NAND4.) 110 (11 lines) must use the last input, row 8344 = V 7433 = column 16 row 9494, a tall cell that is not read. N = NOR(P, Q, R) is now exactly "code = 110", and the column 15 NAND4 (inputs 8695 bit 0, 8729 bit 1, 8767 bit 3, 8799 N) fires at count 11, so 110 is handled by its own path. The link from that NAND4 to row 9494 is not traced.
  - This also confirms the counter's bit order independently of the ripple links and the preload.
- **Legacy side:** t1 = NAND(NOT u, NOT v, V 7336, NOT B, V 7311), t2 = NAND(u, v, V 7534, NOT B, V 7311), with u = V 7860 and v = V 8987. So in CoCo 1/2 mode the code comes from other mode bits. Sources of u, v, B not traced.
- **Counter bit 3's loads, as far as traced:** the decoder terms for 011, 100 and 101, the count-11 NAND4, NAND b (count 15), and a wide NAND in column 17 (inputs include 7050 NOT L1, 7085 L2, 7119 bit 3; output row 7225). No load found so far goes straight to the pixel path. The tracer can miss branches, so this does not show that rows 8 and up are unblanked. **Rows 8-11 are still open.** The column 17 gate and the c/d latch (active only for code 110) are the places left to look.
- Also open: whether the row ends at the count itself or one line later (the counter's reset is not read).

## Underline-row decoder read; first Verilog (2026-12-22, later still)
- **The column 17 wide gate is not a blanking gate. It is part of the underline-row decoder.** CORRECTION: row 7225 is an input (NOT bit 0, V 5711 runs on to the flip-flop's inverse output at 9494), not the output as written above. The output is row 7013.
- Three NANDs feed a NAND3 (column 17, inputs 8412, 8447, 8482, output 8517):
  - out 7013 -> V 5681 -> 8447: 7050 NOT L1, 7085 L2, 7119 b3, 7154 NOT b1, 7190 NOT b2, 7225 NOT b0. Code 10x at count 8.
  - out 7469 -> V 5651 -> 8412: 7259 b0, 7294 NOT b2, 7329 NOT b1, 7364 b3, 7399 L2, 7434 L1. Code 11x at count 9.
  - column 16, out 8726 -> V 6466 -> 8483: 8764 NOT L2, 8798 L0, 8833 NOT b3, 8866 L1, 8901 b2, 8935 b1, 8972 and 9006 b0. Code 011 at count 7.
- So the marked row is 7, 8, 8, 9 for LPR 3-6, the same rows VCC uses for its underline. LPR 7 gives 9. LPR 0-2 never mark a row. "Underline" is named from that match; the attribute bit has not been traced to it.
- **Where it goes:** H 8517, V 6114, H 9182, V 7248, H 9322, a jog at x 9983, H 9436 across column 13, via at x 10738, V 10745, H 9574, a jog at x 12462, H 9681 (WRONG FROM HERE, see the next section: the wire passes over this gate) into a mixed gate in column 11 (rows 9576-9681; other inputs 9611 and 9646). That gate's output (9576) runs H 9576, V 14239, H 9510 across column 9, V 15796, H 11121 into a cell in column 8 that looks like a flip-flop. **The mixed gate's function is NOT read.**
  - The tracer merges two wires on row 9435: separate vias at x 10738 and x 10772, visible on the photo.
- **NOT b3** (column 19 row 8617) has one load found: the underline NAND in column 16. So neither polarity of bit 3 has a load on the pixel path so far. The tracer can miss branches, so this does not show that rows 8 and up are unblanked. **Rows 8-11 are still open.**
- **Hypothesis only, c/d latch:** if a code-110 row starts at count 15 and then runs 0-10, d is 0 for the first 6 lines and 1 for the last 6, which would be the lower half of a 12-line semigraphics cell. Loads of d: column 7 rows 16607 and 21415; via the column 8 inverter 20997, column 8 rows 16950 and 17579; column 9 rows 19494, 19948, 20227. None of these cells is read.
- **First Verilog:** `verilog/gime_rowdecode.v`, the row-end and underline decoders, gate for gate. `verilog/check_rowdecode.py` compares it with `tools/lprdecode86.py` in yosys: 128 of 128 cases agree. That checks the transcription, not the photo reading (both come from the same reading). The independent support is that the results match the documented line counts and VCC's underline rows. The code-110 row end and the counter itself are left out because they are not fully read.

## ROWS 8-11 ARE BLANK: counter bit 3 clears the pixel shift register (2026-12-22, night)
- **Answer: on text rows 8 and up the glyph pixels are cleared.** The pixel shift register's clear is NOR(counter bit 3, reset). The ROM is still addressed with rows 0-3, but nothing of it is shown. The underline is added later, so it still shows on row 8 or 9. Read from the die, not yet confirmed on a CoCo 3.
- **Bit 3 to the clear:** column 11 row 9193 (input of NAND b, both sides) -> V 13181 -> H 9264 -> across column 9 on row 9267 -> H 9270 -> V 16314 -> H 11856 -> **NOR2 in column 8** (output 11820, inputs 11856 and 11891; 14 copies averaged). Output 11820 = V 17328/17337, one shared pin on every flip-flop of the shift register.
- **Other NOR input:** 11891 = V 17048 = output 12414 of an inverter whose input, row 12448, is the net on the CLR pins of latches 47, 49, 52, 53, 54. Those clears are active low (type 149), so 12448 is a reset, low when active, and the shifter's clear is low when active too.
- **Glyph path, read end to end:**
  - ROM pixel wires, y 8390, left to right x 19528, 19559, 19591, 19621, 19651 = p1-p5. Each lands on the same pin (row +105, load input) of a 2-to-1 mux: p1 column 7 row 10671, p2 column 6 row 9972, p3 column 6 row 9832, p4 column 6 row 10220 (corner at x 19362), p5 column 8 row 10041. No gate in between.
  - The mux (22 copies averaged): row +70 select, +105 load input, +210 other input, +244 output, +140 and +175 pass straight through (+140: 18 both, 4 none, 0 one-sided).
  - Shift: mux p2 (output 10113) -> D 11509 of a column 7 flip-flop (output 11929) -> mux p1 (output 10812) -> D 10879 of a column 8 flip-flop (output 11298) -> mux at 11611-11787 (load input 11752 = V 16344, not from the ROM) -> D 11440 of a column 7 flip-flop, output 11022 = **P**. All selects are one net (V 18870/18875, V 17108).
  - Flip-flop pins from the output row: +207 clear, +277 and +349 clocks (complementary pair from the column 8 inverters 11995 and 12031), +418 D.
- **The ROM has no enable.** The "fifth wire" noted earlier (metal 2, x 19730, H 8280) is a power rail: it comes from H 3278, V 22440 and a dense via strap on the supply ring at y 2320-2550.
- **Foreground/background decision** = column 4 NAND5, output 17062, inputs:
  - 16890 <- column 3 NAND3 (NOT B, P, E); 16923 <- column 4 NAND4 15877 (P, C, F, B); 16996 <- column 4 NAND2 17133 (P, V 20395);
  - 16961 <- column 3 NAND4 16469 (NOT B, A, underline, E); 17029 <- column 4 NAND5 16293 (underline, F, A, B, C).
  - **A = latch 16**, already labelled second-stage RAM bit 6 = attribute bit 6, the documented underline enable. That confirms both the underline decoder's name and the latch label.
  - B = V 21844, C = V 20511, E = V 22541, F = V 20907: not named (blink and mode bits are likely).
- **CORRECTIONS to the previous section:**
  - The column 11 cell at 9576-9681 is an OR2 (out 9576, inputs 9610, 9646), and the underline (row 9681) only passes over it. The underline goes on: H 9963 (column 10) -> H 9969 (columns 9, 8, 7) -> jog x 18270 -> H 10008 (column 6) -> V 19835 -> H 10148 -> V 20338 -> H 16119 (column 4) -> V 21881 -> H 16401 (column 3).
  - "Neither polarity of bit 3 has a load on the pixel path" was wrong: the tracer stopped at NAND b, and the wire leaves the cell on the other side.
- **More shared tracks split by eye:** x 20338 at y 16122/16158; x 21400 at 16961/16996; x 18163 at 10078/10113; x 18342 at 9696/9730.
- **Weakest points:** (1) the crossing of column 9 on row 9267: only 4 copies of that cell, though all 4 have a wire on both sides; (2) "cleared" means background: taken from the reset reasoning and from what makes sense, not from the flip-flop's transistors.
- `verilog/gime_textpixel.v` holds the clear and the foreground decision.
- **VCC:** its 12-row font is already blank on rows 9-11. Only code 0x00 (C cedilla) and its copy 0x80 have ink on row 8 (0x08). The ROM's last row for it is row 7, so on the chip row 8 is blank.

## Text pixel gate: blink named, attributes on/off (2026-12-22, night)
- **B (V 21844) = true output of latch 7 = second-stage RAM bit 7 = attribute bit 7, BLINK.** The track at x 21843 holds two wires: the upper one ends at the via (21843, 17418) into latch 7's row 17414; another starts at y 17453. The tracer had merged them.
- **F (V 20907)** = column 5 row 13819, a large buffer (13760-13835) on a flip-flop just above it (13390-13740). Used as the blink on/off phase. **(Clock traced since: the timer, divided by four. See "THE BLINK CLOCK IS THE TIMER".)**
- **X (V 20395) = NOT C (V 20511).** Column 6 rows 15805-15908 is a large inverter: C in on 15805, X out on 15908 -> V 18544 -> H 16014 -> V 19413 -> H 16221 over column 5 -> V 20395.
- So C reads as "attributes on" and X as "attributes off": X passes the bare glyph pixel, C is needed for blinking characters. Named from use, not from a driver.
- **C's route west:** H 15805 -> across column 7 -> H 15797 -> V 15393 -> H 9756 across column 9 -> V 14425 -> H 9545 over the column 10 flip-flop -> V 13212 -> column 11 rows 8565 (inverter input) and 9020 (NOR2 input). Every end read so far is an input or a crossing. Driver not found; column 9 row 9756 and column 4 row 20975 are the ends not read.
- **E (V 22541):** loads in columns 0-4, among them inverter input column 1 row 18326 (NOT E = row 18291, V 23740), then H 18329 -> V 24455 -> column 0. Driver not found. E enables the non-blinking terms, so it should follow C in attribute modes, but no link has been read.
- **More pixel gates:** column 4 NAND4 17517-17657 (V 20481, V 20640, P, X -> 17657) and NAND4 18250-18391 (C, P, 18356, 18391 -> 18250). Not followed.
- **False joins split on the photo:** x 19651 at 16017/16052 (C above; the lower wire goes to columns 5-7), x 21843 at 17418/17453.
- Checks on the Verilog: with attributes and E on, fg = (glyph OR underline-enable AND underline row), gated by the blink phase only when bit 7 is set; with both off, fg = glyph.

## C and E are one wire, driven from a flip-flop that appears to toggle (2026-12-22, night)
- **C = E.** V 22541 -> via (22541, 20770), missed by the tracer -> H 20767 across column 3 -> V 21362 -> H 20976 across column 4 -> V 20511. Correction to the previous section: they are not two enables. E also feeds a column 0 NAND3 (via (24450, 15500), H 15509).
- **Driver of C: the column 13 inverter, input 10723, output 10762.** C ... V 13212 -> column 11 row 9367 (input) -> V 12689 -> H 10481 over the column 12 flip-flop -> via (10933, 10483) -> V 10933 -> H 10762.
- **Its input NC (= NOT C)** has other loads: column 15 NAND2 (10756), column 16 inverter (10858), and D of latch 66 (column 11 row 6192).
- **NC's route to its driver:** H 10655 -> V 12662 -> H 6192 -> V 13674 -> H 6263 over columns 10 and 9 -> V 16083 -> corner at y 8635 -> V 16284 -> H 8818 over columns 8, 7 and 6 (tap strips) -> via (19256, 8823) -> metal-1 jog -> via (19278, 9000) -> H 9000 -> V 19894 -> H 8825 over column 5 (tap strip) -> V 20323 -> H 12811 = output of a column 4 buffer (12660-12810; input 12670, read as non-inverting).
- **Buffer input:** H 12670 -> V 21856 -> column 3 row 12531 (inverter input) -> V 22293 -> H 12462/12466 over column 2 -> V 23639 -> column 1 row 12150 (input) -> V 24621 -> column 0 row 12887 (input) and **row 13658, main output of a flip-flop (column 0, 13573-14231).**
  - The column 2 crossing: row 171 of that cell has a wire on both sides in 23 of 29 copies, on one side in none.
- **The flip-flop has four outside connections:** inverse output 13584 (V 24250), output 13658, clear 13866 (V 24443), clock 14109 (V 24617; the row feeds an inverter whose output runs down both sides of the cell). No D stub. It is the same shape as the row counter's bits, and the VTI library has a TF02, "toggle flip-flop w/clear". So it is read as dividing its clock by two. Not simulated from its transistors.
- **Clear** (V 24443) also reaches other column 0 rows (11626, 12292, 13271, 14776) and, across column 1 row 14495, the net that clears latch groups L0 and L1: reset, by its loads.
- **Clock:** V 24617 -> H 15091 over column 1 -> V 23720 -> H 15256 over the column 2 flip-flop -> V 22727 -> H 15320 over column 3 -> **column 4 NAND2, output 15320, inputs 15285 and 15354.** The inputs are not named (15285 -> V 21343 -> row 15215; 15354 -> V 20456 -> H 9938 -> V 19787).
- **"Attributes on/off" is withdrawn as the name of C and X.** A mode bit would come from a register latch, not from a flip-flop that toggles. C is 1 after reset. What the pixel gate does with C is unchanged. The name waits for the clock NAND2.
- **False join split on the photo:** x 12689 at 10485/10517 (C is the upper wire; the lower one runs 10517-11112).
- **Metal-2 jogs the tracer missed:** x 10965 (10723 -> 10650), x 8979 (10723 -> 10758), x 7856 (10756 -> 10861).
- Verilog: en_e and attr_en merged into en_c.

## C is a timing signal derived from the crystal clock, not a mode bit (2026-12-22, late)
T = the column 0 flip-flop (13573-14231) whose output is NC. F1 = column 1 flip-flop 12137-12795, F2 = column 1 flip-flop 13043-13701. All three are the same double-output, no-D shape, cleared by the reset net.
- **T's clock = NAND2(A, B), column 4, output 15320.**
  - **WRONG (see the next section): B = reset.** Row 15354 -> V 20456 -> H 9938 over column 5 -> H 9765 over columns 6 and 7 -> metal-2 jog x 17519 -> H 9657 over column 8 -> V 16401 -> corner (16400, 8545) -> V 16200 (metal 1, passing under a metal-2 corner at y 7310) -> H 3650 and H 3303 at the top -> H 3298: the clear net of latches 50, 55, 56, 57, 64, 66.
    - Crossings compared with copies: column 6 (23 of 29 both sides), column 8 (6 of 7), column 7 (only 4 copies, 3 both sides, 1 right only).
  - **A = NOR2(A1, A2)**, column 4, inputs 15146 and 15181, output 15215. The via at (20939, 15215) belongs to a different wire.
  - **A1 = inverse output of F2** (13688 -> V 23720 -> H 14381 -> V 22800 -> H 14451 -> V 21913 -> H 15147). **A2 = inverse output of F1** (12779 -> V 23427 -> H 12675 -> V 22770 -> H 13891 -> V 21583). So A is high when F1 and F2 are both 1.
  - A1 and A2 also feed two column 4 NOR4s (14727-14867 and 14936-15079). (First written as NAND4s; the series transistors are on the P side.)
- **CK = V 24525**, output 10859 of a chain of inverters in column 0 (10675-10900). Input row 10684 -> metal 1 -> V 25450 -> H 10240 -> the pad circuit of the pad at y 9950, EXTAL on the pad map: the oscillator, 28.636 MHz on a CoCo 3.
  - The pad at y 9950 has output drivers fed from the small circuit of the pad at y 9100 (XTAL on the pad map). Electrically 9100 looks like the oscillator's input and 9950 its output, the reverse of the pad names. Not checked further; CK is the oscillator either way.
- **CORRECTED LATER: F1's enable is F2's output, not L; F1 = CK/4, T = CK/8 (see "The dot clock is read").** Original text follows.
- **F2's clock** = NOT CK (column 1 inverter, 13027 -> 13060). **F1's clock** = NAND2(CK, L) (column 1, 12885/12955 -> 12920).
- **L is a set/reset latch:** column 0 NAND2 (12887 = NC, 12955 = L -> 12924) and column 1 NAND2 (14143 = 12924, 14214 -> 14179 = L). Row 14214 low sets it; NC low clears it. Row 14214 = V 23637 = row 14843, the inverse output of another column 1 flip-flop, not traced.
- **Idealised simulation** (no delays, scratch only): NC stands still until row 14214 goes low, then for most start timings runs at CK/4 = 7.16 MHz. Some timings behave differently, and which clock edge toggles the cell is not known, so the start behaviour is NOT established.
- **What follows:** C changes at pixel-clock rates. It cannot be a mode bit. **Problem to solve:** if C alternates, the pixel gate passes the bare glyph while C = 0, so underline and blink could only show if the gate's output is sampled while C = 1. Check what takes column 4 row 17062 and what clocks it.

## CORRECTION: B is a latch clock, not reset; where the pixel gate output goes (2026-12-22, night, later)
- **B is not reset.** At the nested corners (16040-16460, 8440-8840) I took the wrong vertical. Read again at 5x: V 16403 <- H 8553 <- **V 16173** (not 16200) -> via (16173, 6584) -> H 6580 over a tap strip in column 9 and a pass-through row of the column 10 mux -> jog x 13273 -> H 6473, column 11: **the input of a large clock driver** (6300-6610) whose output 6610 = V 13510 is a clock wire of latches 50-57 and 64-66.
  - Those latches have no CPU data bit. Latch 66 stores NC. So B clocks a group that stores state of this logic, and it also gates T's clock. B's driver is not found (column 4 row 15634 is an unread end).
- **NC's corner is right** (V 16080 -> H 8635 -> V 16284). Every vertical on the path C ... T was drawn as a strip and checked for two wires on one track: none found.
- **False join on P's track, x 20363 at 17098/17131.** The glyph pixel P ends at 17098. The lower wire starts at 17131 (column 5) and is a different net: **J**, joined through NAND rows 17587 and 18320 to V 21875 and V 22366. Also V 20481 at 17517/17550.
- **fg (17062) is not sampled at the gate.** V 20421 -> H 20799 -> column 4 row 20659, a cell read as an exclusive-OR (20649-20850): inputs 20659 and 20765, output 20835 = **S**. Read from gate counts (2, 2, 1, output inverter) and VTI's XOR02; only 2 copies, transistors not simulated, XOR or XNOR not decided (XOR, see "THE 1986 TEXT PATH"; read from its transistors since, see "THE START OF VERTICAL BLANKING"). Row 20730 passes through. The other input = V 20264 -> column 5 row 21392: the invert control, traced since.
- **Colour gates taking S:**
  - column 4 NAND4 -> 18250: C, J, NOT S, latch 9 (attribute bit 0 = background bit 0)
  - column 3 NAND4 -> 19752: C, J, S, latch 8 (attribute bit 3 = foreground bit 0)
  - column 4 NAND4 -> 17657: S, G, J, NOT C
  - column 3 NAND5 -> 20101: C, J, G, S, latch 13 (attribute bit 5 = foreground bit 2)
  - NOT S = inverter 20102 -> 20066, V 21632. G = V 20640 / V 21547, not named.
  - The first three outputs go to one column 4 cell (rows 17729, 17762, 17797): colour bit 0.
- **So with C = 1 the colour comes from the attribute byte, and with C = 0 it does not.** This is what "attributes on" would do, and it independently confirms latches 8 and 9 as foreground and background bits.
- **OPEN CONTRADICTION:** C's use reads as a mode, C's source reads as a toggling flip-flop. The statements "C is a timing signal" and "cannot be a mode bit" in the previous section were too strong. Candidates: T toggles only in some modes (its clock needs B and the start latch), or the T cell is misread. Next: B's driver, then what sets row 14214.

## B's driver: not found; every known pin and crossing on the wire checked (2026-12-22, night, later still)
B = the wire that gates T's clock and feeds the column 11 clock buffer. Its path, end to end, and what each place is:
- column 4 rows 15354 and 15634: **inputs** of two NAND2s of the same shape (outer rows inputs, middle row output). Outputs 15320 (T's clock) and 15669.
- column 5 row 9938: over a tap strip, no cell.
- column 6 row 9762: a mux pass-through row (+140 / +175 of the mux, either way up).
- column 7 row 9763: runs through a flip-flop. Same row wired on both sides in 3 of 4 copies, each to a different wire. Read as a pass-through. A poly jumper at 9752 lies beside it; whether the wire uses it is not settled.
- column 8 row 9657: row +231 of a D flip-flop, upside down (match 0.88 to the column 7 copies). No via pad on that row in any of 5 copies, while the output row +161 shows two. Read as a pass-through, **medium confidence: this is the weakest link**, because all 5 copies have a wire there, so no copy shows the bare row.
- column 9 row 6580: tap strip. Column 10 row 6578: mux pass-through.
- column 11 row 6473: **input** of a two-phase clock buffer, 6250-6615. Outputs 6610 (C, V 13510) and 6262 (CB, V 13375); the CB rows of latches 64-66 match. (Corrects "6300-6610, one output".)
- So nothing found drives B. Either one of the pass-through readings is wrong or a branch is missing.
- **Ruled out:** a mark at the crossing (20442, 9943) looks like a via at half scale. In the 50x frame (archive 10, frame 16) it is a pit: half the size of the real via beside it, no pad.
- The column 7/8 D flip-flop is one cell about 590 tall, not two: from the output end, +88 shared control, +161 output, +368 shared clear, +582 D. The upside-down one in column 8 has D = 9307 (V 16344, the shift load input) and output 9727 (V 17081).
- **50x frames:** `tools/tiles86.py` predicts positions about 235 px too small in x and 505 too small in y around (20400, 9900) (4 frames, NCC 0.69-0.73, runner-up 0.43-0.53). Near there, take the frame one row further up and register it against g2 first.
- Tried and useless for telling vias from crossings: NCC against a mean via (plain crossings score as high), and dark-centre/bright-ring contrast (wire edges score as high).
- The contradiction about C is **still open**. Next: simulate the T cell (column 0, 13573-14231) from its transistors, which does not depend on B.

## The T cell simulated from its transistors: it does toggle (2026-12-22, night, last)
Tool: `tools/tffsim86.py` (32 transistors, column 0, y 13573-14231). Transistors, gates and contacts are read from acid1; first-layer metal from the original 50x frames (archive 7, frames 6 and 63, registered to g2 at x 24588, y 13752 / 13422, NCC 0.57 and 0.50, 330 px apart as expected).
- **Structure:** two clocked latches in a ring, two 2-input gates for the hold loops and clear, two output inverters, and a two-stage clock inverter (clock pin 14109 -> q -> p). No data input anywhere in the cell.
- **Read directly in metal:** S (first latch) feeds gate A and the inverse-output inverter; A feeds the main-output inverter, the first latch's hold input, and runs down the right side (x 445) to the second latch's load input. That last wire closes the ring with an odd number of inversions.
- **Not read directly:** which way round the second latch T and gate B join the poly nets F and H, and the short link between B's two n transistors. So all 256 ways of driving the four nets D, R, F, H were simulated: **exactly 1 toggles, 16 stand still, 239 short, oscillate or keep a power-up state.** The one that toggles is the one that agrees with the metal that can be read. The series link in B is assumed in all 256.
- **It toggles on the RISING edge of the clock pin** (row 14109 = output of the NAND2 at 15320), once per clock.
- **Clear (low) forces the main output low at once.** If the clock pin is low the cell stays cleared. If it is high, the main output goes back to 1 when clear is released. Rests on the assumed link in B, so medium confidence.
- **The contradiction about C is narrower, not solved.** "The T cell is misread" is ruled out. What is left: C is a wire that changes in time and the colour gates are selected by it in turns, or T's clock only runs in some modes (needs B's driver and row 14214), or the path from T to C has a wrong join.
- The earlier start simulation can drop its falling-edge half. With the rising edge, still idealised: NC runs at CK/4 for some start timings, and in others stands still or stops. Not established. B is not in that model.
- Next: what sets row 14214 (the inverse output of a column 1 flip-flop, row 14843).

## What sets row 14214: a start-up delay ring. The divider runs freely after reset (2026-12-22)
Tool: `tools/clkring86.py`. Every link below was checked for pin offset (within 7 px) and the wires with vias partway were checked for two wires on one track at 4x (V 23204, 23750, 24216): none found.
- **D flip-flop with outside clock phases** (same latch pair as the T cell, no clock buffer, no feedback wire). Offsets from the inverse-output end: +0 inverse output, +70 output, +281 clear, +352 and +422 the two phases, +489 D. Copies: FF1 column 1 14843-15332, FF2 column 1 15647-16136 (upside down), FF3 column 1 14283-14772 (upside down), FF0 column 0 12992-13481.
- **Their clock:** column 3 cell 13705-13800, two inverters in a row: 13716 in, 13754 = NOT CK, 13789 = CK. Input = V 22378 -> V 23604 -> column 1 row 13023, the crystal clock CK. Latches 0 and 1 are on the same two phases.
- **The ring:** NL (NAND2 output 12924, other half of the L latch) -> FF3 -> latch 1 -> latch 0 -> FF0 -> FF2 -> FF1 -> inverse output 14843 = row 14214, which sets L. Latches 0 and 1 are open on opposite phases. **CORRECTED 2026-12-24: the first is open while CK is high, so the pair adds a whole clock and the delay IS five clocks** (was "four, not five").
- **N1 = a fourth divider stage:** toggle flip-flop, column 0 14495-15057, output 14566. Its clock = NAND2 (column 0, 14180 = CK, 14250) -> 14218. Row 14250 = NOR3 (14355 = NOT T, 14392 = NOT F1, 14427 = NOT F2) -> 14322, so N1 toggles when F1, F2 and T are all 1.
- **Simulated, starting from reset:** L is low for four clocks, then high for good. F1 starts in step with F2 and nothing disturbs them again: F2, F1 = CK/2, **T = CK/4 (7.16 MHz)**, N1 = CK/8 (3.58 MHz). Other power-up states can lock with F1 and F2 out of step and T stopped, so the reset matters.
- **So no mode setting reaches T through the start logic.** This replaces the earlier "some start timings stop it": that model drove row 14214 by hand.
- **Assumed:** B, the other input of T's clock gate, is a crystal-rate clock. N1's gate has the same form with CK in that place, which fits, but B's driver is still not found.
- **What this leaves for C:** C alternates at 7.16 MHz, one half period being one 14.3 MHz (640-wide) dot. Either the colour gates really are time-shared, or the path from T to C has a wrong join. Next: check the colour gates' other enables J and G for the same rate.
- **Corrections:** the column 2 cell 13700-13840 is an OR-AND-invert (13754 = NOT(13719 AND (13789 OR 13823))), not an OR2; 13719 is an input. False join split: V 23665 and V 23722 at H 15999, whose via is on a third track (23740). V 23665 (row 12810) ends as an input at column 1 rows 19306 and 19446; its driver is not known.
- NAND5 column 1 15380-15590 (inputs N1 and four taps of the ring, output 15577 -> V 24438): not followed.

## First hardware photo of LPRTEST.BAS: step LPR 0 (2026-12-22)
A tester's photo of a CRT, chip revision not stated. It shows the first of the eight steps, before any key press.
- **Which step:** the label line shows only font row 0 of "LPR 0  - ANY KEY". Marks fall at the columns of P, R, the digit and E. The digit is about 15 px wide, against 18 for P (4 dots), so it is a 0 (3 dots), not a 1 (1 dot).
- **One scan line per row at code 0:** the four stacked text lines give T = solid square (row 0 is a full bar), H = two thin marks, underscore = nothing. All as font row 0 in the ROM.
- **No underline at code 0:** the underlined copies look the same as the plain ones. Agrees with the underline decoder, which only fires for 8 to 11 lines per row.
- **The striped area below is expected:** 24 text rows take 24 scan lines, and the rest of the picture is whatever RAM follows the text screen, drawn as text.
- **Does not test rows 8-11.** That needs steps 4, 5 and 6 (9, 10 and 11 lines per row).

## J = "text mode", read back to the registers; G contains C (2026-12-22)
Tools: `tools/longstrip86.py` (one vertical track over a long run, from the photo) and `tools/cellsheet86.py` (transistors and metal of several cells on one sheet). Every long vertical named below was looked at as a strip.
- **J's driver:** column 2 inverter, input 18850, output 18810 (-> V 22366 -> H 19544 -> V 21875 -> the colour gates). So J = NOT M.
- **M's route:** V 23496 (many loads in columns 1 and 2) -> H 17452 -> V 22608 -> H 17240 -> V 21345 -> column 4 row 16401 (passes through as an inverter input) -> V 20540 -> column 5 row 18735 (NAND2 input, passes through) -> V 19461 -> H 20616 -> V 18665 -> H 20822 -> V 16972 / 16981 -> H 18521 -> H 18554 -> V 14288-14301 (one unbroken wire, y 6368-18554) -> H 6368 -> V 13744 -> H 6017 over latch 66 -> H 5945 over a column 12 cell -> H 5940 over latch 88 -> **column 14 buffer, input 5867, inverse 5901, output 5938.**
- **The decode, column 14:** 4994 = NAND2(4958, 5029), 4889 = NAND2(4854, 4925), 4889 is wired to 4958. 5029 = column 15 NAND2 5306 (inputs 5272, 5342).
  - 4854 = row 11314 = inverse output of latch 112 (D7 of the FF90-like register) = "COCO is 0" (the S of the lines-per-row selectors; not the S of the colour gates).
  - 4925 = inverter 6567 -> 6531, from row 9503 = inverse output of **latch 91 = FF98 D7 (BP)**. So 4925 = BP.
  - 5342 = column 16 inverter 5618 -> 5582 = NOT row 11314 = COCO.
  - 5272 = column 15 inverter 5025 -> 5060. Its input = V 8362 -> H 4680 -> V 9765 -> row 8243 = inverse output of **latch 99 (D7)**. So 5272 = latch 99's data.
- **M = (COCO = 0 AND BP) OR (COCO = 1 AND latch 99) = graphics mode. J = NOT M = text mode.**
- **Latch 99's register is probably the snooped FF22:** latches 97, 98, 103, 100, 111, 99 share one clock pair and take D2-D7. FF22 bits 3-7 are the old VDG mode bits (CSS, GM0-GM2, A/G), and bit 7 = A/G = graphics is exactly how latch 99 is used here. D2 is not explained. The B input of the lines-per-row selector V 6266 is this same wire, NOT latch 99.
- This also supports two earlier names from a different direction: FF98 (its D7 is used as BP) and FF90 (its D7 picks between CoCo 3 and CoCo 1/2 settings).
- **WRONG, see the correction at the end of this file (false join at x 17749):** **G is not a setting. G = NAND5, column 7, output 15942,** inputs 15769, 15800 (= C), 15837, 15873, 15908. The other four are not named. Route: 15942 -> V 17749 -> 15559 -> V 18827 -> H 15770 -> V 19235 -> H 15980 over column 5 -> V 20640 -> column 4 row 17553 -> V 21547 -> V 22575. All other pins are inputs. G is always 1 while C = 0.
- **What this means for C.** J is steady within a mode, so the other enables do not show time-sharing at dot rate. C's path was rechecked at its three risky places: V 13212 (five vias, one unbroken wire), V 15393-15404 (unbroken from 9756 to 15797) and the nested corner of NC (V 16080 -> H 8635 -> V 16284, redrawn at 6x). No wrong join found. **The contradiction stays open:** in text mode C chooses between attribute colours and plain ones, yet its source reads as CK/4. Least certain link now: B, the other input of T's clock gate, whose driver is unknown. If B is held still in some modes, T stops.
- **False joins split on the photo:** x 20833 at 18322/18358 (J above, latch 19's output below); x 16981 at 14857-14927 / 14963 (latch 49's output -> H 14931 above, M below); V 14288 does not join H 12406 or V 14702 (tile cut). Jog missed by the tracer: x 17246, 16327 -> 16291.
- Next: B's driver, or name the other four inputs of G.

## B is the crystal clock CK (2026-12-22)
**B's "missing driver" was a missed branch.** The wire on column 4 row 15634 goes on out of the EAST side of the cell. It had been listed as an unread end.
- **Route:** H 15634 -> V 21371 -> H 15565 (over and into column 3) -> V 22378 -> H 13684 over column 2 -> V 23604 -> H 13023 -> column 1 cell 13020-13060, same row on both sides -> **V 24525 = CK**, output 10859 of the column 0 inverter chain from the oscillator pads.
- **Pins on the new part are all inputs or crossings:** column 3 rows 15565 (NAND3 15531-15637, output 15531), 13716 (clock inverter of the start-up ring) and 12357 (NAND2); column 1 row 13023 (inverter, output 13060).
- **The risky joint, checked:** at x 22379 two vias sit 35 px apart (13683, 13718), the pattern that five times meant two wires end to end. Here it is one wire. In the five known breaks the picture 12 px either side of the track centre is bare chip (78-120); here it is dark wire edge (44 and 38). Tool: `tools/viajoint86.py`. V 22378 (13716-15565) and V 23604 (13023-13684) were drawn as strips: unbroken.
- **Column 8 row 9657 is a pass-through, now shown directly.** The flip-flop part of that cell has about 14 look-alike copies in columns 8-11, and two of them (column 11 row 10415, column 9 row 11083) have no wire on that row at all. Tool: `tools/barerow86.py`.
- **What follows:**
  - T's clock = NAND2(CK, NOR2(A1, A2)). This confirms what the simulation had assumed, so T = CK/4 = 7.16 MHz, always, after reset.
  - The column 11 clock buffer (outputs 6610 and 6262) carries CK: latches 50-57 and 64-66 are clocked at the crystal rate, so they are pipeline or timing stages, not registers.
  - **"B stops in some modes" is ruled out as the way out of the C contradiction.** With the source solid, what is left is a wrong join between T and C, a wrong reading of the colour gates, or C really switching at 7.16 MHz. Not decided.
- Next: C also feeds G and the text pixel gate, and latch 66 (clocked by CK) stores NC. Follow latch 66 and the other four inputs of G.
- `tools/crop50.py`: crops an unpacked 50x frame around a metal position. If it answers "no ... margin -N", use a smaller half width or unpack the frames it lists.

## CORRECTION: G is not the column 7 NAND5's output; G is a widely used control wire (2026-12-22)
**Wrong before:** "G = NAND5, column 7, output 15942" and everything built on it ("G contains C", "G is always 1 while C = 0", "all other pins are inputs" with that output as driver).
- **The false join:** V 17749 is two wires end to end. The upper one ends at a via on row 15906, the lower one starts at a via on row 15942, 35 px further down. A band of bare chip runs between them (photo at 6x). First sign of trouble: with one wire, the NAND5's fifth input was the inverse of its own output.
- **The NAND5 (output 15942)** goes only to column 8 row 16084, one of five inputs of a second NAND5 (column 8, inputs 16010, 16045, 16084, 16115, 16150; output 16183 -> V 16544 -> row 17718). So the first is one product term of a pixel selector.
  - Its inputs: 15769 = true output of latch 43 (bit 7 of the third screen-memory register), 15800 = C, 15837 and 15873 not named, **15908 = NOT G**.
- **NOT G** = column 7 inverter, input 15559 (G), output 15524 -> V 18235, about 20 pins in columns 2 to 7.
- **G's real route from the colour gates:** V 20640 <- H 15980 <- V 19235 <- H 15770 <- V 18827 <- H 15559 <- V 17749 (upper) <- H 15906 over column 8 (also an input there) <- V 16414..16433 (one wire, 8525-18728) <- corner (16433, 8525) <- V 16203 <- H 3650 and H 3303 <- H 3298 <- V 13156 (3298-18410).
  - V 16203 is the wire once wrongly given to B. It passes under a metal-2 corner at y 7310; the photo shows it going on.
- **What G does:** enables colour gates; ~~drives the clear pins of latches 50, 51, 55, 56, 57, 64, 65, 66~~ (**WRONG: it only passes over them, their clear pins are tied to the supply; see "WHAT RESET CLEARS"**); drives the select row of four 2-to-1 muxes (column 11 rows 5878, 16978, 18410; column 10 row 15864); inputs of about ten NANDs (column 11 rows 12546 and 13871, column 9 rows 16564 and 18728, column 8 rows 15906, 16743 and 18556, column 7 row 15385, columns 2 to 4).
  - The tracer missed two vias on V 13156: row 12546 and row 4414 (latch 65 clear; it passes over that pin, see "WHAT RESET CLEARS").
  - This is the use of a steady mode signal, not of a clock.
- **G's driver: NOT FOUND.** Every pin seen is an input or a crossing. (Found since, see the next section.)
- **Hypothesis, not a finding: G = "CoCo 3 mode" (COCO = 0).** NOT G AND screen bit 7 is the semigraphics condition of the old video chip. COCO's inverse drives the same select pin of the same mux type (column 14 row 13574). Against: no wire from latch 112's outputs (rows 11242, 11314; inverter 5582) reaches G. All their traced pins were listed.
- **Latch 66** (stores NC on CK): its inverse output, row 5983, goes to column 10 row 6402, a mux input. The other output is not wired.
- **C:** nothing here explains C. J and G both look like modes; C alone comes from a fast flip-flop.
- Next: G's driver. Candidates to test: a crossing that is really an output, or a missed via on V 16414 or V 16203.

## G = CoCo 3 mode (COCO = 0): driver found. C's whole path rechecked and it holds (2026-12-22)
**The missing link was a branch the tracer never tied to G:** H 3922 (latch 64's clear, column 11) does not end at the cell; it goes on west to a via at (12759, 3922). Found with `tools/hstrips86.py` (horizontal wires as strips).
- **Route, back to the driver:** H 3922 -> V 12760 (3922-4479) -> H 4479 -> column 12 row 4479, the select row of a 2-to-1 mux, wired on both sides -> H 4478 -> V 11507 (4478-18616, one wire over the tile cut at 12450: x 11507 and 11506 in the two strips) -> H 18606 over the select row of a column 13 mux -> V 9683 -> H 13573 over the select row of the column 14 mux -> V 9197 -> **H 11314 = inverse output of latch 112 = "COCO is 0".**
- So **G = 1 in CoCo 3 mode, NOT G = 1 in CoCo 1/2 mode.** The hypothesis in the previous section is confirmed. Its "against" is explained: latch 112's pins had been listed (column 14 row 13574 among them), but not followed through that select row.
- More select rows on the same wire: column 12 rows 3116, 4478, 4863, 13624, 13868, 17813.
- Latches 50, 51, 55-57 and 64-66 are held clear unless the chip is in CoCo 3 mode (clear is taken as active low, as in the T cell; not separately checked for these).
- The column 7 NAND5 (screen bit 7, C, two unnamed, NOT G) is a CoCo 1/2 mode term. Semigraphics fits; still not proven.

**What G says about C.** Column 4 NAND4 -> 17657 = S, G, J, NOT C: foreground pixel, CoCo 3, text, C = 0 -> colour bit 0 only. That is exactly the documented colour of hi-res text WITHOUT attributes (foreground palette 1, background palette 0). With C = 1 the attribute byte gives the colour. So by use C is still "attributes on" (FF99 D0).
- **By source it is still the CK/4 flip-flop, and no false join was found.** Rechecked:
  - every vertical and horizontal of NC and C as a strip from the photo: no break, no missed corner;
  - crossings where look-alike copies either have a wire on both sides or none at all, never on one side only: column 9 row 6263 (4 both, 2 none), column 12 row 10481 (4 and 1), column 10 row 9545 (11 and 1), column 5 row 16016 (15 and 1). All pass-throughs;
  - column 9 row 9756 has no bare copy (4 of 4 wired), so it was viewed in the 50x frames (archive 10, frames 26 and 27): the metal-2 band runs on across the whole cell, no contact on it;
  - column 1 row 12150 is an input of a separate 2-input gate (12079-12150), not an output of F1.
- **So "a wrong join between T and C" is now unlikely.** Left: the colour gates really are time-shared, i.e. in each 7.16 MHz period the chip works out the plain colour in one half and the attribute colour in the other, and a later stage picks one; or a gate was misread.
- **Test, next:** the latch after colour bit 0 (column 4 cell with inputs 17729, 17762, 17797). If time-shared, its clock or a mux after it must depend on both C's phase and an attribute-enable bit. Also: no latch for FF99 D0 is matched yet.
- `tools/crop50.py` now falls back to the quarter-size frames in tiles86/q (all 4275 are there), so nothing needs unpacking to follow a wire.

## Hardware results from Craig: rows 8 and up are blank, underline rows match the die (2026-12-22)
Reported by Craig in the Discord GIME thread, on a real CoCo 3 with a 1986 GIME. Text reports, no photo. Craig added CHR$(128) (C with cedilla) to LPRTEST.BAS.
- **"Only one dot under the C, all LPR modes."** In the 1986 ROM row 7 of code 0x00/0x80 is one dot, `..#..`, and row 0 is `.###.`. So nothing is drawn below row 7. If the row counter wrapped, the top of the C (rows 0-2) would show again under the dot in LPR 4-6. It does not. **This confirms "glyph cleared from row 8 up" (shift register clear = NOR(counter bit 3, reset)).**
- **Underline, by LPR:** 1, 2 not seen; 3 on the same line as the dot under C (row 7); 4 one blank line under the T, then the underline (row 8; the T ends on row 6); 5 the same as 4; 6 two blank lines, then the underline (row 9); 7 the same as 6.
- **The die decoder (tools/lprdecode86.py, verilog/gime_rowdecode.v) says 7, 8, 8, 9, 9 for LPR 3-7 and none for 0-2. Eight of eight, LPR 0 from the earlier photo.** LPR 7 = row 9 was a prediction that differs from VCC (`UnderlineRow = -1` for 7), so it is an independent check of the gate reading, not just of the documents.
- Not covered: a 1987 GIME.
- Craig also reports: VCC is missing the underline at LPR 7, the rest of VCC's underline is right. In ~/vcc that is `default: UnderlineRow = -1` in tcc1014graphics.cpp; case 7 should join case 6 (row 9). Not changed.

## After the colour gates: output register, and the dot clock back to a gated clock (2026-12-22)
Asked: is C time-shared, i.e. does something after the colour gates sample at C's rate?
- **Colour bit 0's path:** column 4 NAND4 (17727, 17762, 17797, 17830 -> 17690) -> column 5 NOR2 (17654, 17690 -> 17619) -> V 19617 -> H 15736 = D of a flip-flop in column 6. Row 17654 (from column 6 row 16295) could be blanking; not read. Row 17830 comes from column 5 row 18700; not read.
- **Four such flip-flops in column 6** (rows 15669/15597, 18559/18629, 19396/19465, 20271/20198) share two clock phases. Presumably the four colour bits; only bit 0 was traced in.
- **Their clock buffer** (column 6 14968-15177, input 15039) and the clock buffer of the text pixel shift register (column 8, input 12068) are on ONE wire: **the dot clock.**
- **Dot clock wire, all inputs or pass-throughs:** column 9 row 8674 (3 bare copies), column 10 row 7554, column 11 row 9962, column 12 rows 10066 and 10167, column 13 rows 12015 and 13926, column 6 row 13957. The two-stage clock buffer's input is its far-right poly pad, which is where these wires end.
- **Driver: column 6 14131-14237, a triple-width inverter, output 14131, input 14237** <- V 19262 <- **column 6 NAND2, output 14689, inputs 14654 and 14724.** So dot clock = 14654 AND 14724: a gated clock.
- **Input 14654 (the enable):** column 8 row 15350 is a pass-through (3 bare copies) to clock buffers in column 9 (14473, 15377); column 5 row 14551 is a pass-through (3 bare copies) -> H 14412 over column 4 -> column 3 row 14205, output of a two-stage buffer (input 14346) -> H 14311 over column 2 -> V 23446 -> **column 1 row 13619, end output of a flip-flop (13122-13620)**. That flip-flop's clock buffer input 13165 <- V 24162 <- 13060 = output of the inverter whose input is CK (13023). So the enable is a flip-flop clocked by NOT CK.
- **Input 14724:** V 19258 -> H 14864 -> H 14901 -> H 14691 -> H 14833 -> V 22830 -> H 15675 -> V 23260 -> H 15368 -> V 24682 -> column 0 row 11906, output of an inverter, input 11837. That wire (V 24562, H 12395) reaches column 3 row 12497, column 0 row 12816, column 1 row 13513 (an extra pin of the same flip-flop) and column 3 row 13651. **Its driver is not found.** By design habit it should be a crystal-rate clock; that is a guess.
- **Result for C: still open.** The dot clock is gated by an enable that can change on any crystal clock, so its rate is not fixed. Whether it samples both halves of C depends on that flip-flop's D and on the unnamed clock.

## SOLVED: C = attributes on = FF99 bit 0. The T-to-C link was a misread cell (2026-12-22)
- **The mistake:** the three-row buffer cell (copies: column 3 12497-12567, column 3 14137-14067, column 1 16578-16650, column 19 6312-6242, column 14 ~5866-5934, column 13 10692-10762). I had read it as an inverter with its MIDDLE row as input. The middle row is a **pass-through**: bare in 2 of 6 copies (column 1 16614, column 19 6278), wired on both sides in the other 4.
  - Correct reading: input = the end row with the two separate small poly pads (12497, 14137, 16578, 10692), output = the other end row. Two inverters in a row, non-inverting. In the column 1 copy the two end rows are the only wired ones.
- **So row 10723 (T) only passes over the column 13 cell.** "NC" is just T, and C was never T. Real input of C's driver: **row 10692.**
- **10692 -> V 9856. Two wires share that track:** vias at (9850, 9991) and (9850, 10025). The upper one is the CB clock of latches 80, 92, 101, 102. The lower one goes to H 10025 west -> **column 14 NAND3, 9918-10025, output 10025, inputs 9918, 9955, 9990.** (H 10025 is also split: a separate via at x 9886 starts the C clock wire going east.)
- **9990, the CoCo 3 path:** V 9614 -> H 10169 over the column 13 cell -> V 10933 -> H 10271 over a column 12 flip-flop (bare in 2 of 4 copies) -> V 12537 -> **column 11 NAND2, output 12579, inputs 12546 and 12615.**
  - 12546 -> V 13144 = **G (CoCo 3 mode)**.
  - 12615 = 12649 = inverter output, input 12684 -> V 13359 -> H 12930 = **inverse output of latch 67** (D - 210).
- **Latch 67 = CPU data bit 0**, in the register 67, 58, 52, 68, 49 = D0-D4. FF99 bit 0 is the documented attribute enable for hi-res text.
- **Result: in CoCo 3 mode C = FF99 bit 0 = attributes on.** C = 0: palette 1 on 0; C = 1: colours from the attribute byte. This is how the colour gates and the pixel gate use it. No time-sharing. **This also matches that register to FF99** (HRES/CRES, D0-D4); D5 and D6 (LPF) are not placed.
- **Weaker link:** at column 13 row 10169 the wire is on both sides in all copies, so "passes over" is not proven by a bare copy. The far end is an output, which supports it.
- **In CoCo 1/2 mode** 9918 and 9955 turn C on: 9955 = NAND4 (column 15, 9148, 9183 = A/G, 9218, 9254 = COCO -> 9290), 9918 = NAND6 (column 15, COCO, 9393, A/G, 9463 = latch 100, 9497, 9533 = latch 103 -> 9568). Some old graphics modes, then. Not worked out.
- **Withdrawn:** "C comes from a flip-flop at 7.16 MHz", "NC = NOT C", "C alternates", "C is 1 after reset", "true time-sharing or a misread gate". The divider, ring and T = CK/4 readings are not affected.
- **Dot clock, corrected with the same cell:** column 3 row 12497 is an INPUT too. The unnamed wire (V 24562) comes from **column 0 row 11838, the output of a toggle flip-flop with clear (11350-11838, clock 11382, clear 11626)**. So the dot clock = enable AND NOT that divider output. Its clock V 24653 -> H 12044 is not traced.
- **Lesson:** a pin with a contact pad under it is not proof of an input. Check for bare copies on every cell in a chain, including the ones named early.

## Verilog brought up to date (2026-12-22)
- New: `gime_mode.v`, `gime_textcolor0.v`, `check_text.v`, `check_text.py`. `en_c` is `attr_en` again. `gime_rowdecode.v`: comment only.
- `check_text.py`: proved for all inputs, against documented CoCo 3 text behaviour plus Craig's underline rows. A deliberately broken copy (plain gate enabled by attr_en) fails, so the check can fail. Held fixed: coco = 0, bp = 0, legacy1_n = legacy2_n = 1, other_n = 1, kill = 0, invert = 0, reset off.
- Not modelled: the shift-register clear is an output only; the check feeds `pixel` freely, so it does not cover rows 8 and up being blank.

## Colour bits 1-3 read for text (2026-12-22)
S = foreground pixel (20835), NOT S = 20066, C = attributes on, J = text, G = CoCo 3 mode.
- **Rule found: in NAND5 cells the end row with the three oval contacts is an input too.** The output is the other end row. In NAND6 cells (seven rows) one end row is the output and the other six rows are inputs.
- **Output register D rows (column 6) and the gates behind them:**

| bit | D row | NOR2 output | wide NAND output | its inputs |
|---|---|---|---|---|
| 1 | 20337 | col 5 20792 | col 2 20033 (NAND6) | 20070, 20104, 20139, 20174, 20209, 20243 |
| 2 | 18490 | col 5 18560 | col 4 20311 (NAND5) | 20137, 20172, 20210, 20241, 20277 |
| 3 | 19326 | col 8 17789 | col 8 16183 (NAND5) | 16010, 16045, 16084, 16115, 16150 |

- **Bit 1:** background 21079 = NAND(G, C, J, NOT S, latch 14) -> 20139. Foreground 21289 = NAND(G, C, J, S, latch 6) -> 20174.
- **Bit 2:** background 19683 = NAND(latch 5, J, NOT S, C, G) -> 20172. Foreground 20101 = NAND(G, C, S, J, latch 13) -> 20241.
- **Bit 3:** 15940 = NAND(C, J, S, G) -> 16045. No attribute latch: foreground = palettes 8-15, background 0-7, as documented. This also supports S = 1 meaning foreground.
  - S reaches it by row 17517 -> V 20481 (upper wire) -> H 16186 -> jog x 19235 -> H 16120 -> V 18483 -> H 15873.
  - J reaches it by column 5 row 17131 -> V 19651 -> H 16046/16050 -> V 18610 -> H 16327 -> jog x 17246 -> H 16291 over column 8 -> V 15965 -> H 15835.
  - So input 15873 of the column 7 NAND5 (15942) is S too. Its input 15837 is still not named.
- **A second pair on bits 1 and 2:** the same terms enabled by K, M and N instead of J and G. Bit 1: 20802 and 20835 (column 2). Bit 2: 20870 (column 4) and 20660 (column 3). All still take C. K = V 20298 / 21333 (lower) / 22632, from column 5 row 20974. M = V 21508 / 22338. N = the net of rows 21046, 20591, 20870 (column 3) and 21079 (column 4). Named later (end of the CoCo 1/2 section): the pair can never act.
- **Other terms, not read:** bit 1 19023 and 19375 (column 2; both take G); bit 2 V 20299 from column 5 row 18910; bit 3 16707, 15942, 15767 and 16218 (16218 = NAND3 with J).
- **Two wires on one track, split on the photo:** x 22600 at 19546/19579, x 21333 at 20660/20695, x 22713 at 20803/20835, x 17251 at 16045/16118. Jogs missed by the tracer: x 21538 (19510 -> 19542, latch 5's wire), x 19235 (16120 -> 16186), x 17005 (16150 -> 16218), x 22275 (19510 -> 19687).
- `verilog/gime_textcolor.v` replaces `gime_textcolor0.v`. `check_text.py` proves palette number = {1, fg} or {0, bg} with attributes and 1 or 0 without, for all inputs including K, M, N. Held inactive: the other terms and `kill`. Two broken copies fail the proof.

## The dot clock is read: FF99 picks one of four rates (2026-12-22, last)
**Dot clock = F2 AND gate; gate = OR of four choices.** Column 6 NAND2 (14654 = F2, 14724 = gate -> 14689) and the inverter after it.
- **Divider corrected: a plain synchronous counter.** F1's clock gate is NAND2(CK, 12955), and column 1 row 12955 is F2's output: V 23446 is one unbroken wire 12953 - 13619 (F2's output) - 14311. The start-up latch L is a separate wire that starts at a via at x 24113, one track from the end of row 12955. So **F2 = CK/2 (14.3 MHz), F1 = CK/4 (7.16), T = CK/8 (3.58), N1 = CK/16 (1.79), column 0 11350-11838 = CK/32.** Each stage toggles when all lower ones are 1: T's gate NOR2(NOT F1, NOT F2), N1's NOR3(NOT T, NOT F1, NOT F2), the last one's NOR4(NOT F1, NOT F2, NOT T, NOT N1) at column 4 14936.
  - **Withdrawn:** F1 = CK/2, T = CK/4, N1 = CK/8, and "other power-up states can lock". What L does is open again.
- **Withdrawn: the dot clock's second input is not the divider's.** Two wires share the track x 21880: vias (21880, 14833) and (21880, 14868). Row 14901 runs on over column 3 to V 22284 -> **column 2 NAND4, output 19061, inputs 19095, 19127, 19162, 19198.** Also withdrawn: an "extra pin 13513" on F2 (a pass-over).
- **The four inputs (column 1):** 19760 = NOT D; 19583 = NAND2(F1, a621); 19408 = NAND3(F1, T, c); 19233 = NAND4(F1, T, NOT N1, none), none = NOR3(D, a621, c) = 19936. F1 is buffered (column 1 19726 -> 19655), T is buffered (column 4 12670 -> 12811), NOT N1 is buffered (column 3 14137 -> 14067).
- **So the rates are 14.3 MHz (D), 7.16 (a621), 3.58 (c), 1.79 (none of them).**
- **D, a621 and c are sums of products** (gates in `verilog/gime_dotclock.v`). Lines, by x: 24391 gfx; 24602 / 24232 HRES2 and inverse; 24488 / 24427 HRES1; 24455 / 24571 CRES0; 23370 / 24665 CRES1; 23623 = 24638 text.
- **How the lines got their names.** Seven graphics terms were read first. Of the 1920 ways to give four lines the names HRES0-2, CRES0-1 (either sense), one fits every documented mode except 128 and 160 bytes at 16 colours; the next best misses 4. That left one unread term, and the prediction for it was HRES2, HRES1, CRES1. **Column 2 NAND4 20278 then read exactly so** (20314 gfx, 20348 HRES2, 20383 HRES1, 20418 CRES1). HRES2's wire also runs to latch 49, already labelled D4.
- **Not traced (now done, next section):** where gfx and text come from (named by use), the four other lines back to their latches, what CoCo 1/2 modes do.
- **Two-wires-on-one-track again, by photo:** x 24168/24225 at row 19796 (D and NOT HRES2 are separate); x 22600, 19547/19580 (RAM data 5 side); b's V 23665 starts at 12881 and never touches N1's wire. **One wire, not two:** V 24665 from 18572 to 20290.
- **The three-row buffer again:** column 1 19655-19726, middle row 19691 (RAM data) passes over.
- **Check:** `verilog/check_dotclock.py` counts pulses over a full turn of the divider and proves the rate for all documented graphics modes and for text. Two broken copies fail.

## The dot rate gates' inputs, all six traced to register bits (2026-12-22, last)
**gfx = M** (graphics mode): V 24391 = V 23494, column 2 row 18850 is its inverter input. **text = NOT M through a second inverter:** V 23623 -> H 18710 -> V 22635 (18708-19999) -> column 3 row 19999 (NAND3 input, passes) -> V 21662 (16435-19998) -> column 4 inverter 16401 -> 16435.
- **HRES2 = latch 49's true output (FF99 D4), with no CoCo 3 gate:** V 23420 -> 16018 -> V 22768 -> 17311 -> V 21798 -> 15111 -> 15073 over column 5 -> 14933 over column 6 -> 14931 over column 7 -> column 8 row 14860.
- **CRES0 = C**, the attribute enable: 18329 <- 18326 <- V 23377 <- 18915 <- V 22541 (= E = C).
- **CRES1 = G AND FF99 D1:** V 23370 <- 19266 <- via (22276, 19269) <- 19160 over column 3 <- V 21307 <- 19053 over column 4 <- V 20543 <- 18873 over column 5 (3 bare copies) <- V 19216 <- 18735 over column 6 <- V 18204 <- 18592 over column 7 <- V 17565 (16811-18602) <- 16813 <- V 16356 <- 14051 over column 9 <- V 15034 <- 13906 <- V 13279 <- 13695 = output of the column 11 inverter, input 13766 = 13838 = NAND2(13800, 13871). 13800 = latch 58's data (12859 inverse -> column 10 inverter 12721 -> 12686 -> V 13197); 13871 = G.
  - The track x 12745 (8462-13695) is one wire; its via at 8740 takes it west to column 12 row 8735, not read.
  - **NOR2 with the poly pads on the lower two rows** (column 11 8423-8496 and 8948-9020): inputs are those two rows, output the top row. 8948 = NOR2(CRES1, C), a "two colours" signal with six loads.
- **HRES1 = column 14 NAND3, output 11561, inputs 11596, 11632, 11667:** V 22791 <- 17275 over column 3 <- V 21314 <- 12144 <- 12071 over column 5 <- 12037 (column 6 NAND2 input) <- 11959 over 7, 8 <- 11954 over column 9 -> V 14325 -> 11847 over column 10 (1 bare copy) <- 11811 over column 11 <- 11704 over columns 12, 13 <- V 10277 <- 11561.
  - 11667 = 12087 = NAND2(12050 = G, 12122 = latch 68's data = FF99 D3).
  - 11632 = 11493 = NAND2(11456 = COCO = latch 112's true output 11244, 11528 = NOT A/G = latch 99's inverse output).
  - 11596 = column 15 NAND3 10929 (10965 = X, 11002 = A/G, 11036 = COCO).
- **X = NOT V0.** Column 15 OAI21 (10231, 10264, 10336 -> 10301) and OAI211 (10475, 10512, 10581, 10617 -> 10546) are cross-coupled. The same pair is repeated in column 14 (11736-12017, 12190-12471). All share a set line (V 9076) and a clear line (V 8379), and each pair has its own select. That is how the SAM's bits must work (FFC0/FFC1 clear and set V0). 10512 looks like reset and clears it. The address decode is not read: **V0 is named from its use.**
- **C in CoCo 1/2 mode, now named:** 9955 = NAND4(9148 = NOT(GM = 7), A/G, 9218 = NOT V0, COCO); 9918 = NAND6(COCO, NOT GM2, A/G, NOT GM1, V0, NOT GM0). So four colours when the row is 32 bytes and GM is not 7, or 16 bytes and GM = 0. V0's row 7122 bends straight onto row 7089, the input of the inverter that drives 9218 (photo).
- **Two consequences read straight from the gates.** FF99 D4 is not masked in CoCo 1/2 mode. And CRES0 and CRES1 both on: the 16-colour gates (20278, 20354) ignore CRES0, so CRES = 3 clocks like CRES = 2 at HRES 4 and up. What its colours do is not read.
- **Check:** `verilog/check_dotclock.py` now starts at the register bits and covers the CoCo 3 modes, the eight VDG graphics modes and 32-column text. Three broken copies fail.
- **Confidence up:** the D2-D7 register was only "probably FF22". Its D7-D4 now work as A/G, GM2, GM1, GM0 in the gates above.

## Graphics pixels: the 8-bit register, its loader and the four colour bits (2026-12-22, last+1)
**The register.** Eight flip-flops share a clear (V 13633) and a clock pair (V 13366 / 13572, inverters in column 10 at 8637 and 8567). Outputs: q0 = column 11 row 11985, q1 = 9788, q2 = 10347, q3 = 11080 (all column 11), q4 = column 10 9161, q5 = 9717, q6 = 9893, q7 = column 9 11150.
- **Each D comes from its own copy of a 4-to-1 selector, 384 px tall** (six in column 9, two in column 10). From the end with the second select S2: 0 = S2, +70 out, +140 and +175 pass over, +210, +245, +280, +350 = data, +384 = S1. In q3's copy (column 9, 13492-13876) the V tracks x 14390 and 14426 cross over at 13725, so 13806 is its output and 13876 is S2.
- **S1 = shift OR C** (column 11, output 8808). **S2 = shift OR CRES1** (column 12, output 8700). shift = column 12 8771 = column 11 8843 = H 8988 -> column 9 row 8987; source not traced.
- **Rows:** +350 (S1 = S2 = 1) shift; +280 (0, 1) 16-colour load; +245 (1, 0) 4-colour load; +210 (0, 0) 2-colour load.
- **Shift by 1, 2 or 4** on three lines: 8948 = NOR(CRES1, C), 8423 = NOR(CRES1, NOT C), 9435 = NOR(C, 9507 = NOT CRES1). Terms: q0 <- q1, q2, q4 (column 10 11638); q1 <- q2, q3, q5 (11358); q2 <- q3, q4, q6 (column 9 12584); q3 <- q4, q5, q7 (11290); q4 <- q5, q6 (column 11 7344); q5 <- q6, q7 (column 10 8221); q6 <- q7 (AND2, 10485); q7 <- V 16344, not named.
- **Data bits by pattern.** The 24 load pins sit on 8 wires in the only arrangement that suits a byte with its leftmost pixel in the high bits, for all three sizes. That names the wires: D0 V 15426/17108, D1 V 15723, D2 V 16010/17447, D3 V 16525, D4 V 14735/14800, D5 V 14321, D6 V 14607, D7 V 14702. **Followed back to the memory latches since,** see "THE 1986'S BYTE SWITCH IS READ".
- False joins split on the photo: x 14735 at 12060/12094 (q6's D above, D4 below); x 14607/14572 at 13313; row 11290 is not on q3's wire. Jogs the tracer missed: D7 13561 -> 13598, x 14494 11392 -> 11430, x 17285 12835 -> 12798, x 18291 19187 -> 19255.
**The colour bits in graphics** (M = graphics, G = CoCo 3):
- bit 0 = M AND q0: column 5 NAND2 18700. Route: 11985 -> 12755 -> 12798 over column 8 -> 12835 over columns 7, 6 -> V 19594 -> 18665.
- bit 1 = G AND M AND q1 AND (C OR CRES1): column 2 NAND4s 19023 (18884, 18919, 18954, 18989) and 19375 (19231, 19266, 19302, 19335). 18954 is M through a via at (23490, 18954). The wire that ends at (22823, 18949) just left of it is something else (a buffered 7-input decode).
- bit 2 = G AND M AND CRES1 AND q2: column 8 NAND4 18589 -> 18698 over column 7 (bare in two copies) -> 18910 -> column 4 20137.
- bit 3 = G AND M AND CRES1 AND q3: column 8 NAND4 16707 -> 16010.
**CRES = 3 (not documented):** S1 = S2 = 1, so the register never loads, and none of the three shift lines is on, so q0-q6 go to 0. Every pixel is palette 0. (In text, CRES1 is not used by the colour gates read so far.)
**Correction:** the four inputs called "kill" (column 5 17654, 20764, 18597; column 8 17752) turn a colour bit ON: the register D is NOT(input OR colour). They come from wide gates in columns 6, 7, 6 and 9. Probably the CoCo 1/2 colours; not read. Renamed `old` in the Verilog.
**Check:** `verilog/gime_gfx.v`, `check_gfx.py`: every byte, every pixel, 2/4/16 colours, plus palette 0 for CRES = 3. Holds K, M', N and the unread terms inactive. Three broken copies fail.

## MEASURED ON A 1986 CHIP: sync width and composite levels (Luc Dion, 2026-12-22, by Discord)
Luc's own 1986 CoCo 3, at the composite jack, so after the motherboard's video amplifier, not at the CVIDEO pin.
- **HSYNC 5.6 us +-0.1 = 10 counts, as read (5.59).** 9 counts would be 5.03. Daniel Spears' 1987 chips measure 5.04, so the two chips differ.
- **LEVELS, REMEASURED BY LUC (reported 2026-12-22): new cable, both machines, no monitor connected, at the composite jack after the amplifier.** These replace the earlier provisional levels, which came from a bad cable (sync 257 mV, steps 105, 175, 230).
  | | 1986 | 1987 |
  |---|---|---|
  | sync below black | 339 mV | 408 mV |
  | palette 0 -> 16 | 151 mV | 177 mV |
  | 16 -> 32 | 243 mV | 203 mV |
  | 32 -> 48 | 326 mV | 389 mV |
  | HSYNC width | 5.59 us (10.0 counts) | 5.03 us (9.0 counts) |
  - By the three-wire reading the steps are a, b, c - a, a. So **c : a : b = 3.9 : 2.2 : 1 (1986) and 3.5 : 2.3 : 1 (1987)**, Luc's figures, checked here (3.85 : 2.25 and 3.45 : 2.31 with a from the sync).
  - **Settled:** three unequal weights in the order c > a > b, near 4 : 2 : 1. Equal weights would make 16 -> 32 zero. Sync depth and 32 -> 48 should both be a: they agree within 5% on both chips (0.96, 0.95).
  - **Not exact:** 16 -> 32 should equal the sync depth with 4 : 2 : 1, and is 0.72 of it on the 1986, 0.50 on the 1987. The amplifier squeezing one end of the range does not explain this easily, since the bottom step (sync) and the top step (32 -> 48) agree. Luc cannot tell whether it is the GIME or the board. **(Answered 2026-12-25: it is the GIME, see "THE ANALOG PADS ARE READ".)**
  - The code for each level is read on the 1986 die only; using it for the 1987 is an assumption that the 0.95 supports. How the pad makes the weights: "THE ANALOG PADS ARE READ".
- **1987, same scope and settings (Luc, 2026-12-22):** HSYNC 5.03 us = 9 counts. The difference is at the start: from the end of the picture, sync starts at 6.15 us on the 1986 and 6.71 us on the 1987, and ends at about 11.7 us on both.
  - Against the die: a count is 0.5587 us and the 320-pixel window ends at 101. 6.15 us = 11.0 counts = 112, the set decode read on the 1986. 6.71 us = 12.0 counts = 113. 11.7 us = 20.9 counts = 8 of the next line (count 0 comes twice), the clear decode. All three fit.
  - **PREDICTION for the 1987 die (Luc's and ours): the sync latch is set at 113, not 112, and cleared at 8.** The numbers are in 1986 counting. On the 1987 die count 0 is not doubled, so the same moment would be count 114. **ANSWERED 2026-12-23: the latch is read; set at 113, cleared at 8, in the 1987's own counting (0 to 113).**

## READING FF93 CLEARS THE FIRQ FLAGS: the wire is followed all the way (2026-12-22, latest)
**(The wire is right, its job is not: V 13519 is the read select. The clear is V 13611.)**
- V 6130 -> 13575 across column 16 -> V 7258 -> 18077 across column 15 -> V 8744 -> 18150 across column 14 -> V 9769 -> 18118 across column 13 -> V 11249 -> 18373 across column 12 -> V 12405 -> 18726 across column 11 -> V 13519, the clear of the FIRQ flags.
- Trap: at x 7258 two vias are stacked. 18083 is this wire; 18117 is NOT h4 (V 7252), a different wire.

## THE SYNC AND BURST LATCHES ARE GATED BY THE LINE COUNTER'S OWN CLOCK (2026-12-22)
- **"V 8612" was three wires** that meet at pairs of vias side by side near (9825 / 9860, 16693) and (10821 / 10856, 16694-16800). The one at the latches is x 9825: rows 16683 (left part), 16858, 16926, 17172 -> down to 19793 -> via (8325, 19793) -> up to (8325, 19310) -> 19304 / 19300 across the line counter's flip-flop in column 15 -> V 7507 = V 5537, NOT CK/16.
- The same wire goes right over 19793 / 19797 across column 13 -> V 11584 -> columns 11 (21064) and 12 (21482), beside the address counters. Not followed further.
- The part on x 9860 (columns 15 16958, 13 16683 and 18046, 12 15684) is the shared input of the interrupt flags, a different wire.
- **What it means for the sync width:** set and clear are both let through in the same half of a count. So the gating delays both edges alike, and the pulse stays 10 counts (5.59 us) by this reading. If a 1986 chip measures 9, the fault is in the end-of-line count or the decode, not here.

## BORDER COLOUR AND BLANKING: the other side of the RGB switches, and one wire that does three jobs (2026-12-22)
`verilog/gime_border.v`, `check_border.py` (proved; four broken copies fail). Six border bits pass a CoCo 3 / CoCo 1-2 selector, then a NOR3 with the two blanking wires, then the RGB switch.

| Bit | Colour | FF9A latch | Selector | NOR3 | RGB switch |
|---|---|---|---|---|---|
| D0 | B low | column 12 6510, inverter 6469 = V 12085 | column 12 3128, old input 3251 | column 11 4842 -> V 13310 | column 10 6508 |
| D1 | G low | column 12 7076, 7129 = V 12025 | column 12 4874, old input 4998 -> 5037 -> 5178 over column 11 -> V 13475 | column 10 6146 -> V 14244 | column 10 6311 |
| D2 | R low | column 12 14018, inverter 13972 = V 12378 | column 12 13705 -> V 12506 = V 12521 | column 11 7917 -> V 13272 | column 10 7221 |
| D3 | B high | column 12 6162, inverter 6117 = V 12112 | column 12 4479, old input 4615 -> V 12669 | column 11 5017 -> V 13809 | column 10 6975 |
| D4 | G high | column 12 6824, V 12785 | in column 11 5575 (5843; old input 5737; select 5878; out 5702) | column 11 5549 -> V 13212 | column 10 6764 |
| D5 | R high | column 12 14255, 14323 = V 12144 | column 12 13459 -> V 12005 | column 12 8840 | column 12 9030 |

- **The bit order is an independent check.** The latches' bits were labelled long before, from the data bus. All six arrive at the right colour, the documented R1 G1 B1 R0 G0 B0.
- **Horizontal blanking** = V 6186, the outer window latch: on outside counts 16-109 (corrected 2026-12-23, was 10-109). V 6186 -> 16923 over column 16 -> 16890 -> V 8713 -> 16752 -> V 11310 -> V 12022 -> 8039 over column 11 -> V 13639.
- **Vertical blanking** = V 16316, the vertical counter's third latch: 8 lines around field sync (first written as 7, before line 0 was known to come twice). 9028 -> x 16318 up through the bends (counted on the photo: leaves at x 16117) -> V 16124 -> 6336 over column 9 -> V 15006 -> 6193 over column 10 -> V 13709 -> column 11 5597 -> V 12695.
- **So the border is forced to black in both**, before the switch. V 12754 (to the composite logic) = the two wires ORed, column 11 7426.
- **The switch's select** (V 12164 = V 13434) = NOR2 column 12 9225 of horizontal border (V 11482) and vertical border: 1 inside the picture.
- **Vertical border is one wire with three jobs.** V 18177 -> 20439 -> V 16597 -> 21203 over column 9 -> V 14245 -> 19600 over column 10 -> V 13674 (lower) -> 16456 over column 11 -> V 12408 -> 17186 over column 12 -> V 11530. It is (1) this select, (2) the vertical border interrupt, FF92/FF93 D3, (3) **the load of the start address counter, all stages, both bytes**: V 11530 -> 17045 over column 13 -> V 10178 -> 14202 -> 14163 -> V 7589 -> 13748 over column 16 -> V 5330 -> 15874 -> V 4618.
  - So FF9D and FF9E load together (an open point until now), and the load stays on for the whole vertical border. A new start address written in the border counts at once; written inside the picture it waits for the next border.
- **CoCo 1/2 border colour.** Blue (both bits) = A/G and CSS. Green high = A/G, or GM2 and not GM1 and not CSS. Green low = A/G, or GM2 and not GM1. That gives green 12 or buff 3F around graphics, black around text, and with GM2 = 1, GM1 = 0 (FF22 = 40 or 48 hex) a green (12) or orange (26) border around text, as on the CoCo 2B's 6847T1. GM2's use here fits; that GM1 must be 0 is what the gate says.
- **CONFIRMED ON BOTH CHIPS (Luc Dion, 2026-12-22, photos of a 1986 and a 1987 CoCo 3, values held by a program in 32-column text):** FF22 = 40, 50 green border; 48, 58 orange; 60, 68, 70, 78 black. So: coloured when bit 6 = 1 and bit 5 = 0, bit 3 (CSS) picks the colour, bit 4 makes no difference, as the gates say. The orange fits the red that was only inferred (its driver was found on 2026-12-25). 00 was not in the set.
- **(READ since, see "THE OLD RED DRIVER IS FOUND ON THE 1986". The wire goes on east from (12009, 13727).)** The old red wire. The two red selectors' old inputs (column 12 13483 and 13727) are joined at x 12009, and no driver is visible there. By use it should be CSS and (A/G or the text border). It is an input in the Verilog. **Test for a real machine:** `hwtest/BORDER.BAS`, FF22 = 0, 40, 48, 60 hex in 32-column text: black, green, orange (red inferred), black. It has to run as a program: William Astle points out that a direct POKE is undone almost at once, when BASIC goes back to its prompt. He also expects the same behaviour on a CoCo 2 with the T1 video chip (not tested), so that machine can run the test too; it would explain why the GIME has this at all. DarrenA (Discord) says the same: carried over from the 6847T1, like the lower case bit. From a web search only, pages not read in full: CoCo 2 references list FF22 bits 6, 5, 4 as the T1's border, inverse and lower case switches. Sources differ on the colour (always green, or following the text background, so orange with bit 3), and one says the border stays on in inverse mode under XRoar. **The die says: orange with bit 3 (red inferred), and BLACK in inverse (bit 5), because green needs GM1 = 0.** So step 4 of the test (60 hex) is the one that tells the GIME from that description.
- **Senses not read:** the selectors, so which wires carry a bit or its inverse.
- **CORRECTIONS to older sections:** (a) V 13674 is two wires, stacked vias at (13683, 16421) and (13683, 16457). The upper one (14673, 15271, 15303, 16415) is the FIRQ collector; only the lower one (17644, 19530, 19600, 20331, 21239, 21379 and 16456) is the border signal. (b) The load wire is not "V 6688": that name mixes it with NOT A0 (stacked vias at x 10178, y 14490). (c) The load wire, the Z3 address output (vias at x 5330 and 5362, y 15878) and the line clock V 5537 (x 7512) are three wires that the tracer joins.

## COLOUR BURST WINDOW READ: counts 10 to 15, ten colour cycles (2026-12-22, earlier)
`gime_burst` in `verilog/gime_hline.v`, `check_burst` (proved; two broken copies fail).
- **The latch:** column 14 16583 (type 209 = the sync latch's cell upside down; output 16647 = V 9652) and 16804 (type 265, output 16823 = V 9929 = V 9933). V 9933 runs up x 9930 to column 13 11041, the burst gate. Same gating wire V 8612 and reset V 8515 as the sync latch.
- **Opens at 10:** row 16893 <- jog x 8740 <- via (8643, 16932) <- V 8643 <- 17308 over column 15 <- V 7896 = the count-10 gate (column 16 16729). (It does not open the outer window, as first written here.)
- **Closes at 15:** row 16717 <- V 8333 <- column 15 NAND4 17607 (output 17623; inputs 17658 = h1, 17693 = h0, 17730 = h2, 17763 = h3). It fires at every count ending in 15, only the first one matters.
- **So the burst is 5 counts = 80 crystal clocks = 10 cycles of 3.58 MHz (2.79 us), starting 2 counts (1.12 us) after sync ends at 8.** NTSC asks for about 9 cycles, so this checks the count numbering. If sync really ends at 7 on some chip, the gap would grow to 3 counts.
- **No gate seen that stops the burst during field sync:** the burst gate takes only this window and the mono bit.
- V 8451, on the row below the NAND4, passes over.

## COMPOSITE VIDEO JOINED TO THE PIN; the voltages are inferred, not read (2026-12-22, later)
Each of the three level wires goes through one large inverter (input on the first row, output on the middle row) to one input of the CVIDEO pad. Followed by eye wherever wires jog, stack or cross a cell.
- **a -> top input.** V 12073 -> 11146 over column 11 -> V 13180 -> 11392 over column 10 -> jog to 11430 over column 9 -> V 15750 -> **driver column 8 19186 (type 156)**, out 19289 -> V 17093 -> 19254 over column 7 -> 19192 over 6, 5 -> V 20359 -> 19090 over 4 -> 19581 over 2 -> pad.
- **b -> centre input.** V 7305 -> 9357 -> 9501 -> V 9827 -> 9468 over column 13 -> V 10996 -> 9747 over 12 -> jog x 12215 -> 9857 over 11 -> V 13862 -> 9998 over 10 -> V 15003 -> 10489 over 9 -> V 16398 -> 11227 over 8 -> V 19552 -> **driver column 0 15208 (type 158)**, out 15300 -> V 25180 -> pad.
- **c -> bottom input.** V 10908 -> 8806 over column 12 -> V 12545 -> 9890 over 11 -> V 13432 -> 10033 over 10 -> V 14616 -> 10697 over 9 -> V 15462 -> 11680 over 8 -> V 16987 -> 11753 over 7 -> V 18496 -> 11930 over 6 -> V 19845 -> **driver column 5 13925 (type 120)**, out 14026 -> jog -> 14064 over 4 -> 14102 over 3 -> 14207 over 2 -> 14248 over 1 -> V 24545 -> 14633 over 0 -> V 25077 -> V 25150 -> pad.
- **Correction:** the bottom input does NOT come from V 17506 / column 8 15350, as written further down.
- **Weakest link:** b crosses flip-flop column 12 9696 (type 71), the only copy on the chip, so no bare copy could be compared; an unbroken strip shows across it. The two type 54 crossings match a bare copy (column 11 6763).
- **Weights 4 : 2 : 1 for c : a : b, INFERRED from the die, then measured by Luc as 3.9 : 2.2 : 1 (1986) and 3.5 : 2.3 : 1 (1987), see the top.** Then sync = 0, black = blank = 2, greys 2, 3, 5, 7, burst 1 to 3. Sync is 2 steps below black, white 5 above, the burst +-1. At 20 IRE a step that is -40, +100 and +-20, the NTSC standard.
- **Not explained:** the pad's three inputs drive four gate stripes each (top: upper array; bottom: lower array; centre: two in each), apparently the same length. Three equal weights would make greys 1 and 2 the same, and colour intensities 0 and 1 the same.
- **A scope can settle it:** CVIDEO with palette 0, 16, 32, 48 in turn. Predicted steps above black 0 : 1 : 3 : 5, sync 2 below. Equal weights would give 0 : 1 : 1 : 2, sync 1 below.
- **Traps:** stacked vias at (25077, 14598 / 14633) and at x 25150 (15399, 15434, 15469, 15504) are different wires, and at (25180, 15470-15640) one wire lies over another. (17503, 15207 / 15243) is another false join.

## COMPOSITE VIDEO READ: hue, burst, mono and the level gates (2026-12-22; joined to the pin, see above)
Read with the tracer, checked on the metal and transistor photos. `verilog/gime_composite.v`, `check_composite.py` (proves the two tables below from the gates; it fails if one hue wire is swapped).
- **The colour clock is a delay line.** The clock divider's 3.58 MHz output (T, V 12662) enters a chain of eight latches and moves one latch per HALF crystal clock, because the clock pair V 13510 / V 13375 is swapped at every other latch. Eight latches with true and inverse outputs give 16 phases, 22.5 degrees apart. Order: c11 6025 -> c11 4350 -> c11 3831 -> c10 5265 -> c10 5582 -> c10 3235 -> c9 3161 -> c9 3558. V 13135 clears them. (Latch outputs: D-210 inverse, D-280 true, as before.)
- **Hue = colour bits D3-D0.** Fifteen five-input NANDs, each with four colour bits and one phase wire. Hues 1-11 are 11-21 half steps late (h + 10), hues 12-15 are 23-26 (h + 11). **One step of the 16 is skipped, between hues 11 and 12.** Two wide NANDs collect them, then a cell at c11 5191; its output is V 12254.
- **No colour** (c11 7563, V 12281): hue 0, colour 63 (six-input NAND c10 7697, so it detects all ones), or FF98 D4.
- **FF98 D4 = monochrome, confirmed by use.** Latch 90 -> inverter c13 6616 -> V 11154 -> V 12191. It stops both the colour and the burst.
- **Burst:** c12 5783 takes the phase wire V 13276 (hue 11's; the inverse is hue 3's) and FF98 D5 (latch 89), so D5 = burst phase invert as documented. Whether D5 = 0 gives hue 3 or hue 11 was not read at first (**READ since: hue 3, see "NINETEENTH BLOCK"**); by use it is hue 3, see "COMPOSITE VIDEO IS JOINED". Hue 3 fits a CoCo 3: yellow, which is close to the burst phase, is hue 4. The window comes on V 9933 from low in the chip, not followed.
- **Three outputs** a (c12 7563, V 12073), b (c14 8708, V 7305), c (c13 8490 / 8594, V 10908), each an OR of products. As a code {c,a,b}:

| | code |
|---|---|
| sync | 0 |
| blank | 2 |
| burst | 3 / 1 |
| grey, intensity 0-3 | 2, 3, 5, 7 |
| colour, intensity 0-3 | 5/1, 6/2, 7/3, 7/5 |

  So the brightest colours swing less, which fits their pale look, and black equals blank.
- **(ANSWERED on the 1987, "THE ANALOG PADS ARE READ": the switches are equal, three unequal resistors follow them.) OPEN, and it matters:** the voltages. In the pad (RGB pads are the same cell) the three inputs drive equal amounts of transistor: 4 gates x one half, 4 x the other half, 2 x both. Three equal units give only 4 levels, so either there is another block between a, b, c and the pad, or the units differ in a way not seen. a, b and c are each followed to column 9-16 cells but not joined to the pad's three wires. Do not read the code as a voltage.
- **Joined by elimination, not seen:** the vias at (12106, 8146) and (12106, 8180) must be one wire (all other ends are inputs).
- **Traps found:** V 12755 joins c12 5911 to c11 5774 only, not to c11 5911 (that error first put the burst on hue 7). V 9677 at c12 11003 is a separate wire from V 9794 at c13 11006.
- **Craig, CRESTEST.BAS, 1986 GIME:** screen 4 (CRES = 3) is one solid colour; screens 2, 3 and 5 show white, green and blue. Fits CRES = 3 = palette 0.
- **FF9E test programs:** `hwtest/FF9ETEST.BAS` (ours) and Luc Dion's GIMEF9E (not in this repo). VCC's source masks FF9D/FF9E with E0FF in CoCo 1/2 mode, so it does not ignore 64 and 128; the chip's mask is E03F (die, and both chips measured by Luc). Confirmed by running GIMEF9E in VCC 771267d (reported by the VCC session): 0, 1 and 32 match the chips, 64 and 128 move the screen by 512 and 1024 bytes. With E03F in a scratch build all six screens match.

## PALETTE TO THE RGB PINS, all six bits; composite sync goes on to column 11 (2026-12-22)
Followed with the tracer and checked by eye on the metal photo wherever wires jog or stack. In the staircase near (16000, 8700), D3 and D4 are matched by the order of the parallel tracks, not each followed alone.
- **Pads.** R, G, B and CVIDEO have the same circuit with three inputs: a top bar, a centre block, a bottom bar. On R, G and B the centre and bottom are one wire, so 2 bits per colour, the high bit driving two of three inputs. On CVIDEO all three are separate wires.
- **Drivers:** the same large inverter (types 120, 156, 171): input on the first row, output on the middle row.

| Colour bit | Palette bit | Flip-flop | Inverter above it | Selector | Driver |
|---|---|---|---|---|---|
| B low | D0 | c9 6734, D row 7102 | c9 6637 | c10 6508 | c3 12141 |
| G low | D1 | c9 5932, D row 6301 | c9, output 5881 | c10 6311 | c5 15544 |
| R low | D2 | c9 7293, D row 7663 | c9 7197 | c10 7221 | c5 14169 |
| B high | D3 | c9 8650, D row 9023 | c9 8557 | c10 6975 | c5 15298 |
| G high | D4 | c9 8058, D row 8465 | c9, output 8047 | c10 6764 | c10 7952 (type 118) |
| R high | D5 | c11 6763, D row 7134 | c11 6654 | c12 9030 | c4 14452 |

- This is the documented order R1 G1 B1 R0 G0 B0, for all six. The two ends were traced separately, so it also checks the palette memory's bit order.
- Flip-flop to inverter is taken from position (each inverter sits just above its flip-flop); the short wires between them were not each followed.
- **Selector (type 162):** output +0, one input +34 (left side), one +141 (right side, the palette flip-flop), select +175 = V 13434, shared. The left inputs come from the FF9A side of the chip, so palette or border colour is the likely choice. (CONFIRMED, see "BORDER COLOUR AND BLANKING".) Types 190 (G low, R high) are the same job with a different layout, not read.
- Flip-flop clocks V 13180 and V 13341, from column 10 7434 (type 138).
- **All six bits meet at one gate:** column 10 7697 (type 121), a six-input NAND, output V 13741 -> column 11 7552. It sees one extreme, all ones or all zeros. The six wires also run up to many gates in columns 9 and 10, rows 3500-6000, and R high and G high to columns 11-14. Probably the composite colour circuit. NOT READ.
- **Composite sync, corrected:** 8430 passes over column 9, jogs to 8393 over column 10, V 13214 -> column 11 8146 (NOR2 8124-8205) and 8253 (inverter 8229-8276). R high and G high reach the same cluster.
- **CVIDEO's three inputs** followed part way: top to column 2 19581; centre to buffer column 0 15208, then V 19552, column 8 11227 (a pass), V 16398; bottom to V 17506, column 8 15350 (WRONG for the bottom one, see the section on joining the pin).
- **Traps:** stacked vias at (15460, 10664 / 10697) and (15516, 10073 / 10140) are different wires; the staircase at x 15680-16100, y 8660-9060 shifts every vertical track one or more places right; row 6824 of column 9 and rows 6579, 6614, 6824 of column 10 are passes.
- Verilog: `verilog/gime_rgbout.v`. It only records the mapping. There is no proof, because there is no logic in it to prove.

## HSYNC AND VSYNC FOLLOWED TO THEIR PINS; the chip also makes a composite sync (2026-12-22)
`gime_syncout` in `verilog/gime_hline.v`, `check_syncout` (proved).
- **HSYNC = the timer's slow clock, one wire.** Output of flip-flop column 13 13999 (inverter 14315, row 14314): left to V 9883 and the timer (already known), right -> jog x 10700 -> 14358 over the latch column 12 -> V 12676 -> 14464 over columns 11, 10 -> V 14725 -> 14959 over column 9 -> via (16607, 14968) -> V 16607 -> 15172 across column 8 -> via (17284, 15172) -> V 17284 -> 20788, input of the strong driver column 7 20809 (type 167) -> out 20893 -> V 18504 -> 19639 over column 6 -> V 19223 -> 20518 over column 5 -> via (20236, 20518) -> V 20236 straight down to **pad 38 = pin 56 HSYNC**.
- **VSYNC, the same construction:** V 17633 -> 10568 -> V 19346 -> strong driver column 5 16451 (type 167), out 16535 -> V 19743 -> 19989 over column 6 -> V 18784 straight down to **pad 39 = pin 55 VSYNC**.
- **Polarity:** the driver is two inverting stages (acid photo), so it does not invert. V 17633 is high during field sync and the VSYNC pin is low then, so the pad cell must invert; HSYNC has the same driver type and a pad cell that looks the same. So hs is high during sync, like the latch V 9596, and the two flip-flops together do not invert. INFERRED from the measured pins, pad cell not read.
- **Composite sync:** column 8 14978-15198 (type 132, only copy). Inputs 15172 = hs, 15071 = V 17633 = vs. Transistors: NAND(hs, vs); OAI (hs OR vs) AND that NAND; inverter. So **hs XOR vs**. Output 14998 -> V 16064 -> corner (16064, 8791) -> V 15901 -> via (15901, 8430) -> 8430 (CORRECTED: this row only passes over flip-flop column 9 8058-8490; see the next section above for where it goes).
- **Traps, twice the same:** two wires on one track, their vias 35 px apart, joined by the tracer. x 17284: one wire ends at the via 15137, another starts at the via 15172 (the upper one belongs to the inverter column 8 13848). x 16607: 14930 and 14968. x 20236: 20482 and 20518. Two vias one above the other on one track = look at the photo.
- **Still open:** the 10 counts against the 9 measured on 1987 chips (the way to the pin adds no gate that could shorten the pulse, unless the two flip-flops do); the flip-flops' data pins. (The source of V 8612 is read now, see the top.)

## THE SCAN LINE ENDS ITSELF: 114 counts, count 0 twice; the horizontal sync latch is found (2026-12-22)
`verilog/gime_hline.v`, `check_hline.py` (proved; four broken copies fail).
- **End of line:** "112 and up" (column 17 NAND3 18297, V 6701 = V 7954, low when h6 h5 h4) runs right: 16961 over column 14 -> V 10263 -> 16790 over column 13 -> V 10824 -> 16664 over column 12 -> V 12030 -> 16277 over columns 11 and 10 -> x 13851/14790 area -> 16040 over column 9 -> V 16482 -> 14894 over column 8 -> x 17531 -> 16919 over column 7 -> jog x 18750 -> 16885 over column 6 -> V 19777 -> 16467 over column 5 -> V 20899 -> column 4 inverter 16336 (16364 -> 16329) -> V 21762 -> **D (15217) of the flip-flop column 3 14725**, clock 15252 = NOT CK/16, clear 15006 = reset V 19812.
- **Back again:** inverse output 14729 = V 21851 -> AND2 column 3 14560 (14624 and 14554 = reset, output 14659) -> **V 21671** -> 13398 over columns 4, 5, 6 -> 13395 over column 7 -> V 16985 -> 14753 over column 8 -> V 15720 -> 15833 over column 9 -> V 14921 -> 16351 over column 10 -> V 13554 -> 17500 over column 11 -> V 12202 -> 17673 over column 12 -> V 11587 -> 18187 over column 13 -> corner -> V 8329 = V 7437 = V 5626 = V 4160: the clear of all seven stages. Every jump between tracks looked at on the photo, except where the two rows meet near x 13851 (tracer only).
- **Length:** the flip-flop is one count late and still holds the clear at the next edge, so count 0 lasts twice: 112 + 2 = **114 counts = 1824 crystal clocks = 63.70 us.** Measured: 114 fast cycles (Luc Dion), 63.71 us (Daniel Spears). The same construction as line 0 of the frame.
- **Sync latch:** column 14 206-type 16944 (output 16997 = V 9596) with OAI21 17119 (output 17136), the same design as the outer window latch. Set by the 112 decode (16961), cleared by V 9150 (17207) = column 15 NAND4 20118: V 7575 (h3), V 7252 (NOT h4), V 7282 (NOT h5), V 6148 (NOT h6) = 8 to 15. Reset 17031 = V 8515 leaves it set. Both decodes pass only while V 8612 is low (16926, 17172).
- **So sync runs from 112 to 8 = 10 counts = 5.59 us, on the 1986 chip. CONFIRMED by Luc Dion, 5.6 +-0.1 (see the top). Before that:** the only measured width is 5.04 us = 9 counts, on 1987 chips (Daniel Spears). Either the chips differ or something here is off by one count. A width on a 1986 machine would settle it.
- **Picture end to sync,** from the counts: 112 - 101 = 11 and 112 - 93 = 19. Measured from HBORD to /HS on the 1987: 96 dots = 12 and 160 dots = 20. Right difference between the two widths, both one count longer; delays between not read. **(Explained: the 1987 sets sync at 113, and Luc's 1986 runs give 19.)**
- **To the timer:** V 9596 -> 11983 of flip-flop column 13 11685 -> V 10182 -> 13960 of flip-flop column 13 13999 -> V 7823. The timer's slow clock is this sync signal. Their data pins were not found. Read as delays, not dividers, because the measured tick is once per line.
- **(Read now, see the top; this route follows a different wire.)** the source of V 8612 (column 14 -> 16683 over column 13 -> 16800 over columns 12 and 11 -> via x 13583; not the reset V 13649, which is a different wire on nearly the same row).
- **CORRECTIONS:** the flip-flop column 13 11685 is fed by V 9596 (row 11983), not by V 10683 = gate column 13 11398, as the next section says. And x 17630 holds two wires: V 17633 (field sync) ends at 15069; the wire from 15104 down to 15487 is V 12084.
- **Trap:** row 16467 of the big driver column 5 16451 looks like its first inner node, but it only passes over (wires on both sides). Taking it for the node made field sync seem to clear the line counter, which would stop the frame.
- **Field sync driver, by the way:** V 17633 -> 10568 -> V 19346 -> column 5 16431, a strong driver with output V 19743 -> column 6 19989. Probably the way to the VSYNC pin.

## THE TIMER'S CLOCK IS READ: FF91 BIT 5 PICKS CRYSTAL / 8 OR THE LINE CLOCK (2026-12-22)
`gime_timer_clk` in `verilog/gime_timer.v`, proved in `check_timer.py`.
- **Driver of the count clock:** column 14 9789, a type 303 NAND2 (outer rows in, middle out): inputs 9815 = V 8860 and 9885 = V 8948, **output 9851** -> V 8512 and over columns 13, 12 (jog at x 12455), 11 -> V x 13263 -> 13210 over column 10 -> V x 14572 -> 12900 over 9 -> V x 15422 (12690-13982).
- **Fast side:** column 15 10659 NAND2, 10686 = V 8981 = latch 101's true output (FF91 D5), 10756 = **T, crystal / 8 = 279.4 ns** (jogs x 8979 and 7856, already known), out 10722 = V 8948.
- **Slow side:** column 15 10367 NAND2, 10370 = V x 7821 <- inverter column 15 10134 (in 10126 = V 8981), so NOT D5; 10442 = V 7823; out 10408 = V 8860.
- So 1 = 279.4 ns, 0 = V 7823: the documented sense, and Daniel Spears measured 279.4 ns.
- **V 7823 back to its source:** 10442 -> over column 14 -> V x 9883 (10444-14318) -> column 13 14318, output of the flip-flop column 13 13999 (type 78, inverter 14315 beside it). The same wire goes on over column 12 (14356) -> x 12676 (14357-14464) -> 14464 over column 11 to columns 10 and 9. Also an input (+140) of the clock selector column 16 10482, whose output V 5497 goes to columns 17 and 18. The flip-flop takes V 10182 from the flip-flop at column 13 11685, whose data looks like V 10683 = gate column 13 11398 (V 8797, V 7399, V 8620). **Not followed further**, so "the line clock is horizontal sync" rests on the documentation and the measurements.
- **Corrections and traps:** x 12676 holds two wires end to end (14219-14324 belongs to the FF99 / speed gates; the clock starts at 14357). x 15568 (13456-14192) is not the count clock, the tracer had joined them: it runs from column 11 14081 over 10 and 9 to column 8 14195. Column 9 12668 and 12796, suspected before, belong to the MMU. In type 105 (clock buffer) the middle row is NOT a pin (3 bare copies).

## CHECKED AGAINST REAL CHIPS: TWO PUBLISHED SETS OF MEASUREMENTS (2026-12-22)
Sources: **Luc Dion** (Frozenbeefpie), https://github.com/Frozenbeefpie/gime-measurements, 1986 and 1987 chips; **Daniel Spears**, https://github.com/coco-workshop/gime-data, 1987 chips. Read after the timer section below was committed (b720e45). Where a row says 1987 only, it doesn't test the 1986 die directly.

| From the die | Measured | Chip |
|---|---|---|
| Timer period N + 2 | N + 2 (Luc) | 1986 |
| Timer, 1986 cases: value 0 written while running gives an event on the next clock; FF95 then FF94 from a stopped timer gives N + 2, but N + 1 if a clock falls between; FF94 first gives N + 2; a reload already pending stays pending | the same, each one (Luc). `verilog/timer_cases.py` | 1986 |
| Enabling an interrupt whose signal is already active sets the flag at once | yes: vertical border (Luc, both chips), horizontal and vertical border, timer stopped at 0 (Daniel, 1987) | both |
| 20-byte rows step by 16 | yes (Luc) | both |
| 40-byte rows: one in 32 leads 256 bytes too low | seen on the 1986, absent on the 1987 (Luc) | 1986 |
| CRES = 3 is palette 0 | yes (Luc) | both |
| Lines per field = 10 freezes picture/border | yes, and the address runs on through all of memory (Luc) | both |
| End lines 233, 238, 249 / 260, 265, 276 | vertical border interrupt 235, 240, 251 / 262, 267, 278 lines after sync (Luc) | both |
| Start lines 68, 64, 51 at 50 Hz | 70-71, 66-67, 53-54 lines after sync (Daniel) | 1987 |

**So 201 lines for setting 01 at 50 Hz stands** (66 to 267), at least on the 1987 chip.

**Correction from this: a frame is 263 or 314 lines, not 262 or 313.** Luc reported the difference. The end-of-frame flip-flop (column 6 10471, output 10463 = V 19269) feeds the counter clear directly: column 6 11980 is a type 266, AND2, with inputs 12002 (flip-flop) and 12070 (reset), and 12037 only passes over. So the clear lasts one full line and **line 0 comes twice**. The latch V 17633 is then high for the last line, 0, 0 and 1: four lines, the measured length of field sync, and the end lines land exactly 2 lines later after sync than their numbers, as measured, all six. `gime_vstep`, `check_vframe`. Still by inference: that the flip-flop and the counter step together. The same delay (a registered end, then one clock of reset) makes the timer N + 2.

**Also new to us, from the measurements:** VCC-relevant 1986/1987 differences: FF9D taken at the first active line on the 1986, about 4 lines after sync on the 1987; the row step glitch when FF99 changes late in a line exists only on the 1986, and Luc's simulation of `gime_vrow.v` explains most of it (not the 80/40 and 5/4 changes).

**Open for Luc's machines:** 1986, line clock: writing FF94 to a RUNNING timer, no event pending, should give the first event after N + 1, then N + 2 (stopped start: N + 2). Also 1986: with the timer stopped at 0, writing FF95 alone should start it, because the load is held open (Luc's V0.6 report has an FF95-alone test, but its codes are not explained, so not compared). The FF9E POKE test in CoCo 1/2 mode.

**ANSWERED by Luc Dion, 2026-12-22, all three as predicted:** (1) FF94 alone on a running timer with no reload pending: first interrupt after N + 1 on the 1986 (M5_V0.6_1986 Z067-Z068, M5_V0.8_1986 Z034, Z036), then N + 2 (M5_V0.7_1986 Z053, Z055). (2) FF95 alone with the timer stopped at 0 starts it, first interrupt after N + 2, on the 1986 AND the 1987 (M5_V0.6 Z037-Z048, Z061, Z063). (3) FF9E in 32-column text, 1986 and 1987, with photos: 64 and 128 change nothing, 32 moves the screen by 8 rows, 1 moves it by 8 characters. Luc notes that the N + 2 in his table for FF95 then FF94 is for a stopped timer.

## THE TIMER IS READ: ALL 12 BITS, RELOAD, INTERRUPT. PREDICTED PERIOD N + 2 (2026-12-22)
`verilog/gime_timer.v`, `check_timer.py` (proved: gates; +1 through the ripple from every state; period for every N; seven broken copies fail).

**Written and committed before opening the two measurement repositories announced on Discord the same day (Frozenbeefpie/gime-measurements, coco-workshop/gime-data).** What the die says for the 1986 chip:
1. Writing FF94 loads the counter at once. Writing FF95 does not.
2. The event comes one count clock after the counter reaches zero, and the reload is then held for one full clock. **Period = N + 2 count clocks**, for N = 1 to 4095.
3. N = 0: the event goes active once and stays. The timer stops, no further interrupts.
4. The event wire is high for one full count clock (it matters because an enable bit set during that time should set the flag at once).
N + 2 is also the commonly documented 1986 figure, so 2 alone is not a surprise.

**Stages** (clear = AOI21 of reset, load, D; set = NAND2 of load, NOT D; so the stage holds the inverse and counts up):

| Bit | Latch | Flip-flop | Clear out | Set out | Clock from |
|---|---|---|---|---|---|
| 0 | 108 | column 16 3446 | column 16 4394 -> V 6787 | 4115 -> V 6882 | count clock, 3382 |
| 1 | 109 | column 16 4704 | column 15 4850 | column 16 4220 | bit 0, V 7317 (upper wire) |
| 2 | 94 | column 15 4195 | column 13 6463 -> V 8480 | column 14 4262 -> V 9216 | bit 1, V 7317 (lower wire) |
| 3 | 107 | column 15 3049 | column 15 3803 | column 15 3979 | bit 2, V 7988 |
| 4 | 47 | column 6 12155 | column 8 12833 -> V 17260 | column 8 13113 -> V 18835 | column 8 12658 -> V 17262 |
| 5 | 42 | column 7 12886 | column 7 12626 -> V 18268 | 12347 -> V 18208 | bit 4, V 18337 |
| 6 | **column 6 12889 (new, D6)** | column 7 13997 | column 7 14967 -> V 18358 | 14687 -> V 18150 | bit 5, 13502 |
| 7 | 48 | column 6 13265 | column 7 15106 -> V 18645 | 15316 -> V 18830 | bit 6, V 18706 |
| 8 | 74 | column 12 3787 | column 12 4686 -> V 11623 | column 13 4823 -> V 11493 | column 7 12136 -> V 17540 -> V 16214 -> x 16033 -> 4590 -> V 14372 -> V 13779 -> 4377 |
| 9 | 88 | column 13 4027 | column 13 5136 -> V 10723 | 5034 -> V 10319 | bit 8, V 10754 |
| 10 | 87 | column 13 3245 | column 14 3736 -> V 10078 | 3562 | bit 9, V 10321 |
| 11 | 75 | column 11 3131 | column 13 3844 -> V 11590 | column 12 3677 -> V 12116 | bit 10, x 12785 |

- **FF95 D4-D7 found:** latches 47, 42, column 6 12889 and 48, on the clock pair V 15955 / V 16364 / V 17420 / V 17390. Each stage takes the data bit its place in the chain calls for: that is the independent test. The link from the clock pair back to FF95's strobe is NOT followed.
- **Zero:** NAND4 column 14 5426 (low; out x 9672 -> 6255 over column 13 -> x 10686 -> 6364 over columns 12, 11 -> V 13674 -> 6612 over 10 -> 6754 over 9 -> V 16164), column 7 12676 (middle, V 17606), column 12 3372 (high; 3504 -> x 13192 -> 3610 -> 3683 -> x 16067 -> V 16250) -> NOR3 column 8 12535 -> V 17133 -> flip-flop column 8 14053.
- **Event** = its output 14439 = V 15470 = V 14251 = V 13242 = V 12175, crossing columns 9, 10, 11 on the way to the two interrupt gates and to the load gate.
- **Load gate:** column 12 11820 (type 255, OR2): 11844 = V 10878 = V 10284 = FF94's write pulse, 11878 = event, out 11914. The load wire: up V 12392 to the top; down V 12381 -> 12963 over column 11 -> x 13524 -> 13175 over 10 -> x 14835 -> 13003 over 9 -> 12904 over 8 -> V 17752.
- **Count clock (one net):** V 8512 -> 9851 over column 14 -> 9887 over 13, 12 -> V 12461 -> 9925 over 11 -> 13210 over 10 -> V 14569 -> 12900 over 9 -> x 15425 -> column 8 12692 (carry) and 13989 (event flip-flop). Its driver: see the section on the timer's clock.
- **By sense or by pattern:** the event flip-flop's output polarity (READ since, see "THIRTEENTH BLOCK"); "same edge as bit 0" (clock inverter and first stage laid out alike, types 290 / 292).
- **Pin rules:** type 255 / 254 (mirror) = OR2: out at +93 / -13, inputs at +24 and +58. Rows at the other end only pass over.
- **Traps:** V 17606, V 12381, V 13674, V 15419, V 8364 and V 10694 are each several wires on one track. V 10749 / V 11002 is FF94's clock (scratch label said FF98). A guess during the work that FF95 D4-D7 were the eight latches at the top of columns 9-11 was wrong: those are the pixel pipeline.

**Next (done, see above).**

## INTERRUPTS ARE READ: FF92 AND FF93 COMPLETE, IRQ AND FIRQ FROM SOURCE TO PIN (2026-12-22)
`verilog/gime_irq.v`, `check_irq.py` (gates proved, flip-flops stepped by the solver; six broken copies fail). `gime_regsel.v` now has FF93.

**Shape, the same twice:** event AND enable bit (AND2) -> clock of a flip-flop whose data input is tied high -> two NOR3 -> NAND2 -> NAND2 with the master enable -> driver -> pin.

**The pins:**

| Pin | Route |
|---|---|
| IL2 | column 19 3098 -> 3240 = V 4221 |
| IL1 | V 7640 -> column 16 3102, out 3241 = V 7287 (tracer: BIG), row 5373 |
| IL0 | V 8807 -> column 15 5095, out 5235 = V 7608, row 5410 (columns 14-16) -> jog at x 6090 -> column 17 5478 -> V 5179 |
| IRQ | driver column 14 3121 -> 3177 -> column 13 3075 -> x 11190 |
| FIRQ | driver column 14 3330 -> 3387 -> column 12 3325 -> x 12430 |

**Last gates:**
- IRQ: NAND2 column 14 3892 = V 9154 (enable) and V 8868 (any) -> V 9594. V 8868 = NAND2 column 15 8215 of V 7403 and V 8836.
- FIRQ: NAND2 column 14 7570 = V 8357 (enable) and V 11325 (any; column 13 7652 -> V 12362 -> x 12345 -> column 11 14708) -> V 9623 -> x 9622 -> 3492. V 11325 = NAND2 column 11 14687 of V 13674 and V 12644.
- **Enables = FF90:** latch 110 (D4) = FIRQ. Column 16 6108 (D = V 6174 = D5, clock V 7337) = IRQ. As documented.

**IRQ sources (NOR3 column 17 4753 -> V 6120 / V 7403; NOR3 column 14 15655 -> V 8817 -> V 8836):**

| Bit | Event | Enable (FF92) | AND2 | Clock buffer | Flag, out |
|---|---|---|---|---|---|
| 0 EI0 | IL0, V 5179 | latch 133, 5893 -> V 4769 | column 18 5577 | V 4771 -> column 18 5464 | column 18 4858 -> V 5656 |
| 1 EI1 | IL1, V 7287 | column 16 7685 (NEW latch) -> V 7437 | column 16 5339 | V 6090 -> column 17 3951 | column 17 4060-4656 -> V 6121 |
| 2 EI2 | IL2, V 4221 | latch 128 | column 19 3842 | V 4773 -> column 18 4146 | column 18 4244 -> 4639 -> V 5720 |
| 3 vertical border | V 12408 (column 12 17186) | latch 84 -> V 12087 | column 11 16397 | V 12317 / V 10790 -> column 13 16929 | column 13 16324 -> V 10110 |
| 4 horizontal border | V 11469 (column 12 10552) | latch 93 -> V 10667 | column 13 17263 | V 10233 / V 8519 -> column 15 17201 | column 15 16596 -> V 8614 |
| 5 timer | V 12175 (column 12 11878) | latch 83 -> x 12015 | column 12 15486 | V 10979 -> column 13 18278 | column 13 17686 -> V 10143 |

- **FF92 D0-D2** are on V 4210 / V 4244 (D1 also V 5685), which are V 8398 / V 8847 across column 15 row 11767. The old label "lpr" for that pair was wrong.

**FIRQ side:**
- **FF93's write gate:** 0011 -> V 10268 -> row 13542 over columns 13 and 12 -> V 12677 -> column 11 13485 -> V 13490 -> NOR3 column 10 14920 (strobe V 13254 at 14990, write wire at 14954) -> V 13488 -> column 11 15164 -> V 13252 / V 13352.
- **Enables:** latches 70, 53, 54, 61, 72, 60 = D0-D5.
- Flags: columns 10 14064, 10 15935, 9 17224, 10 18162, 11 18670, 11 19402. NOR3s: column 10 15270 -> V 13674 (inputs V 14726, V 14315, 15304), column 11 18143 -> V 12644 (V 13846, V 12667, V 12640).
- Event gates read: timer, column 11 17968 (V 13785, V 12175 -> V 12730); IL2, column 10 14794 (V 14598, V 4221 -> V 13790). The other four are read since, see "THE SIX FIRQ EVENT GATES OF THE 1986, ALL READ" (2026-12-25).

**Reading a register clears its flags:**
- (V 5201 and V 13519 are the READ SELECTS, not the clears. See "THE 1986 CLEARS ITS INTERRUPT FLAGS THE SAME WAY".) V 5201 = V 8899 = clear of all six IRQ flags = NOR3 column 17 11478 of number 2 (V 5492) and V 5493.
- The NOR3 next to it, column 17 11350, has number 3 (V 5705) and V 5467 -> V 6130 -> column 16 13575. The FIRQ clear is V 13519. (The link is followed now, see the top.)
- Numbers 2 and 3 come from a second decoder, NAND5s in column 17 11792 and 12037. V 5493 / V 5467 are page strobes (NAND5 column 17 11106 / 10896).

**Settled since:** a falling edge at the pin counts, and the flags' other shared input is their clear. **Not settled:** the event sources themselves; the second users of IL0-IL2 (column 15 4195, column 13 4027, column 16 13517), probably for reading.

**Prediction, untested:** the enable bit sits in front of the clock. So setting an enable bit while its event wire is already high should set the flag at once.

**(Done, see "WHEN THE 1986 TAKES A REGISTER WRITE".)** Next was: the write wire, V 6523 and V 5220.

## REGISTER DECODERS FINISHED EXCEPT FF93; THE SAM BITS ARE CONFIRMED BY ADDRESS; "FF9B" WAS WRONG (2026-12-22)
`verilog/gime_regsel.v` (`gime_regsel`, new `gime_sam`), `check_regsel.py` (proved; six new broken copies fail).

**CORRECTIONS to the section below:**
- **There is no FF9B register.** The decoder for 1011 feeds only the set gate of a SAM bit at FFCB. The same A0-A3 decoders serve FF90-FF9F and FFC0-FFDF.
- **The NOR3s' third input is NOT reset.** Reset is a different wire (low when active): it enters the latches and SAM bits of column 14 from V x 9030. The NOR3 wire comes from V x 8500 there, and is V 13344 in column 10. The tracer had joined the two. The gates need it low, so it is probably R/W (low = write). **(Not R/W: it also gates read selects. By use NOT E, see "THE 1986 CLEARS ITS INTERRUPT FLAGS THE SAME WAY".)** Its source is not traced.

**The rest of the registers:**

| Register | Decoder | Route |
|---|---|---|
| **FF92** | column 14 14432 (0010), V 9300 | NOR3 column 13 13772 -> V 9811 -> column 14 15077 -> V 8398 / V 8847 = latches 84, 93, 83 (D3, D4, D5). D0-D2 not found. |
| **FF99** | column 13 14819 (1001), V 11441 | row 14392 over columns 12 and 11 -> V 13683 -> NOR3 column 10 13642 (in 13734, strobe 13663, out 13629) -> V 13693 = the clock V 13692 |
| **FF9C** | column 16 11702 (1100), V 7493 | NOR3 column 15 11555 -> V x 7280 -> 7046 over column 16 -> 6975 over column 17 -> 6930 over column 18 -> V x 4210 -> 6313, buffer column 19 6249 -> V 3781 -> 4773, clock buffer in column 19 type 35 (start + 442, as on FF91: column 14 8921 + 440) |
| **FF9D** | column 12 14892 (1101), V 12350 | over column 11 14815 -> V 13453 / V 13442 -> NOR3 column 10 13783 -> V 14314 -> two-stage buffer 13942 -> 14009 -> V 14348 -> clock buffer column 10 15422 (corrected 2026-12-24) |

- Strobe in columns 10-13: V 10054 -> 13275 over column 11 -> V 13221.
- **(FF93 and FF92 D0-D2 are found since, see the section above.)**
- **FF93:** decoder 0011 with reset at column 14 14641 -> 14796 -> V 10268. Its two loads are both SAM bits. No write gate for FF93 found.

**The SAM bits.** Each is an OAI21 (set, odd address) cross-coupled with an OAI211 (clear, even address, reset). The earlier names came from use; the addresses agree wherever both inputs are read:

| Bit | Documented | Clear / set number | Strobe | Cells |
|---|---|---|---|---|
| V0 | FFC0/1 | 0 / 1 | right-hand strobe | column 15 10484 / 10228 |
| V1 | FFC2/3 | 2 / 3 | V 10083 | column 14 13057 / column 13 13493 (NEW) |
| V2 | FFC4/5 | 4 / 5 | right-hand strobe | column 15 9844 / 9681 (NEW) |
| F0 | FFC6/7 | not traced | V 17037 = V 13387 | column 7 18295 / 18471 |
| F1 | FFC8/9 | 8 / not traced | V 10083 | column 13 14597 / column 12 14635 |
| F2 | FFCA/B | A / B | V 13387 | column 10 15095 / column 11 15336 |
| F3 | FFCC/D | C / D | V 13387 | column 11 14511 / 14779 |
| F4 | FFCE/F | E / F | right-hand strobe | column 15 17466 / 18478 |
| F5 | FFD0/1 | 0 / 1 | V 8204 | column 14 11883 / 11733 |
| F6 | FFD2/3 | 2 / 3 | V 8204 | column 14 12325 / 12188 |
| R1 | FFD8/9 | 8 / 9 | V 12265 | column 11 14163 / 14324. By elimination: F1 already has 8 / 9 in FFCx; confirmed by use, its output 14359 is the RAM cycle's speed select. (Not the flip-flop column 10 14255, it only passes.) |
| TY | FFDE/F | ? / F | V 8204 | column 15 19383 / 19688. Set side read only. |

- **V 8204 = low for FFD0-FFDF:** column 15 14987, NAND8 with A4. That F5 and F6 hang on it while F0-F4 and V0-V2 do not is the documented split.
- **The FFC0-FFCF strobe** is on three wires: "right-hand", V 10083 and V 13387. By use. Column 15 13823 (NAND8, NOT A5, A6, V 6523) is probably its gate (it also takes NOT A4 twice, R/W and E, read since). Not followed to all three.
- **Trap:** the right-hand strobe is called V 5667 by the tracer (rows 9778, 9988, 10617, 13849, 17448, 18568 of column 15). That is a false join with FF9E's clock.
- V 10329 / V 9151, V 13649 and the wire at x 9030 all sit on the reset input of these cells: all reset, low when active.

**Next:** FF93 and the interrupt logic from IL2 (V 4221); the source of the write wire (V x 8500), V 6523 and V 5220; TY's use (ROM / RAM map).

## THE REGISTER ADDRESS DECODERS ARE READ, MOST OF THEM (2026-12-22)
**Partly corrected by the section above: FF9B, the "reset" input, and the open list.**
`verilog/gime_regsel.v`, `check_regsel.py` (proved; six broken copies fail).

**How it works.** Each register has a 4-input NAND on A0-A3 (types 204, 205, 68). Its low output goes to a NOR3 (types 257, 258, 259) with a page strobe and one common wire. The NOR3 output goes to a clock buffer (types 105, 85, 99, 35, 89, 112, 138), and that gives the latch clocks C and CB.

| Register | Decoder | Route to the latches |
|---|---|---|
| **FF90** | column 16 11528 (0000) | out 11665 -> V 7235 -> row 10581 over column 15 -> V 8379 -> NOR3 column 14 10893 -> V 8720 -> buffer column 15 12544 -> V 7337 |
| **FF91** | column 16 11311-11471 (0001) | V 7488 -> row 10264/10268 over column 15 -> V 9076 -> NOR3 column 14 11035 -> V 9731 (x 9695) -> buffer column 14 9361 -> V 9886 / V 9856 = latches 80, 92, 101, 102 |
| **FF94** | column 16 11876 (0100) | V 7947 -> NOR3 column 15 10788 -> V 10284 -> column 13 7720 -> V 10749 / V 11002 = latches 74, 88, 87, 75 (D0-D3) |
| **FF95**, low four bits | column 16 10936 (0101) | V 7911 -> NOR3 column 15 11099 -> V 7916 -> column 15 11803 -> V 8766 / V 9174 = latches 108, 109, 94, 107 (D0-D3) |
| **FF98** | column 13 14993 (1000) | out 14975, V x 11375 -> NOR3 column 13 13179 -> V 10149 -> column 13 6847 -> V 10133 / V 9019 |
| **FF9A** | column 13 15762 (1010) | V 11596 -> column 12 15032 (NOR and buffer in one cell, strobe V 12618) -> V 12115 / V 12027 = six bits, D0-D5 |
| **FF9E** | column 15 12963 (1110) | V 7867 -> NOR3 column 15 13695 -> V 7934 -> buffer column 15 13351 -> V 6556 / V 5667 |
| **FF9F** | column 15 13171 (1111) | V 7771 -> NOR3 column 15 14208 -> V 7285 -> inverter column 16 14182 -> V 6220 -> buffer column 17 14526 -> V 5576 / V 5605 |

- **So latch 80 is FF91 bit 0, the task bit.** Before this it was a guess from use. FF90, FF98, FF9E and FF9F were named from use too; their numbers now say the same.
- **FF92 to FF95:** the 12-bit timer's top half (FF94) is four bits, as documented. FF95's D4-D7 are not found. FF92 and FF93 are not found.

**Page strobes** (all low when active). A4-A7 true or inverted; V 6797 = high for FFxx; V 6765 = NOT A6; V 4653 / V 7807 = NOT A5; V 7292 = NOT A7:

| Wire | Gate | Range |
|---|---|---|
| V 7416 (= V 8798 = V 10054) | column 16 13261, NAND6: A4, NOT A5, NOT A6, A7, FFxx, V 6523 | FF90-FF9F |
| V 7873 | column 16 12716, NAND5: NOT A7, NOT A6, A5, FFxx, V 5220 = NOT A4 | FF20-FF2F (first written FF20-FF3F) |
| V 7481 (= V 9057 = V 10146) | column 16 14565, NAND5: A7, NOT A6, A5, FFxx, V 5220 = NOT A4 | FFA0-FFAF (first written FFA0-FFBF) |

- **What selects the MMU registers:** V 7481 -> inverter column 13 13285 -> V 10729, the select of the mapper's four address switches. High for FFA0-FFAF. **(CORRECTED 2026-12-24: V 5220 is NOT A4, so the palette page does not switch it.)** Which of the two arrays is written is decided elsewhere, not read (strobe V 19552).
- V 6523 (inverter column 17 12783) = NOT R/W; V 5220 = NOT A4 (see "WHEN THE 1986 TAKES A REGISTER WRITE").
- The NOR3s' common input is the "BIG" net that also reaches the latches' clear pins, so probably reset, high when active. By use.

**The chip's FF22 copy is confirmed, and it obeys FF23 like the PIA.** Two more decoders use the FF20-FF2F strobe:
- 0010, column 15 12370 -> V 7935 -> NOR3 column 15 12810 -> V 8754 -> AND2 column 14 12502 -> V 9998 -> column 14 10758 -> V 9146 / V 8894 = latches 97, 98, 103, 100, 111, 99 (D2-D7).
- 0011, column 15 11985 -> V 7882 -> NOR3 column 15 12196 -> row 12294 -> V 9070 -> column 14 12981 -> storage cell column 14 12795, whose data is V 8903 = **data bit 2** -> V 9781 -> the AND2's other input.
- So FF22 is copied only while FF23 bit 2 is 1. In the PIA that bit picks the data register over the direction register, so this is the right thing to do. **(CORRECTED 2026-12-24: A4 IS decoded, through V 5220 = NOT A4. FF32 and FF33 do not reach the copy.)**

**Still open:**
- **FF99:** decoder 1001 at column 13 14819 -> V 11441 -> row 14392 over column 12 -> column 11 14324, an OAI21 with V 12265 and V 12676; its output V 13559 goes on to column 11 14163 and column 10. NOT a NOR3 like the rest. V 13559 goes on to the RAM cycle: this pair is the SPEED bit, not FF99's write gate. FF99's clock V 13452 comes from NOR3 column 10 13642 (section "THE 1986'S SPEED WIRE"); V 10213 is not followed.
- **A decoder for 1011 exists** (column 13 15762-16088, V 11371) and ends in the same kind of OAI21 (column 11 15336). FF9B is not a documented register. What it does is not read.
- **FF9C:** decoder 1100 at column 16 11702 -> V 7493 -> NOR3 column 15 11555 -> V x 7280, up to 7040 -> column 17 6980 (V 6469). The last step to V 3749 / V 3715 is missing.
- **FF9D:** no 1101 decoder found.
- Column 17 has a third pair of decoders for 0010 / 0011 (11792, 12037) with A0-A7 page gates 10896 and 11106. Read-back or another page; not read.
- Latches 83, 84, 93 (V 8398 / V 8847): register not known.

**Traps:**
- V 9856 is two wires: 9117-9985 (FF91's CB) and 10022-10692. Same for V 7279 (11559 up to 7061 is a separate wire). "V 11374" at column 13 13192 and 14975 is NOT A2 but number 8.
- NOR3 types 257-259 and 244: the output is at the end with ONE contact on the wide strip. NAND4 / NAND5: the output is at the end with one contact on the series strip.
- Type 265 is an OAI21, type 270 an OR2, type 266 at column 14 12502 an AND2, type 336 an inverter.

**Next:** FF99 and FF9C to the end, FF92 / FF93; V 6523 and V 5220; the array write strobes; then the interrupt logic from IL2 (V 4221).

## THE MAPPER ENABLE IS READ (FF90 D6, FF90 D3, addresses FE00-FEFF); A0/A1 CONFLICT SOLVED (2026-12-22)
`verilog/gime_mmu.v`, `check_mmu.py` (proved; six broken copies fail).

**A0 / A1: the trace had started one pad too far right.** Checked on gime86metal.tif, top-left corner:

| Pad | Pad x (metal) | Wire leaves at | Receiver and buffer | Net |
|---|---|---|---|---|
| **A1** (pin 26) | 2046 | x 2560, steps right to x 4200, down | column 19: in 3553, out 3728 | V 4192 -> 3905 over column 18 -> V 5411 -> V 6337 (11913-15567, = V 6335) -> jog x 6548 -> V 7476 -> **V 8872** |
| **A0** (pin 25) | 4500 | x 4035, right to x 5488, down | column 18: in 3835, out 4012 | V 5381 -> ... -> V 7550 -> **V 13196** |
| IL2 (pin 24) | 5928 | x 6390 -> V 6516 | column 19: in 3098, out 3240 | V 4221 -> column 15 4363, column 13 4472, column 16 13648, column 10 14816 |

- So the use-based names were right and the pins are as on the schematic. A0-A3 and A13-A15 are now all traced from their pads. V 4221 is IL2, a start for the interrupt logic.
- V 8872's other ends, all loads or crossings: V 12058 -> V 13414 -> 17575 -> jog -> V 13713 -> column 10 17434 -> V 14923 (17366-17436 only) -> column 9 17366 -> V 16206 -> column 8 NAND4s 18695, 18903.
- **Trap:** V 14923 at 17331-17470 is three wires (17331; 17366-17436; 17470). The tracer joins them.
- Type 382 (35 tall) is a full inverter. Column 15 15722: in 15738 = A1, out 15703 = V 7101 = NOT A1.

**The enable gate.** select = NAND2(FF90 D6, NAND2(FF90 D3, top)):

| Signal | Route |
|---|---|
| FF90 D3 | latch at column 16 19265, output 19509 = V 6752 -> **row 20940**; also column 16 20242, column 17 20384. Same output pin as latch 113 (D6), so the same sense. |
| NOT page FE (**CORRECTED 2026-12-24:** first read as seven inputs, NOT FE00-FFFF) | column 14 NAND8, 16250-16562: **NOT A8 16263 <- V 9653 <- 15842 = inverter of 15879 = A8**, A9 16297, A10 16333, A11 16367, A14 16404, A12 16437, A13 16475, A15 16508 -> out 16542 = V 8781 -> V 7225 / V 6849 -> column 17 20485 -> V 5413 |
| top | column 18 inverter 21331-21413 (in 21393, out 21320) = V 5532 -> 19507 over column 17 -> V 6117 -> **21010** |

- A14's wire V 10206 / 10212 is one wire from 12492 to 16404 (checked over the whole length).
- **Meaning:** FF90 D3 = 1 forces the mapper off for FE00-FEFF (corrected 2026-12-24, was FE00-FFFF), so those addresses always go to 7FE00-7FEFF. This is the documented "constant RAM at FExx" bit (MC3). It confirms FF90 D3 independently of the data bus.
- **The FFxx detector is next to it:** column 14 NAND8, 15934-16260, A8-A15 -> out 15947 = V 7279, low for FF00-FFFF.
- **"Last 8K block":** column 17 21090-21311, a NAND of six mapped bits (A14 = V 6088, A15 = V 6203; the other four by use) -> V 5622 -> inverter column 18 20529 -> V 4771. Column 18 20074-20296 combines it with five more wires, V 5413 among them. Not read further; probably ROM and chip-select decoding.
- **Type 315** (82 tall) is an inverter with two fingers: middle row passes over, one end row in, the other out. The output row has ONE contact on the left side, the input row two (3 copies agree).

**Doubt about types 342 / 337 / 290 settled: no result changes.** They are the clock inverters beside flip-flops. The middle row has a via in every copy and is the input. The far outer row has none; a wire there belongs to the neighbouring flip-flop (column 5 11791 carries that flip-flop's own inverse output). So V 14790 there ties a pin of the neighbour high. No earlier result used the outer rows as outputs.

- **Not read:** the driver and sense of the register select V 10729; the strobe V 19552. (The sense of the array's outputs is READ since: "A BIT COMES OUT OF THE MEMORIES AS IT WAS WRITTEN".)
- **Next:** the register address decoders in columns 12-16 (they take A0, A1, NOT A1, A2, A3, V 6849): they give each register's number directly, V 10729's driver, and a test of latch 80 = FF91.

## THE MAPPER'S ADDRESS SIDE IS READ; CORRECTION: with the mapper off, A16-A18 are constants, not gates (2026-12-22)
`verilog/gime_mmu.v` (new module `gime_mmu_addr`), `check_mmu.py` (proved for any register contents; four broken copies fail).

**CORRECTION to the section below (published for a short time).** It says three gates supply A16-A18 with the mapper off. Wrong:
- A17: V 9605 is two wires, with a gap between the via rings at 11422 and 11493. The NAND2 at 11493 belongs to the lower one. The upper one ends on row 11422 of column 14, a supply strip with ONE contact on the right side instead of two and an extra via onto the right-hand rail. That is a **tie-high cell**.
- A16: V 14790 crosses the same kind of strip at column 9 row 17820. It also feeds first inputs of wide NANDs (column 9 19321, 19776, 20335): spare inputs tied high. It is not "NOT V 14632".
- A18: V 16111 reaches the selector and inputs of three NAND8s in column 8 (19845, 20403, 20717) and no output. Row 20717 is an input, not the output. So it is a constant 1 too; the tie itself is not found (inferred). **(FOUND since, 2026-12-25, see "THE 1986's A18 TIE".)**
- This is the documented behaviour: mapper off = blocks 38-3F.
- **(Settled, see the section above.)** Doubt raised: the outer rows of the two-gate cells 342, 337 and 290 (column 9 17191, column 10 18133, 14642, 16003) sit on this tied net, so in those copies an outer row is not an output. The rule "input middle, outputs outer rows" for types 342 / 337 needs rechecking wherever it was used.

**The array's address wires** leave its right side at the top and turn down at y 8600-8900 (50x stitch). There are five, plus one more from the control block:

| Wire | Route | Ends at |
|---|---|---|
| V 19581 | column 6 10882 -> V 18593 -> column 7 11545 -> V 17050 -> column 8 11714 -> V 15856 | selector column 9 12794 |
| V 19737 | column 6 10045 -> V 18224 -> column 7 9309 -> V 17585 -> column 8 11331 -> V 15854 -> column 9 9894 -> V 14331 (lower) -> column 10 10279 -> V 10921 | selector column 13 12458 |
| V 19638 | column 6 14410 -> V 18547 -> column 7 14480 -> V 14634 -> 15897 over columns 9-11 -> jog x 12550 -> 15998 -> V 10978 | selector column 13 16266 |
| V 19609 | column 6 10847 -> V 18254 -> 11473 -> V 17079 -> 11575 -> V 16619 -> column 8 8851 -> jog x 15940, 15785 -> column 9 8744 -> V 14650 -> column 10 10067 -> V 13432 (lower) -> column 11 10517 -> V 12689 -> column 12 11110 -> V 10682 | selector column 13 11181 |
| V 19552 | column 8 11227 -> V 17051 -> 11404 -> V 18840 -> 11545 -> V 19393 -> 11897 -> V 20407 -> 12004 -> 12111 -> V 23207 -> 12185 -> V 24640 | input of the large buffer column 0 15195; probably a strobe, driver not read |
| V 19665 (control block) | row 14166 over columns 6, 7 | not followed |

**Correction:** the list in the older "Next" had V 19702 instead of V 19737. V 19702 is the font ROM's row wire W2.

**Four selectors, one select wire** (V 10729 -> column 11 11600 -> V 13792 -> column 10 14502 -> V 14869):

| Register bit | Selector (out / normal / other / select) | Normal input | Other input |
|---|---|---|---|
| 0 | column 9: 12794 / 12827 / 12934 / 12968 | **A13**: V 14230 -> 14851 = V 9987 | V 14640 -> 14744 -> V 13196 = A0 |
| 1 | column 13: 12458 / 12492 / 12598 / 12633 | **A14**: 12542 -> V 12620 -> 12719 -> V 13482 -> 12932 -> V 14402, unbroken to 21277 | V 8872 = A1 |
| 2 | column 13: 16266 / 16231 / 16126 / 16091 | **A15**: V 9742 | V 9902 = V 6825 = **A2**, from its pad |
| 3 | column 13: 11181 / 11215 / 11321 / 11356 | V 11640 = output of **latch 80 (D0)**, column 12 | V 10115 = V 6858 = V 5181 = **A3**, from its pad |

- Latch 80 is the task bit FF91 D0: right data bit, right place. Its clock group also holds latch 101 = D5 (FF91 D5 is the timer source bit). Inferred, not decoded.
- V 8872 = A1: column 15 15738 -> V 7476 -> column 16 15600 -> jog x 6548 -> V 6335 -> column 17 15107, the low processor input of the Z0 selector. The same input of Z1 is A2 and of Z2 is A3, both now traced from the pads, so the "low processor half = A(pin+1)" pattern is confirmed for them.
- **(SOLVED, see the section above: wrong starting pads.)** OPEN CONFLICT. The pad labelled A1 (pin 26, Sopko schematic) goes to column 18 3835, buffer out 4012 = V 5381 -> column 17 12182 -> V 6495 -> column 16 11346 -> V 7550 -> column 15 13256 -> V 8422 -> column 14 14655 -> V 9746 -> column 13 14834 -> V 10861 -> column 12 14915 = **V 13196**, which by use must be A0. V 5381 was checked over its whole length: one wire. The A0 pad's wire goes to V 4221, which ends at column 16 13648 and column 10 14816 and not at V 8872. Either one step in these chains is wrong or the two pins are the other way round. V 8872's driver is not found.
- **Not read (both READ since: V 7481 above, and "WHICH LEVEL OF THE SWITCHES PICKS WHICH SIDE"):** the select's driver and sense. (V 6117 and row 20940: read, see above.)

## THE MEMORY MAPPER'S OUTPUTS ARE READ; right array = MMU, left = palette (the working guess was backwards) (2026-12-22)
`verilog/gime_mmu.v`, `check_mmu.py` (proved through to the pins with `gime_zmux.v`; three broken copies fail).

**Array outputs.** Each column has one output beside its data-bus wire. Left to right the left array is D5..D0, the right array D0..D5. Outputs just under the arrays: right D0 V 18439, D1 V 18750, D2 V 18139, D3 V 18410, D4 V 18283, D5 V 19306; left D0 V 18343, D1 V 17402, D2 V 17085, D3 V 17112, D4 V 17052, D5 V 17266.

**Six two-way selectors** (types 150, 126, 127, 146 are the same circuit). From the output end: +0 out, +35 array, +140 mapper off, +175 select.

| Bit | Array route | Selector (out / array / off / select) | Off value | On to |
|---|---|---|---|---|
| D0 = A13 | column 7 14515 -> V 17502 -> 15206 over column 8 -> V 15564 | column 9: 15936 / 15901 / 15797 / 15761 | V 9987 = processor A13 (column 9 20718) | V 14348 -> 15618 -> V 11995 -> 15543 -> V 10860 -> 15598 over column 14 -> V 7839 -> V 6096 = Z4 |
| D1 = A14 | column 7 19290 -> 19390 over column 8 -> V 16500 | column 9: 21101 / 21064 / 20961 / 20928 | V 14402 = processor A14 (column 9 21277) | V 14170 -> 20785 -> V 12365 -> 20880 over column 12 -> 20807 -> V 9920 -> 21329 = Z5 |
| D2 = A15 | column 7 17302 -> 17371 -> V 16603 -> 18031 -> V 14250 -> 18621 -> V 12082 -> 18721 -> V 10222 | column 14: 19198 / 19233 / 19340 / 19374 | V 9742 = processor A15 (below) | V 7340 -> V 6203 = Z6 |
| D3 = A16 | column 7 14548 -> V 17572 -> 15522 -> V 16546 | column 9: 16145 / 16112 / 16007 / 15970 | V 14790 = NOT V 14632 (column 12 12471, an AND) | 16772 -> V 13194 -> 16873 -> V 12555 (lower) -> 18753 -> V 11620 -> 19442 = Z7 |
| D4 = A17 | column 7 9938 -> 10110 over columns 8, 9 -> V 14841 -> 10346 -> V 13501 -> 10730 -> V 12627 -> 11075 -> V 10279 | column 14: 11177 / 11212 / 11317 / 11352 | V 9605 = column 14 NAND2 11493 (V 8350, V 9765) | V 8927 = Z8 |
| D5 = A18 | column 6 17723 -> 17755 -> V 17183 -> 17822 -> V 16542 | column 9: 17960 / 17996 / 18100 / 18135 | V 16111 = column 8 NAND8 20717 | V 14627 -> 20854 -> V 13612 -> 20996 -> V 12575 -> 21132 = Z8 |

- **Order check, not assumed beforehand:** the array's D1 meets the processor's A14, D0 meets A13, D2 meets A15. The same bits then arrive at Z4, Z5, Z6, Z7, Z8, Z8, the order inferred for them earlier.
- **One select for all six:** V 9123 -> 19690 / 19702 over columns 13-11 -> V 13480 -> 19251 over column 10 -> V 14950. Driver: column 15 NAND2 (type 333), out 20981.
- **FF90 is confirmed.** That gate's input 20944 is the output 20910 of latch 113, joined by a U-turn on upper metal at x 8330. Latch 113 = D6 of the 8-bit register whose D7 is COCO. D6 of FF90 is the documented MMU enable.
- The gate's other input, 21013, is the output of column 16 NAND2 20975 (inputs 20940 and 21010 = V 6117). Not followed. By use it should force the mapper off for some addresses.
- **(WRONG, see the section above: they are tied high.)** With the mapper off, A16-A18 are not wired high. They come from the three gates above; their inputs are not read.
- **Left array = palette:** its address wire V 17006 comes from a two-way selector (type 186, column 8 15243) whose input V 17253 = row 15248 of column 6 = the inverse output of colour bit 0's flip-flop (D 15736). The other three selectors of that type in columns 7 and 8 (17162, 17842, 18855) share its select wire V 17313. (Corrected 2026-12-23: V 17123 was listed as a second select wire; it is processor A0, the other data input of the bit 0 selector.)
- **Traps:** V 12555 is two wires, broken between rings at 16838 and 16873 (upper = processor A15, lower = mapped A16). V 13194 is two wires, broken between 16735 and 16771. V 15017 breaks between 16112 and 16145. Row 11315 left of column 14 is two wires (V 9192 stops short of the cell). Row 8781 over column 6 drops to lower metal at x 19257 and runs under another wire to x 19306.
- **Processor A15:** pad -> 21696 -> column 9 21520 -> V 14919 -> 17470 over column 10 -> V 13280 -> 16838 -> V 12555 (upper) -> 16348 -> V 11046 -> 16231 over column 13 -> V 9742.
- **Senses:** select READ since, see "WHICH LEVEL OF THE SWITCHES PICKS WHICH SIDE". Array outputs READ since: true, "A BIT COMES OUT OF THE MEMORIES AS IT WAS WRITTEN".
- **Next:** the right array's address wires (V 19552 -> column 9 10489 and column 8 11227; V 19581 -> column 6 10882; V 19609 -> 10845; V 19638; V 19702 -> column 8 14098): A13-A15, the task bit and the write address. Then the inputs of the three off-value gates.

## The video address is a sum: row start + FF9F counter; Z0-Z7 = A1-A8 / A9-A16, Z8 = A17 / A18 (2026-12-22)
`verilog/gime_vsum.v`, `check_vsum.py` (proved with `gime_zmux.v`; four broken copies fail). The proof fills A12, A15-A18 and a zero carry into A3 with the same cells; those were not read then. (A12, A15-A18: READ since, see "THE VIDEO ADDRESS ADDER IS READ COMPLETELY".) (Carry into A3: read since, it is a tie to 0. A5-A8: read 2026-12-24, see "1986: A5-A8 OF THE VIDEO ADDRESS ARE READ".)

**Order of the data inputs in every selector:** S1 = 1: +35 (processor), +140 (video) = the high half. S1 = 0: +105 (processor), +175 (video) = the low half. Which half goes out first in time is not read.

| Pin | Low (video) | High (video) | Low (processor) | High (processor) |
|---|---|---|---|---|
| Z0 | A1 = Q of column 18 17358 (V 5268) | A9: NOR column 12 18127 = V 7840 | - | A9 expected (local 15460) |
| Z1 | A2 = Q of column 17 17312 (V 6123) | A10: NOR column 13 18574 = V 9592, V 7608 | - | A10 expected |
| Z2 | A3: NAND4 column 18 16818 = V 5240 | A11: NOR column 14 18673 = V 7543 | V 6858 | **A11: pad to selector**, V 8867 -> 16369 -> V 7318 -> 15768 |
| Z3 | A4: NAND4 column 14 18779 = V 8421, V 7669 | V 7803 (A12) | V 5183 (A4) | V 8548 -> column 15 16507 -> V 7740 (A12) |
| Z4 | V 6677 | A13: V 7314 -> column 16 16468 | **A5: pad to selector**, V 4157 | V 6096 (mapper, likely) |
| Z5 | V 9144 | A14: NOR column 15 20594 = V 7891 | - | V 9920 / V 6088 (mapper, likely) |
| Z6 | 18910 | V 6819 (A15) | V 5148 | V 6203 (mapper, likely) |
| Z7 | V 10257 | V 9646 (A16) | A8, V 9182 | V 8416 (mapper, likely) |
| Z8 | A17: V 12753 lower (V 13813 is its Q, corrected) | V 12753 / 13157 -> column 10 21589 | V 8927 (mapper, likely) | V 12018 (mapper, likely) |

- **Counter outputs, from the flip-flop pins** (638-tall form: inverse +0, Q +72, clock +596): A9 Q = V 12023, A10 V 10717, A11 V 12495, A12 V 11587 / 9590, A13 V 9050, A14 V 9556, A15 V 10285, A17 V 13813. The table further down lists the clear and set gates' outputs, which are NOT Q.
- **Half adders, A9 up:** sum = NOR(NOR(a, c), AND(a, c)), carry = the AND. Carries: into A10 V 11042, A11 V 9802, A12 V 9643, A13 V 8353, A14 V 7892, A15 V 6327.
- **Full adder, A3 (column 18):** x V 5297, y V 4400, z V 4780. NANDs xy 16155, xz 16050, yz column 19 16258. NAND4 + inverter 16304-16492 gives NOT carry = V 5155 (16290 and 16364 are the same wire, two tied inputs). NAND3 xyz 16747 -> 16854. NANDs of x, y, z with NOT carry: 16573, 17203, 17098. Sum = NAND4 16818. Which of x, y, z is the counter, the offset and the carry is not followed.
- **Full adder, A4 (columns 13, 14):** x V 10748, y V 11190, z V 10023, NOT carry V 11365; sum column 14 18779.
- **Input receivers of the address pads:** a small inverter (types 359, 378, 422) and a strong buffer in the NEXT cell (types 215, 139, 160), output about 22 px from the buffer's far end. A4 21248, A6 21004 (V 4213), A8 21499 (V 9182), A9 column 15 21085 (V 8811), A10 column 14 19862 (V 8840), A11 column 14 20106 (V 8867; the pad comes by 20498 -> 20390 -> V 9588). A5 and A14: type 117, both in one cell. The decoder at column 14 15934-16260 takes A8 16228, A9 16192, A10 16158, A11 16125, A12 16052 in order, which confirms the names.
- **How the wrong reading happened:** row 21223 (column 15) is the bottom row of the neighbouring cell, 10 px from the A9 inverter. It is a different wire. V 8927 also feeds the decoder at the foot of column 17 beside V 6088, V 6203 (the Z5 and Z6 high inputs), so those look like mapped address bits.
- **Traps:** V 4746 is two wires (break 16925-16960). V 5239 at 16155-16374 is the adder's own wire, not x5. V 9558 is two wires. V 11276 is two parallel wires, x 11270 (V 8927's branch to Z8) and x 11297 (the reset).
- **Next:** V 6096, V 6088, V 6203, V 8416, V 8927, V 12018 back to their drivers = the memory mapper's outputs. Then what HVEN does to the carry. (A5-A8 done 2026-12-24.)

## The RAM address pins Z0-Z8 are matched to their selectors; (2026-12-22)
`verilog/gime_zmux.v` (inferred names are marked in it).

| Pin | Pad y | Pad wire reaches | Selector (S1 row) | Route from the selector |
|---|---|---|---|---|
| Z0 | 8670 | column 19 8232 | column 17 15214 | 14899 -> V 5169 -> 8722 over column 18 -> V 4212 -> column 19 8337 |
| Z1 | 9768 | V 3701 -> column 19 12661 | column 16 16259 | 15944 -> V 6160 -> 12839 -> jog x 5335 -> column 19 12766 |
| Z2 | 10938 | 12485 -> V 3790 -> column 19 12387 | column 16 15804 | 15490 -> V 6485 -> column 17 12600, inverter, 12490 -> 12455 over column 18 -> V 4177 |
| Z3 | 14070 | column 19 15523 | column 16 16678 | 16364 -> V 6857 -> 15874 -> V 5362 -> 15665 -> column 19 15629 |
| Z4 | 15114 | column 19 16116 | column 17 16226 | 16541 -> V 4554 -> column 19 16013 |
| Z5 | 16218 | V 3657 -> column 19 19747 | column 15 21293 | 21609 -> V 7247 -> 20661 -> V 5176 -> 19786 -> V 4215 -> column 19 19853 |
| Z6 | 18348 | column 19 19573 | column 17 19089 | 18773 -> V 4774 -> column 19 19468 |
| Z7 | 19314 | column 19 20621 | column 14 19410 | 19723 -> V 7860 -> 19685 over column 16 -> V 6725 -> 19577 -> V 5206 -> 19822 -> V 4249 -> column 19 20515 |
| Z8 | 20322 | column 19 21388 | column 12 21090 | 21411 -> inverter -> 21620 -> V 11614 -> 20776 over column 13 -> V 10224 -> 21156 -> V 9140 -> 21045 -> V 6571 -> 20833 -> V 5588 -> 21356 -> V 4769 |

The pad wires are read on the photo (the tracer has nothing left of x 3700). Weakest links: Z7 at x 7860 (19650 to 19685) and Z8 at the centre of column 13, both taken as one wire. TEST (pad y 17238) goes to V 3757 -> 15975 -> column 17 10820.
- **Address pads, bottom edge** (photo): A5 -> column 19 20936. A6 -> column 18 19854. A7 -> column 17 19962 -> column 19 21669. A8 -> 21643 -> column 16 inverter 21649-21688. A9 -> column 14 21262 -> column 15 21260. A10 -> column 13 20424 -> column 14 20037. A11 -> column 12 20501. A12 -> x 13272, runs up beyond y 10800, end not seen. A13 -> column 9 20885. A14 -> column 9 21446. A15 -> 21696 -> column 8.
- **Which address bit goes where:** see the section above. (This section first said +35 = A(pin+10) and "A9 traced to Z8". Both wrong: V 8927 is not A9.)
- **Traps:** V 5183 and V 4157 carry A4 and A5 into many cells of columns 15-17 (address decode), so they are not data lines. V 12753 is two wires (20702-21243, 21267-21529).

## The RAM address selectors: nine 4-to-1 selectors, and the clock of the scan-line counter (2026-12-22)
- **Nine large selectors, one per RAM address pin (Z0-Z8).** Same kind as the 384 px selectors of columns 9 and 10. From the S1 end: 0 = S1, about +315 = output, about +384 = S2. Inside: two 2-to-1 choices on S1, then one on S2 (read on the photo of column 17 16201-16633). **The end row (+384) is a select, not the output.**

| Selector | S1 row | S2 row |
|---|---|---|
| column 17 14840-15248 | 15214 | 14829 |
| column 17 16201-16633 | 16226 | 16610 |
| column 17 18679-19209 | 19089 | 18704 |
| column 16 15437-15835 | 15804 | 15419 |
| column 16 15869-16289 | 16259 | 15873 |
| column 16 16310-16707 | 16678 | 16293 |
| column 15 21305-21701 | 21293 | 21678 |
| column 14 about 19391-19821 | 19410 | 19793 |
| column 12 21072-21502 | 21090 | 21482 |

- **Pins and data inputs:** see the section above this one. (An earlier version followed column 16 15944 to column 19 15629. Wrong: V 6852 there belongs to the output 16364; 15944 passes over it.)
- **S1 (row or column half, by its place in the design):** one wire from column 2 14660, a triple inverter, input 14557 = NAND2 14451 (14417, 14487). 14487 = V 23321 (start-up ring latch), 14417 = V 22702, "access wanted" (corrected, was NOT V 23358; see "ROW OR COLUMN"). Route: V 22696 -> 19371 over column 3 -> 19403 over column 4 -> V 20832 -> 19577 over column 5 -> 19677 over column 6 -> V 18721 -> 19917 over column 7 -> V 17740 -> 20125 over column 8 -> V 16082 -> 20997 over column 9 -> 21029 over column 10 -> 21027 over column 11 -> column 12 21090 -> V 10752 -> 19410 -> V 8387 -> 21293 -> V 7406 -> 16678 -> V 6549. Which of the 8 crystal clocks it changes on: its ring input (second latch) is high from 2.0 to 7.0, so the pins go from row to column midway between RAS (1.0) and CAS (3.0). The other input, 14417, is read too: "ROW OR COLUMN".
- **S2 = NOT CK/16, buffered:** column 3 two-stage buffer 15327-15517, input 15498 = V 22514 (NOT N1), output 15355 = V 21904 -> 20033 over column 4 -> V 20388 -> 20311 over column 5 -> 20303 over column 6 -> V 17560 -> 21029 -> V 14977 -> 21064 -> V 11584 -> 19793 -> V 8327 -> column 15 19304 -> V 7507 -> 17202 -> crossing at x 6440-6515 -> V 5537. Two halves of 8 clocks: video and processor turns (LIKELY; needs the data inputs).
- **The scan-line counter runs on S2: 16 crystal clocks per count, now from the wiring.** It agrees with the 80 and 64 count picture widths.
- **CORRECTION: "Z also clocks the flip-flop at column 3 14724-15252 and feeds 15355, columns 5 and 6" is wrong.** Column 3 row 20034 starts at x 21910; V 21904 ends at a via at x 21890. Two wires. That flip-flop is clocked by S2.
- **Traps:** row 15874 is two wires at x 6852/6879. V 12018 is three. The flip-flops' +418 row is a pass-through slot (wires on both sides in five copies), so it is not an output.
- **Counter clears, still open:** V 8329 -> 18292 -> V 10140 -> 18187 over column 13 -> V 11587 -> column 12 17673. Delay-line clear V 5599 -> 17202 -> 17097 over column 15 -> V 8515 -> column 13 16614, column 14 17031, column 11 16419.
- **How much is traced, rough:** 404 of 1630 logic cells over 30 px tall have two or more of their rows named in this file (34% by area). Memories, fillers and small pieces are not counted. A count of mentions, not of proofs.

## The scan-line position counter is read; x5 = the 320-pixel picture width (2026-12-22)
`verilog/gime_hcount.v`, `check_hcount.py` (proved; three broken copies fail).
- **Flip-flop pins (the 558-tall form of types 22, 25, 26, 32, 41, 42, 60), from the inverse-output end:** inverse +0, Q +72, clear +280, D +490, clock +524. The clock's own inverter is at the far end. D tied to the inverse output = divide by two.
- **Seven stages, each clocked by the inverse of the one before, so it counts up:**

| Bit | Flip-flop | Q | Inverse (clocks the next stage) |
|---|---|---|---|
| h0 | column 15 18797-19355 | V 7673 | V 7737 -> 18392 |
| h1 | column 15 17889-18447 | V 7542 | V 7889 = V 9056 -> column 14 18047 |
| h2 | column 14 17997-18555 (upside down) | V 7439 | V 8898 = V 7474 = V 6093 -> column 17 19159 |
| h3 | column 17 19117-19663 (upside down) | V 6852 = V 7575 | V 6435 = V 5625 = V 4773 -> column 19 19923 |
| h4 | column 19 19879-20425 (upside down) | V 4738 = V 6723 | V 4188 = V 6213 = V 7252 -> column 19 19402 |
| h5 | column 19 18891-19449 | V 4190 = V 5150 = V 6121 | V 4219 = V 6512 -> column 19 18769 |
| h6 | column 19 18261-18819 | 18317 = V 6480 | V 4454 = V 6148 |

- **The four wide gates (section below), decoded.** Start: 27 with x5 off (h = xx11011, h6 = 0), 19 with x5 on (xx10011, h6 = 0). h5 is not looked at; the latch output V 6208 (= not started yet) keeps 51 and 59 from firing. End: 93 with x5 off (17 18461), 101 with x5 on: gate 18183 matches 100 and 101, and the column 17 OAI21 (inputs 18461, 18530 = NOT h0 on V 6577, 18565, output 18496) drops the 100.
- **Lengths: 101 - 19 = 82 = 80 + 2 and 93 - 27 = 66 = 64 + 2.** At 4 pixels of 320 per count, 80 and 64 are 320 and 256 pixels. Both windows are centred on 60. So **x5 = 1 is the 320/640-pixel width, HRES0**, by its use in two independent places (row length and line timing). Its driver is still not found. The extra 2 is not explained.
- **Picture latch:** column 17 185-type cell 17086-17264 (output 17168 = V 6208, 1 = idle) and OAI21 17948-18055 (output 17972 = V 5572, 1 = picture). Start reaches it through two flip-flops: column 18 19429 (D = V 5324, the start NAND2; Q = V 5687) and column 17 17322 (inverse output V 5359). Clock V 5537, clear V 5599.
- **(CORRECTED 2026-12-23: opens at 16, not 10. The set side takes V 5205 = NAND3 column 18 19310, not V 7896. See "THE THIRD WIRE IS BLANKING".)** **Outer latch:** column 16 206-type cell 17078-17231 (output 17135 = V 6186, 1 = idle) and column 17 OAI21 18060-18190 (output 18110 = V 6517). Opens at 10: column 16 NAND6 16729-16960, output 16717 = V 7896 (inputs NOT h6, NOT h2, h3, NOT h0, h1, V 6186). Closes at 109: column 16 NAND5 18579-18766, output 18564 = V 6758 (h6, h5, h3, h2, h0; h4 not looked at). Centre 59.5. LIKELY the edge of horizontal blanking; its loads are not followed.
- **112 and up:** column 17 NAND3 18297-18435 (h6, h5, h4), output 18320 = V 6701 -> V 7954. Probably the end of the line; not followed.
- **Clock:** NOT CK/16, see the section above. **Not read:** the driver of the clear (V 8329 = V 7437 = V 5626 = V 4160), so the full line length is not proved.
- **Read by inference:** column 16 18460 = h6. V 6480 -> row 18392 -> V 6610 and V 6643 both end under row 18425; the 30 px between them are hidden. With h6 the gate gives 93.
- **So the FF9F counter loads once per line, at the start of the picture** (through V 5324 / V 4341).
- **Trap:** V 5628 is two wires: 18285/18496 (end, active high) and 18250/17133 (its inverse, after the inverter).

## Column 16 wide gates: four 8-input NANDs in two pairs, one of each pair for x5 and one for NOT x5 (2026-12-22, PARTLY READ)
- **Which row is the output:** the narrow half's series strip has two contacts at the supply end and one at the output end. The output is the row next to the single contact. So 17588 and 17237 are outputs (as noted before), and 18183 and 18495 are the other two. Rows 17901 and 17938 are both inputs.

| Gate (column 16) | Output | x5 input | Other inputs, as the tracer names them |
|---|---|---|---|
| 17253-17546 | 17237 = V 6302 | NOT x5 (17484) | V 6208, 17308 (V 7575), V 6093, V 7098, V 7542, V 7673, V 6148 |
| 17568-17882 | 17588 = V 6331 | x5 (17833) | V 6208, V 6435, 17694 (V 6093 or V 7474), V 4738, 17767, V 7673, V 6148 |
| 17904-18196 | 18183 = V 6182 | x5 (17901, 17938, two pins) | V 7889, 18009, V 6121, V 6435, 18113 (V 6213 or V 7252), V 6480 |
| 18230-18524 | 18495 = V 6609 | NOT x5 (18218) | V 7673, V 7889, 18319, 18357 (V 6512 or V 7282), V 6852, V 4738, V 6643 |

- The left and right labels disagree at 17694, 18113 and 18357. Not settled on the photo.
- **The first two feed one NAND2** (column 17 18598-18679, output 18634 = V 5324 lower piece), which goes to the NOR2s that load the FF9F counter. So that load comes at one of two decoded moments, chosen by x5. LIKELY a position along the scan line, different for 32 and 40 columns. Not proved: the counter is not read.
- **Two wires called V 5324:** m64's piece ends at row 18214, the load's starts at 18634 (photo).
- **Counter candidates** (`ffind86.py 15 17886 18445` and `17 17322 17870`): column 17 19117-19663 (V 6512, V 6148), column 18 19429-19975, column 19 19879-20425 (V 4738), 18261-18819, 18891-19449; and a second group in columns 13-15: 15 17889-18447, 15 18797-19355, 14 17997-18555, 13 17791-18349. V 4188 is shared by column 19 19402, 20446 and column 18 19050. Order, clocks and resets not read.
- **x5's driver, all of it checked by photo and still not found:** V 4286 (9932-18042), V 5239 (17899-18040) and V 6821 (16992-17938) at 2 px per metal px, both ends of every row on them. No extra via. Every pin is an input; column 17 17879-17925 is a power tap.
- **HRES0's own path:** latch 52 inverse V 15502 -> column 9 NAND2 16531 -> column 9 NAND2 18693 (both with V 16152) -> V 14471 / 13230 / 9988 -> column 14 17365-17483. No link from there to x5 has been seen. (FOUND since: that column 14 cell drives x5.)

## The row-length selects are traced to FF99: a 2-to-4 decoder at the foot of column 8 (2026-12-22)
`verilog/gime_vsel.v`, `check_vsel.py` (proved for every mode; four broken copies fail). It also proves agreement with the fetch gates of `gime_fetch.v`, which were read separately: slots x 16 = bytes per row in every mode.
- **Decoder, column 8, four NOR2** (output top row, poly pads on the lower two): 21064 = NOR(21099, 21135) = m16; 21273 = NOR(21310, 21347) = m64; 21378 = NOR(21415, 21452) = m128; 21518 = NOR(21552, 21589) = m32. P = V 18723 (rows 21347, 21452, 21624), Q = V 17144 (21203, 21415, 21552). NOT Q = inverter 21203 -> 21168 (V 16568: 21310, 21099); NOT P = inverter 21624 -> 21659 (V 16535: 21589, 21135).
- **m16:** 21064 -> bends to 21101 -> V 15843 -> column 9 row 13701 -> V 14677 / 13302 -> V 4653.
- **m32:** 21518 -> V 14375 -> 20748 over column 9 -> column 10 18203/18202 -> V 13250 -> 18095 over column 11 -> V 12229 -> 17918 over column 12 -> 17906 = V 9928 -> V 4586.
- **m64:** 21273 -> V 14306 -> 19913 over column 10 -> V 13160 -> 19596 over columns 11, 12 -> 19588 -> V 10616 -> 19375 over column 13 -> V 9708 -> 19094 -> V 8481 -> 18706 ... -> V 4256.
- **m128:** 21378 -> V 15407 -> 14154 over column 9, 14151 over column 10 -> bends down at x 13665 to 14220 -> V 13195 -> 13904 over column 11 -> V 12005 -> 13764 -> 13715 over column 13 -> V 4462.
- **P = NAND(NAND(gfx, NOT HRES2), NAND3(text, NOT HRES2, NOT attr)):** column 1 NAND2 21683 (21648, 21718); NAND2 21299 (21265 = V 21345 gfx, 21335 = V 24174 NOT HRES2); NAND3 21615 (21508 = V 23740/24571 NOT attr, 21544 = V 24174, 21579 = V 23623/24638 text). Route: 21683 -> V 23200 -> 21500 over column 2 -> 21472/21464 over column 3 -> V 21422 -> 20452 over column 4 -> V 20293 -> 20274 over column 5 -> V 19772 -> 20093/20091 over column 6 -> V 18723.
- **Q = NAND3 of three terms:** column 1 21474 (21369, 21406, 21439). 21369 <- V 24111 <- NAND2 20565 (20529 = V 23530 NOT HRES1, 20599 = gfx). 21406 <- V 24665 <- column 0 NAND3 20741 (NOT attr, text, HRES2). 21439 <- V 24172 <- column 0 NAND3 20916 (20811 = V 24455 attr, 20845 = NOT HRES2, 20881 = text). Route: 21474 -> V 23464 -> 21578 over column 2 -> V 21483 -> 21324 over column 3 -> 20486 over column 4 -> V 20238 -> 20068 over column 5 -> 20059 over column 6 -> V 17144.
- **CORRECTION, wrong turns in the entry below:** m64 leaves column 13 at row 19588, not 19690. Row 19690 is a separate wire (V 9123, driven by column 15 NAND2 20979, a write strobe into latches), and so are its loads V 13480 / V 14950 (columns 9, 10). V 12698 -> column 11 16315 is an inverter input, a load of m32. V 13222 (column 11 NAND3 output 12509) and V 13230 share a track and are two wires.
- **(SOLVED since: x5 = HRES0 AND CoCo 3 mode, see "1986: x5's DRIVER IS FOUND".)** **x5's DRIVER IS NOT FOUND.** Every pin seen on V 4286 / V 5239 / V 6821 reads as an input, including three the tracer missed (column 19 12500 and 17068, the column 18 inverter 12835). V 6821 also feeds column 16: the inverter 16992 -> 17027 = V 6792, and the wide gates at 17833 and 17938. So x5 also reaches the memory timing. Row 17901 is an input too (section above). That x5 = HRES0 rests on the arithmetic only.
- FF99 D4 (HRES2) is not masked in CoCo 1/2 mode, so there it lengthens the rows too (already known for the dot clock).

## The bytes-per-row adder: A3-A8 are not a ripple counter (2026-12-22)
`verilog/gime_vrow.v`, `check_vrow.py` (proved over every state, row length and HVEN; three broken copies fail). All rows below read on the photo.
- **CORRECTION.** V 4527, called hold_n before, is the inverted row pulse: via (4523, 11678) -> row 11688 -> jog at x 4750 -> row 11657 = V 5224. So ALL of A3-A7 have clock = NAND3(t, NOT HVEN, NOT row pulse) and A8 = NAND2(t, NOT row pulse). They turn over together, once per row, at the start of the pulse, where t = 1. V 4716 is stage A3's own t. "src" and "carry5" in the old Verilog were not ripple clocks.
- **Selects** (one of four, plus x5): V 4653 = 16, V 4586 = 32, V 4256 (4263) = 64, V 4462 = 128, V 4286 = x5 (times 5/4), V 4195 = NOT x5 (column 18 inverter 12802/12835). Names from the arithmetic; since traced to FF99, all but x5 (section above, which also corrects some of the ends listed here). Ends followed so far: V 4286 to about (6805, 17900) beside column 16; V 4256 to (8480, 18706); V 4586 = row 17906 = V 9928 -> column 12 16975 -> V 12698 -> column 11 16315; V 4462 to column 11 13727 -> x 13200; V 4653 to V 14677 / column 11 10764.
- Q wires: A3 V 4753, A4 V 4318/4380, A5 V 4319 -> 14270 jog -> column 18 14302, A6 V 4494, A7 V 4787. Inverses: A3 V 4751, A4 V 4525, A5 14370 (column 18 14372), A6 V 3760.

| Bit | t is on when | Gates (column 19 unless noted) |
|---|---|---|
| A3 | x5 m32 | column 18 14526-14676 -> V 4716 |
| A4 | x5 m64; x5 m32 a3; m16 | 9978; column 18 10119; column 18 10992; sum 10055-10204 |
| A5 | m16 a4; nx m32; x5 m32 NOT(a3 a4); x5 m64 a4; x5 m128 | 17130; 16675; 15872; column 18 17967; 17025; sum 16743-16930 |
| A6 | x5 m128 a5; x5 m64 NOT(a4 a5); nx m64; m32 a5; x5 m32 a3 a4; m16 a4 a5 | 13570; 14231; 14058; 13361; 12979; 13881; sum 13613-13824 |
| A7 | x5 m32 a3 a4 a6; x5 m64 a4 a5; m64 a6; x5 m128 NOT(a5 a6); m32 a5 a6; m16 a4 a5 a6; nx m128 | 10400; 11095; 10468; 14406; column 18 10049; 10885; column 18 11412 (two pins); sum 10579-10858 |
| A8 | x5 m64 a4 a5 a7; x5 m128 a5 a6; x5 m128 a7; nx m128 a7; m64 a6 a7; m32 a5 a6 a7; m16 a4 a5 a6 a7; HVEN | 11444; 12415; column 18 11588; column 18 12487; 11829; 12002; 12177; V 4554; sum 11519-11820 |

- **Result:** 16, 32, 64, 80, 128, 160 and HVEN (256) add exactly, from every state.
- **40 bytes: one carry is missing.** A7 has the term x5 m32 a3 a4 a6; A8 has no matching x5 m32 a3 a4 a6 a7. The 8-input NAND has exactly eight gates and all eight are accounted for (photo). From a[7:3] = 11011 the next row is 256 bytes too low. Starting at 0 that is after row 31 (counting from 0), so a 24-row text screen never meets it, and a 40-byte graphics screen would. CONFIRMED: seen by Luc Dion, and by Craig running `hwtest/ROW40.BAS` on a 1986 GIME (2026-12-22): the 6th row begins with A, not D.
- **20 bytes: the step is 16.** No gate takes x5 with m16. The register stops at A3, so it cannot hold a step of 4 anyway. Whether something else supplies the 4 is not read.
- A web search found no report of either.
- **Next:** x5's driver, then what fires the two loads, then the address pins.

## FF9D is placed: the screen start address is complete, A3-A18, with the SAM offset switched in on A9-A15 (2026-12-22)
`verilog/gime_vstart.v`, `check_vstart.py` (proved; three broken copies fail).
- **FF9D = 59 69 73 71 85 86 62 63 = D0-D7** (columns 10-12). It loads A11-A18; FF9E D6, D7 (105, 106) load A9, A10.

| Stage | Bit | Latch | Switch (type 150) | SAM pair | Flip-flop | Clear gate out | Set gate out |
|---|---|---|---|---|---|---|---|
| A9 | FF9E D6 | 105 | column 11 18421-18610 | column 7 18295-18587, V 17744 -> over columns 8, 9 -> V 14343 | column 12 18235-18873 | column 12 18999, V 11591 | column 11 20225, V 12052 |
| A10 | FF9E D7 | 106 | column 14 13593-13781 | column 13 14597-14749, V 9965 | column 13 19279-19917 | column 13 17104, V 10174 | column 13 17559, V 10286 |
| A11 | FF9D D0 | 59 | column 10 15703-15889 | column 10 15095-15248 + column 11 15336-15453, V 13788 | column 11 20489-21127 | column 11 21167-21176, V 12634 | column 11 21342, V 12663 |
| A12 | D1 | 69 | column 11 16991-17177 | column 11 14511-14664 + 14779-14896, V 12673 | column 12 19473-20111 | column 12 17115, V 11996 (not joined by the tracer) | column 13 20006, V 11430 |
| A13 | D2 | 73 | column 12 17789-18023 | column 15 17466-17607 + 18478-18595, V 8359 | column 14 21037-21675 | column 13 21402, V 10280 | column 13 21647, V 10033 |
| A14 | D3 | 71 | column 12 16602-16791 | column 14 11733-11849 + 11883-12035, V 10275 | column 14 20339-20977 | column 13 21087 -> V 9587 (not joined by the tracer) | column 13 21332, V 10252 |
| A15 | D4 | 85 | column 13 18624-18811 | column 14 12188-12305 + 12325-12477, V 9713 | column 13 20269-20907 | column 13 20948, V 10283 | column 13 20110, V 10254 |
| A16 | D5 | 86 | none | none | column 12 20157-20795 | column 12 19419, V 12110 | column 12 19176, V 12015 |
| A17 | D6 | 62 | none | none | column 10 19847-20485 | column 10 19669, V 13715 | column 10 19494, V 13781 |
| A18 | D7 | 63 | none | none | column 10 20687-21325 | column 11 20400, V 13129 | column 9 21171, V 14303 |

- **Ripple links, all nine:** V 11489; 19901 jogs to 19937 (photo) -> V 12696; V 12665; 19489 -> via at x 11620 -> 20741 over column 13 -> V 9798 (photo); V 9614; V 9644; V 11457 with a jog (photo); 20776 jogs to 20740 (photo) -> V 13612; V 13780.
- **A8 to A9:** V 6161 (true output of A8) -> 12591 over column 15 (no pad under it on the photo) -> V 9160 -> V 10239 -> V 10694 -> column 12 inverter 16521/16557 -> V 12085. A8 has no direct inverse to A9; the inverter gives the same sense as the other links.
- **Load** V 6688 -> V 11513 (all ten stages); **reset** V 11276. FF9E stages 0-5 have load V 4492 and reset V 4430. (They do, on one wire: see "BORDER COLOUR AND BLANKING".)
- **The switches:** select = NOT COCO (V 13135 / V 9683), +34 the register latch's inverse output, +141 the SAM pair, +175 out. A16-A18 and A3-A8 have no switch.
- **The SAM pairs:** cross-coupled OAI21 and OAI211, the same circuit as V0-V2. Seven pairs on exactly A9-A15 = the documented F0-F6. INFERRED: the names (from position; their address decode is not read) and the direction of the select.
- **So in CoCo 1/2 mode** the start address is SAM F0-F6 for A9-A15, FF9D D5-D7 for A16-A18, FF9E D0-D5 for A3-A8. FF9D D0-D4 and **FF9E D6-D7 are ignored**.
- **VCC differs (read only, tcc1014graphics.cpp:10650):** 512 * SAM offset + (register & E0FF) * 8. It keeps FF9E D6-D7 and adds them. The die says the mask should be E03F. CONFIRMED on a 1986 and a 1987 by Luc Dion, 2026-12-22 (128 too): in 32-column text POKE &HFF9E,64 changes nothing (VCC moves the screen start by 512 bytes); POKE &HFF9E,32 moves it by 256 bytes in both.
- **Next:** the mode logic between stages A3-A8 (column 19 9400-12800), then what fires the two loads, then the path to the address pins.

## CORRECTION: that counter is FF9F, the horizontal offset; the byte beside it is FF9E; HVEN is read (2026-12-22)
`verilog/gime_vaddr.v`, `check_vaddr.py`; the HVEN gates are now in `gime_vrow.v`. **The clock column below is right, but these stages do not ripple: see "The bytes-per-row adder" above.**
- **FF9F.** The register behind the seven-stage counter in the next section is 125 126 124 114 117 118 115 = D0-D6 and **121 = D7**. All eight share C (V 5576 / 5590) and CB (V 5605 / 5620); 121's data row 13260 jogs at x 6680 to row 13222 and joins the CPU D7 wire (13219, V 7811; photo). Seven counting bits and one switch is the documented layout of FF9F: X offset and HVEN. So "bit 7's stage" does not exist, and the earlier "FF9D or FF9E" is wrong.
- **HVEN.** 121 true output V 5300 -> column 18 inverter 14479-14526 -> V 4554 -> one input of FIVE NAND3s, the clock gates of the stages loaded from bits 0-4 of the other byte. With HVEN on, none of the five can clock.

| Bit | Address | Latch | Stage (flip-flop) | Clock gate | Other inputs |
|---|---|---|---|---|---|
| 0 | A3 | 123 | column 18 12972-13517 | column 18 13617-13732 -> V 5333 | 13640, V 4716 |
| 1 | A4 | 127 | column 18 14806-15367 | column 18 12628-12741 -> V 5216 | V 4230, V 4527 |
| 2 | A5 | 122 | column 18 13844-14410 | column 19 13182-13302 -> V 4785 | V 4225, V 4527 |
| 3 | A6 | column 16 12940 | column 19 14574-15221 | column 19 13022-13138 -> V 3791 | V 3762, V 4527 |
| 4 | A7 | 120 | column 18 10353-10912 | column 19 9773-9913 -> V 4664 | V 3739, V 4527 |
| 5 | A8 | 119 | column 18 11853-12414 | column 18 NAND2 11661-11743 -> V 5196 | V 4178, V 5224: no HVEN input |

- **So the byte is FF9E** (A3-A10): HVEN makes a row 256 bytes, which is exactly A0-A7 not counting and A8 stepping once per row. V 5224 = inverse of V 6463 (column 17 inverter 10303-10350), from column 16 9285/9320/9915 near the row counter: the once-per-row step. The address numbers are from the documentation, the split between bits 4 and 5 is from the die.
- **The register is complete:** 123 127 122 (column 16 12940) 120 119 105 106 = D0-D7. The column 16 latch was already listed as D3, clocked with 105, 106 and 122 (`latches16.json`). 120 = D4 is by its place in the chain. Bit 3's data: row 13121 -> V 6618 -> 15424 over column 17 -> column 18 inverter 15432-15480 (V 4713 = NOT, V 4781 = D3 as the gates use them).
- **Trap:** V 4664 is two wires: the row counter's load (up to 9841) and this clock (9874 to 10295).
- **Q outputs:** bit 0 V 4753, bit 1 V 4318 (upper part), bit 3 V 4494, bit 4 V 4787. They feed wide gates in column 19 10227-12580 with V 4286, V 4586, V 4462, V 4256: the mode logic between the stages (src and carry in the Verilog). Not read. Nor is V 4527's driver.
- **Next (done, see above):** bits 6 and 7. 105 -> V 10112 -> 14065 over column 13 -> V 11015 -> column 11 18443, beside the flip-flop copy at column 12 18235-18873. The FF9D stages should follow; the full 8-bit register 59 69 73 71 85 86 62 63 (columns 10-12) is the candidate.

## The horizontal offset counter (first taken for the upper byte of the screen address; see the correction above) (2026-12-22)
`verilog/gime_vaddr.v`, `check_vaddr.py` (proved; two broken copies fail). Columns 17-19.
- **How it was found:** `ffind86.py 17 9470 10110` and `18 8770 9410` (the row counter's flip-flop) give about 20 copies, most in columns 17-19 beside two 8-bit CPU registers. Two forms: one with its clock inverter built in (about 647 tall, types 10 and 12), one 558 tall (type 26, 32) with the clock inverter as a separate cell next to it (types 342, 340, 352).
- **The ripple order and the data bits agree at every stage:**

| Bit | Latch | Flip-flop | Clear gate (AOI21) out | Set gate (NAND2) out | Clocked from |
|---|---|---|---|---|---|
| 0 | 125 | column 18 17358-17918 | column 17 15736 -> V 5689 -> 17515 | V 4165 (17550, column 19 16536) | V 5210 (17307) <- a four-way selector, column 2 16614 (2026-12-24) |
| 1 | 126 | column 18 18148-18708 | column 18 19260 -> V 4679 -> 18530 | 18912 -> V 4708 -> 18492 | bit 0 inverse, V 4777 |
| 2 | 124 | column 19 17238-17885 | column 19 18071 -> V 3754 -> 17619 | 17933 -> V 3787 -> 17582 | bit 1 inverse, V 4744 |
| 3 | 114 | column 19 6823-7386 | column 19 6660 -> V 3746 -> 6975 | 6488 -> V 3779 -> 7011 | bit 2 inverse, 17233 -> far-left vertical x about 3625-3650, unbroken on the photo -> 6766 |
| 4 | 117 | column 18 5757-6315 | column 17 5304 -> V 5683 -> 6142 | column 18 7923 -> V 5176 -> 6105 | bit 3 inverse, V 4637 |
| 5 | 118 | column 18 7182-7829 | column 18 6907 -> V 5439 -> 7431 | 6629 -> V 5350 -> 7467 (joined on the photo) | bit 4, V 5229 |
| 6 | 115 | column 19 7436-8083 | column 18 6558 -> V 4672 -> 7671 | column 18 7085 -> V 4768 -> 7709 | bit 5 inverse, V 4800 |

- **Gates:** clear = NOT(reset V 4430 | load & NOT D), set = NAND(load, D). All seven clear gates take the latch's INVERSE output (D -/+ 216), as that needs. Latches 125 (D0) and 117 (D4) had no data bit before; the ripple order gives them. The other five already had theirs (126 D1, 124 D2, 114 D3, 118 D5, 115 D6) and all five fall in the right place, which is the independent test.
- **It counts up** (inverse output clocks the next stage, as in the row counter), so it is not the timer, which counts down. It and the lower byte share the reset V 4430. First read as FF9D/FF9E; it is FF9F (above).
- Latch 118 to bit 5: row 6875 jogs up at x about 5440 into rows 6769 and 6803 (photo; the tracer drops the jog).
- **No bit 7 stage:** latch 121 is the HVEN switch (above).
- **The other byte (FF9E, see above), first reading:** same gates with load V 4492 and the same reset. 123 (D0) -> column 18 12972-13517; 127 (D1) -> column 18 14806-15367; 122 (D2) -> column 18 13844-14410; 119 (D5) -> column 18 11853-12414; 120 -> column 18 10353-10912. A further stage at column 19 14574-15221. **Its stage clocks pass through selector gates** (column 18 12628-12741, 13617-13732, 11661-11743), unlike the upper byte: probably the different ways of counting in the old modes, or FF9F.
- **Load of the FF9F counter:** V 4341 = column 18 double NOR2 18993-19146 of V 5324 and V 4188 (CORRECTED: a buffer of V 5324). V 5324 = column 17 NAND2 18598-18679 of V 6302 and V 6331, the outputs of very wide gates in column 16 (17237, 17586) fed by the counters in columns 14-17. That looks like a timing sequencer; not read. What starts the load (first line? end of frame?) is therefore open.
- **Traps:** V 4492 also collects cells that may not be on it (BIG); V 5688 (bit 4's clear gate load) is not joined to V 4341 by the tracer; toggle searches by row spacing alone give false hits where two small cells sit 489 apart (column 16 18249/18740).
- **Picture/border signal V 13674, looked at, not read:** its gates in columns 9-11 (19576-19716, 20307-20423, 21090-21296, 21319-21400, 21151-21233) all sit beside flip-flops of columns 10-11, and several also take V 13841 (column 9 17540). A divide-by-two is at column 10 19284-19773 (inverse V 13813, Q V 13750).

## The three frame latches: FF99 lines-per-field = 10 FREEZES the picture/border switch (2026-12-22)
`gime_vlatches` in `verilog/gime_vcount.v`, proved line by line in `check_vcount.py` (three broken copies fail).
- **The track at x 19395 holds three wires end to end, with a fourth beside it at 19430 (photo).** The tracer had merged all four into "V 19395":
  - V 19398, 9243-9591: column 5 NOR3 output 9589 -> column 6 row 9243.
  - V 19395, 9627-10567: **first-line pulse**, column 4 row 10885 -> V 20496 -> row 10567 over column 5 -> column 6 row 9627.
  - V 19395, 10603-10741: column 5 NOR2 output 10741 -> row 10603 over column 6 -> V 18812 -> column 7 row 10497.
  - V 19430, from 9243 (going right) down to 12001: **the counter clear.** (CORRECTED at the top of these notes: the flip-flop does drive it, 12037 only passes over.) Rows 11580 (b0) and 12001 (b1); its driver looks like the gate column 6 11980-12095, output 11965, inputs 12002 = V 19269 (the end-of-frame flip-flop's output, 10463), 12037, 12070 = reset. So the flip-flop does not drive the clear directly, as the section below says.
- **One circuit, three copies:** two cross-coupled AND-OR-INVERT gates. q = NOT(reset V 17550 | out | strobe V 17501 & start), out = NOT(q | strobe & stop). Reset leaves out high.

| Latch | out | goes high at | goes low at | so high for |
|---|---|---|---|---|
| column 6 9328-9654 | V 18177 -> V 13674 | end line | first line | everything outside the picture |
| column 7 10302-10591 | V 17633 | end of frame (V 18277) | line 2 (NOR of a4, NOT b1) | 4 lines: last, 0, 0, 1 |
| column 6 8945-9270 | V 16316 | V 19451, lines 260-261 or from 311 | line 5 (NOR of a4, NOT b0, NOT b2) | 8 lines around it (CORRECTED from 7: line 0 comes twice) |

- **With 10** neither pulse comes, so the first latch keeps the state it had: change FF99 to 10 inside the picture and the picture never ends; change it in the border and the border never ends. A reset gives border. That fits the "zero/infinite lines" usually documented for this setting, and Marentes' report. **Prediction, not tested:** which of the two you get depends on the line where FF99 is written.
- **(Partly SOLVED, and the list below mixes two wires: see "BORDER COLOUR AND BLANKING".)** what V 18177 switches further on (12 gates in columns 9-11: 14673, 15271, 15303, 16415, 17644, 19530, 19600, 20331, 21203, 21239, 21379) and column 8 20785. V 17633 looks like vertical sync (3 lines) but goes to column 8 15071 and a NOR in column 5 (16431 -> V 19743 -> column 6 19989); not followed to the VSYNC pin. V 16316 goes up from (16310, 9028). When in the line the strobe V 17501 comes is not read (READ: the picture start, see "THE 1986 TIMES THE VERTICAL BORDER").
- V 18838 has nothing to do with the vertical counter. It reaches column 0 buffers whose outputs head for the CAS/RAS/E/Q side of the pads.

## THE VERTICAL COUNTER IS READ; FF99 lines-per-field = 10 is decoded but NOT CONNECTED (2026-12-22)
`verilog/gime_vcount.v`, `check_vcount.py` (proved for every line and setting; three broken copies fail). Line number = 16 x A + B.
- **Toggle flip-flop signature** (scratch search over columns 0-9): row at +489 is on the net of row 0 (D = own inverse); Q +71, clear +281, own clock +524. Rows that the tracer splits at a cell centre are one wire.
- **Low four bits, clear V 19395 (active low):** b0 column 6 11317-11896 (Q V 19846 = V 20404, inverse V 19537); b1 column 5 11826-12335 (Q V 19662, inverse V 20281, clock V 19537); b2 column 5 8974-9552 (Q V 20850 = V 19817, inverse V 20490; from the photo, no tracer data above y 9509); b3 column 4 8937-9535 (Q V 20431 = V 19879, inverse V 20950; photo).
- **High five, clear V 21361:** a0 column 1 9237-9816 (Q V 23758 = V 22839 = V 21860, inverse V 23672 = V 22298); a1 column 1 10353-10921 (Q V 21586, inverse V 24129 = V 22479); a2 column 0 9170-9720 (Q V 24656 = V 23509, inverse V 22653); a3 column 2 9932-10510 (Q V 23239, inverse V 22810); a4 column 3 10020-10623 (Q V 20783, inverse V 22409). Each is clocked by the inverse of the one before where traced (b1, a1, a3, a4); the clocks of b0, b2, b3, a0, a2 and the link V 19395 to V 21361 are inferred.
- **End of frame:** column 5 NAND4 11302 and column 4 NAND5 11304, joined by NAND2 11197 -> D (10951) of the flip-flop column 6 10471-11050 -> V 19395. Select V 20948 low: a4 b2 b0 = **line 261**. High: a4 a1 a0 b3 = **line 312**. That is a 263 or (inferred) 314 line frame (corrected: line 0 comes twice), so V 20948 = 60/50 Hz. Expected to be FF98 bit 3 (latch 96); followed only as far as V 16525, not to the latch.
- **The one-of-a-kind cell (column 4, 12986-14044) is a full 3-to-8 decoder:** eight NAND3 and three inverters on V 20948, D6, D5. Outputs in order 000 to 111: 13088, 13156, **13298**, 13436, 13612, 13680, **13856**, 13890. Six leave through inverters. **13298 and 13856 are capped at both ends (photo): setting 10 at 60 Hz and at 50 Hz goes nowhere.** The order was matched to the documented settings; the shared poly strips agree with it, the input wires inside the cell were not each followed.
- **Six (select, first, end) sets.** NOR2s join an A decode and a B decode; NAND2s gate them with the select:

| Select | FF99 | Frame | First line | End line | Height |
|---|---|---|---|---|---|
| V 21884 = V 20554 | 00 | 60 Hz | 41 | 233 | 192 |
| V 21556 | 01 | 60 Hz | 39 | 238 | 199 |
| V 21356 | 11 | 60 Hz | 24 | 249 | 225 |
| V 20916 | 00 | 50 Hz | 68 | 260 | 192 |
| V 20879 | 01 | 50 Hz | 64 | 265 | 201 |
| V 21823 | 11 | 50 Hz | 51 | 276 | 225 |

- **First-line gate:** column 4 NAND6 10857-11147, output row 10885 (mirror copy of the end-line NAND6 in column 3 11614-11836, output 11832 -> V 20560 -> V 19274). **CORRECTED, see "The three frame latches":** the first version took row 10849 (V 18838, only passing over the tap strip) for the output and row 10885 for a seventh, end-of-frame input. The first-line pulse does NOT fire at the end of the frame.
- **What 10 does:** see "The three frame latches".
- 201 at 50 Hz (not 199) was rechecked on the photo: row 10360 is the B = 9 decode. Hardware could confirm it.
- **Traps:** two wires in one track end to end (V 22347 at 11376 / 11411, V 22289 at 11516 / 11551 and 11658 / 11691, V 20879, V 20496): a NAND2 whose input and output seem to share a wire is this.
- V 21914 (line 39), "which goes to many places in columns 1-3": SOLVED 2026-12-25, two wires. See "FOURTH BLOCK OF THE NETLIST".

## FF99 bits 5 and 6 found: latches 23 and 22; bit 7 is stored and unused (2026-12-22)
- **Register, all eight bits:** 67, 58, 52, 68, 49 = D0-D4, **23 = D5, 22 = D6, 36 = D7**. D5 and D6 are the lines-per-field bits (LPF).
- **Clock link:** CB row 13257 and C row 13362 pass over column 7 -> V 18796 and V 18515 -> rows 14519 and 14550 = CB and C of latch 36, shared with 22 and 23 (V 19810 / 19820, V 19623 / 19689).
- **D5:** latch 23 D 15039 <- V 19531 <- 13712 over column 6 (photo) <- V 18708, the D5 wire at latch 42.
- **D6:** latch 22 D 14690 <- V 19783 <- 12873 over latch 35 <- V 18557 <- 10882 over column 7 <- V 17487 / 17476 <- 17267 over column 8 <- 17264 -> V 15598 / **V 15607 = the CPU's D6 wire**.
- **D7:** latch 36 D 14585 <- via at x 18485; the D7 wire of latch 48 comes over column 7 to V 18486 (13704-14593). Both output rows of latch 36 (14306, 14377) are capped at both ends (photo): **FF99 bit 7 is stored and goes nowhere.**
- **Another register completed:** 47, 42, 35, 48 = D4, D5, D6, D7 (35 has latch 22's data wire). Not named.
- **Trap:** the tracer's FF99 clock net also holds V 14331, a flip-flop output (column 10 row 8740). False join near V 13492, where two wires share the track (12713-12941 and 12987-13399).
- **Where D5 and D6 go:** only to the column 4 cell at 12986-14044 (type 0, one of a kind: best match elsewhere 0.33). D6 true output 14410 -> V 20404 -> row 13505. D5 true output 14759 -> V 20875 -> row 13994. Their inverse outputs are capped, so nothing else on the chip sees these bits.
- **The cell's other wires, not named:** 12984 = V 20948 (four gates in column 4, 11340-11828), 13052 = V 21884 (column 3 10957) and V 20554, 13087 -> 13192 west (READ since: 13087 is output 000, low when picked; 13052 only passes, see the twenty-second block), 13156 -> inverter 14135, 13398 (V 21671), 13436 <- inverter 12880/12917, 13612 <- inverter 12564/12601, 13680 = V 20281, 13712 (V 21851), 13890 <- inverter 12318/12357.
- **Guess, not a finding:** it picks a line count, fed by the wide gates in column 4 rows 11000-12300. Next: name those gates' shared wires (vertical counter bits?), then read inside the cell.

## The fetch slots are read: which screen-memory register is filled when (2026-12-22)
The column 0 bank (16580-18225) picks the 16-clock slots in which screen memory is taken. `verilog/gime_fetch.v`, `check_fetch.py`. **Partly read, see the end.**
- **Strobe:** column 1 NAND5 15578 = N1 and four taps of the start-up ring: once per 16 crystal clocks. V 24438 -> column 0 inverters 15684 and 16126.
- **Two AND-OR-INVERT cells**, column 0: NOT(a AND b OR strobe AND sum).
  - 15755-15895: output 15860 -> buffer -> 16091 -> V 24547 -> 18046 -> V 23293 -> 18500 over latch 4 -> V 22310 -> 18635 -> V 21755 -> column 4 buffer 19928 -> V 20597 / V 20661 = **clock of the third RAM-data register, the screen byte** (30 33 29 26 28 34 21 25). Sum = 15895 = 17453.
  - 16231-16372: output 16335 -> column 1 buffer 16719 -> 16856 -> V 23321 -> column 2 buffer 18220 -> V 22370 / V 22824 (and V 21482 / V 21515) = **clock of the first register** (3 20 19 2 4 12 11 10). Sum = 16372 = 16405.
- **Terms of the strobe:**
  | Gate | Term | One slot per |
  |---|---|---|
  | column 0 NAND6 16580 | gfx, NOT HRES2, NOT HRES1, NOT CK/32, CK/64, CK/128 | 128 clocks |
  | column 0 NAND5 16824 | gfx, NOT HRES2, HRES1, NOT CK/32, CK/64 | 64 |
  | column 0 NAND4 17069 | gfx, HRES2, NOT HRES1, NOT CK/32 | 32 |
  | column 0 NAND3 18117 | gfx, HRES2, HRES1 | 16 |
  | column 1 NAND5 18469 | text, NOT HRES2, no attributes, NOT CK/32, CK/64 | 64 |
  | column 0 NAND4 17664 | text, NOT HRES2, attributes, NOT CK/32 | 32 |
  | column 0 NAND4 17388 | text, HRES2, no attributes, NOT CK/32 | 32 |
  | column 3 NAND3 17032 | text, HRES2, attributes | 16 |
  The first three go to the first register's clock, the other five to the third's.
- **Every rate is half the byte rate the display needs,** so each slot supplies two bytes (inferred from the rates, matching the CoCo 3's 16-bit video fetch). `check_fetch.py` proves slots x 2 = bytes needed for every setting except HRES2 on in CoCo 1/2 mode. Three broken copies fail.
- **A seventh divider stage, CK/128:** column 2, outputs 15499 (V 23204) and 15568 (V 23233, buffered to V 23228), clock 15045 = column 3 NAND3 15531 (CK, CK/64's output 16191, the NOR5 14867).
- **Gault's PMODE 4 case:** with HRES2 on the fetch slots also come 4 times as often (16 instead of 64 clocks). So the earlier idea that the same byte is simply loaded again is not supported. What the screen shows also depends on the address counter, not read.
- **(READ since, see "THE 1986'S SECOND SET IS READ".)** The old text: the a/b halves. b of the third = column 1 NAND2 16230 (text only: 16335 with CK/32 and the other CK/64 sense, 16090 for 80 columns). b of the first = column 1 NAND6 17137, which has the graphics terms again at the opposite phase (17240 for 16/20 bytes) plus others. a = NOT V 24281 (via 15161 and 15475), a ring tap. They look like the second half of a two-step hand-off. Also not read: the second register's clock (V 19806 / V 19832, V 20451 / V 20901), the second-stage clocks, and the address counter.

## The load timing is read: when the graphics register takes a new byte (2026-12-22)
**LOAD = ring pulse AND enable.** The pulse is column 2 NAND2 14904 (V 22583), the one that clocks Z: once per 8 crystal clocks. The enable picks which pulses load. `verilog/gime_load.v`, proved by `verilog/check_load.py`.
- **Route back from the register:** 8988 <- 8987 over column 9 <- jog x 16015 <- column 8 inverter 9100 -> 9062 <- V 17231 <- 12242 <- V 18364 <- 14025 over column 6 <- V 19491 <- **column 5 buffer 20240 -> 20378** (also clocks the flip-flop at column 4 21107-21612) <- V 20892 <- 19682 over latch 20 (pass-over row, photo) <- V 21576 <- **column 3 NOR2, output 18147**, inputs 18113 = the pulse, 18077 = V 22312 <- 18183 over the column 2 cell <- V 23223 <- **column 1 NOR2, output 18744**.
- **The enable is a sum of products,** two NAND3s (column 1 18012 and 18781):
  | Gate | Term | One load per |
  |---|---|---|
  | column 2 NAND6 17837 | gfx, NOT HRES2, NOT HRES1, NOT N1, CK/32, CK/64 | 64 clocks |
  | column 1 NAND5 17839 | gfx, NOT HRES2, HRES1, NOT N1, CK/32 | 32 |
  | column 1 NAND4 18082 | text, NOT HRES2, NOT N1, CK/32 | 32 |
  | column 1 NAND4 18921 | gfx, HRES2, NOT HRES1, NOT N1 | 16 |
  | column 2 NAND3 18779 | text, HRES2, NOT N1 | 16 |
  | column 2 NAND3 20452 | gfx, HRES2, HRES1 | 8 |
- **Lines:** V 23530 = NOT HRES1 (= V 24427 through row 20074), V 23709 = HRES1 (= V 24488 through 20111), V 23560 = V 22522 = NOT N1, V 23446 (16430-18225) = buffered CK/32 (row 16437 bends onto it). Row 17662 of column 1 is row 17592 bent down on metal 2 (photo), not V 23530. HRES0 and CRES are not used.
- **A sixth divider stage, CK/64:** toggle flip-flop, column 3 15700-16280 (type 22; no D row), clock 15742 = column 4 NAND2 15669 (start line, NOR5 14867). NOR5 inputs: 14691 = NOT CK/32, 14727, 14763, 14798, 14833 = the CK/32 stage's four. This corrects the older "two NOR4s". Clear 15988 (V 22344): the line end, see "THE MODULES ARE JOINED".
- **Proof:** one load per byte in all 32 FF99 settings in CoCo 3 graphics, in both text widths and in all CoCo 1/2 modes; and the pixels of one byte exactly fill the time to the next load in every mode tested. Three broken copies fail.
  - The pixel test leaves out CRES = 3, more than 640 pixels, and 16 colours in 16 or 20 bytes (32 or 40 pixels): no dot rate is slow enough for that last one, so it would shift 4 times for 2 pixels.
- **Gault's PMODE 4 result:** with HRES2 on the register loads every 8 clocks and the dots come every 16, so only bit 7 is ever shown. With V0 set it is one load per 16 clocks at 14.3 MHz: all 8 bits. His result is explained at both ends. (Memory slots also speed up, see the fetch section above.)
- **(The pulse's clock is worked out since, see "THE LOAD PULSE FALLS IN THE SAME CRYSTAL CLOCK".)** Not read: its position against the dot clock. (The CK/64 sense is settled since: it is the inverse, see "1987 LOAD SIGNAL READ".) The column 0 bank turned out to be the fetch timing, next section up.

## Nick Marentes' 256-colour page: a hardware match for FF99 D4, and nothing on a palette bypass (2026-12-22)
Source: https://nickmarentes.com/ProjectArchive/256mode.html (from the Discord group, via the user).
- **Robert Gault's observation, '86 GIME, CoCo 1/2 mode, PMODE 4:** with HRES = 1xx in FF99 only bit 7 of each screen byte counts. STA FFC1, FFC3, FFC5 cures it. He expected FF99 to do nothing there.
- **The die explains it.** HRES2 (FF99 D4) has no CoCo 3 gate (found earlier). In PMODE 4 (GM = 7, A/G on, V0 = 0) HRES1 is on, so with D4 on no term of the dot rate gates fires and the rate falls to 1.79 MHz instead of 7.16. FFC1 sets V0, HRES1 goes off and the rate is 14.3 MHz. **Proved for every FF99 value** (`verilog/check_ff99old.py`); D0-D3 make no difference, as his "1xx" says. A copy with D4 masked fails.
- **What it tells about loading (inference):** at 1.79 MHz a pixel lasts 16 crystal clocks. Only bit 7 showing means a new byte at least every 16 clocks, twice the normal PMODE 4 rate or more. At 14.3 MHz 8 pixels take 16 clocks, which fits one byte per 16. Use as a check when the load timing is read.
- He also gives FFBA/FFBB (palettes 10, 11) for the PMODE 4 colours: our two colours with CSS on.
- **The 256-colour theory:** the service manual's block diagram has a register that seems to carry the graphics shift register's output past the palette. On this die q4-q7 each drive exactly three gates, all of them the register's own shift gates (q4: 10731, 11675, 12199; q5: 7238, 10834, 10975; q6: 7902, 8285, 10521; q7: 8358, 10452, 11535). So no 8-bit pixel leaves this register. Not covered: the palette output side, the DACs, a path from the memory latches, the 1987 chip.
- The page also says the 210-line setting repeats lines without end on both chips (FF99 D5/D6; vertical counter, not read).

## CoCo 1/2 colours: letters, semigraphics and graphics read (2026-12-22)
Letters, semigraphics and graphics are read and proved.
- **NAND8 pin rule:** nine rows. The end row with the metal strap via is the output, the other eight are inputs. Same as the lines-per-row NAND8.
- **It is a sum of products.** Each `old` input comes from a wide NAND whose inputs are themselves NAND outputs, one per product term.
- **old[1]** = column 7 NAND8, inputs 20473-20718, output 20751/20754 -> H 20754 -> V 18849 -> H 19606 -> V 19702 -> column 5 row 20764. (The tracer also joins row 20613 and the column 8 wire to the output. Two vias near x 17735 at rows 20613 and 20754 show that the column 8 wire goes to 20613.) Its eight terms:

| Input row | Term | Term's inputs |
|---|---|---|
| 20473 | column 7 NAND4, out 20404 (V 17648) | 20265 = NOT P, 20300 = Q, 20336 = T, 20369 = NOT G |
| 20509 | column 6 NAND4, out 20512 | 20371, 20407, 20442, 20475, not named |
| 20547 | column 6 NAND4, out 20685 (V 18172) | 20545 = Q, 20581, 20616, 20652 = NOT G |
| 20577 | column 7 NAND4, out 20160 (V 17740) | 20020 = U, 20056 = Q, 20092 = T, 20126 = NOT G |
| 20613 | column 8 NAND8, out 20751 | 20472, 20507 = P, 20542, 20577, 20610, 20650, 20683, 20717 |
| 20648 | column 7 NAND8, out 21031 (V 17650) | 21067, 21102, 21137 = R7 (latch 43), 21172 = R0 (latch 38), 21206, 21241, 21276 = P, 21312 = NOT G |
| 20683 | column 7 NAND8, out 21625 (V 17622) | 21346 = NOT G, 21380 = P, 21415 = d, 21450, 21485, 21520 = R7 (latch 43), 21555, 21590 |
| 20718 | column 8 NAND8, out 20437 (V 17092) | 20158, 20192 = P, 20228, 20264, 20299, 20334, 20370, 20403 |

  - **Q = CSS** (FF22 D3) and **T = J** (text mode); routes below. P = V 17057 = NOT A/G and U = V 18258/17604/16339 = NOT R7. NOT P = V 18408, from a column 7 inverter (19987 -> 19950).
  - **d is the c/d latch beside the row counter.** Here it meets R7 (the semigraphics bit of a screen byte) and NOT G in one gate. That supports the older guess that d means "lower half of a semigraphics cell". Not proved.
- **old[3]** = column 9 NAND5: output 18761 -> V 15469 -> column 8 row 17752. Inputs 18798 (V 14533, V 13419), 18830 (V 15466, column 8 row 20820), 18869 (V 15389, column 8 row 17123), 18902 (V 14856, column 9 row 20055), 18937 (V 16145, column 8 row 18101).
- **old[0], old[2]:** column 6 rows 16295 and 18839, not read past the leads. 16186-16364 looks like a selector.
- **Column 9, 19000-20580, is a bank of NAND8s and one NAND3**, probably more product terms. Their inputs come from the left, columns 10 and up. Not traced.
- **Screen byte latches at the gates:** 38 true (R0) -> V 18824; 37 true (R3) -> V 18791; 45 true (R6) -> V 17033 and V 18754; 43 true (R7) -> V 18139. Latches 39, 41 and 44 have their outputs traced too, but not their bits. 39 and 41 appear to share one D wire, which could be a tracer merge.
  - **CORRECTION:** an earlier version of this line called 37 and 45 inverse. They are flip 1 latches, where `latches.json` has Q and Q2 the other way round (see "CORRECTION, latch outputs"). The rows used, 16918 and 19147, are the true outputs.
- **CSS route:** latch 98 inverse output (column 14 row 7331) -> V 9589 -> H 7302 -> column 13 inverter (in 7302, out 7336) -> V 10882 -> H 7513 -> row 7520 across column 10 (taken as a crossing; a pad sits near that row) -> V 14520 / 14505 -> H 18519 -> V 16262 -> H 19496 (column 8 NAND4 input) -> V 17741 -> column 7 row 19882 -> V 18379.
  - **CORRECTION:** CSS does not enter latch 46, as this section said before. It turns the corner at x 17741, just outside the cell. The latch's D comes in from the other side (H 19498 -> V 18846 -> H 19574), from R1.
  - Latch 97 (FF22 D2) has no wire on either output: unused.
- **T route:** J -> column 5 row 17131 -> V 19651 -> H 16046 -> V 18610 -> V 15965.
- **P = NOT A/G, "old text mode".** Column 8 row 20506 leaves left through a jog at x 16520 that the tracer drops -> H 20543 -> V 14754 / 14762 / 14771 -> H 11987 over a column 10 cell -> V 13365 -> H 11846 over column 11 -> V 12070 -> H 11772 over a column 12 tap strip -> V 11026 -> H 11740 over a column 13 flip-flop (copies without the wire show bare rows there) -> V 9765 -> row 8243 = inverse output of latch 99.
- **U = NOT R7, "not a semigraphics block".** Driver: column 6 inverter, input 21558 (V 18139 = R7), output 21521. The poly pad is on the lower row, so 21521 is the output. U goes V 18258 -> 17604 -> 16339 -> H 12622 / 12617 over columns 9 and 10 -> V 13360 -> column 11.
- **The gates come in pairs, one with U and one with NOT P.** A pair says NOT R7 OR NOT P = NOT (bit 7 AND old text mode) = "not a semigraphics block".
  - **CORRECTION:** the version of this section in commit 98c5195 called P's route contradictory, because "text AND NOT P" can never happen in CoCo 1/2 mode. The route was right. Those halves are simply idle there; they come from expanding the expression. The guess that P means "inside the picture" is withdrawn.
- **Letters, all four bits** (`verilog/gime_oldtext.v`, S = foreground pixel, C = attributes on):

| Bit | U gate | NOT P gate | Meaning |
|---|---|---|---|
| 0 | column 7 NAND4 out 16256: 16291 = NOT C, 16327 = J, 16364 = U, 16397 = S | column 6 NAND4 out 15980: 16014 = NOT C, 16050 = J, 16087 = NOT P, 16120 = S | pixel |
| 1 | column 7 NAND4 out 20160 | column 7 NAND4 out 20404 | CSS |
| 2 | column 11 NAND3 out 12333: 12229 = U, 12264 = J, 12299 = NOT G -> V 13389 / 13376 / 13388 -> H 14291 -> column 9 row 19042, NAND8 out 19250 | column 9 NAND3 out 19601: 19634 = NOT G, 19669 = J, 19704 = NOT P | on |
| 3 | column 11 NAND3 out 12088: 12124 = NOT G, 12160 = J, 12196 = U -> V 13421 -> column 9 row 18798 | column 8 NAND3 out 16218: 16254 = NOT G, 16289 = J, 16324 = NOT P -> row 16150 | on |

  - So letters use palettes 12/13, or 14/15 with CSS on: VCC's numbers. **Proved with yosys** (`check_oldtext.py`), with the unread graphics terms held off. It also proves these gates never change CoCo 3 text.
  - S = 1 gives the odd palette. Which of the two is ink depends on the sense of S here: settled since, see "THE 1986 TEXT PATH".
  - NOT G also runs on V 15872 (one wire, 15555 to 20855) and V 14471. J reaches column 11 by H 18380 -> V 14694 -> H 14329 over column 10 -> V 13169.
- **Two wires on one track, how to tell:** where an upper wire ends one row above where a lower one starts, a real gap shows the background as a slit running past the ends of both wires (x 19655 at y 16031, C above and J below; x 20365 at y 17115). A bar no wider than the wire is the wire itself (x 17055 at y 16650). Brightness alone does not separate them.
- **What the other named terms say.** With M = graphics mode:
  - 20404: (NOT P) AND CSS AND J AND (NOT G). 20160: U AND CSS AND J AND (NOT G). So bit 1 is set in text mode with CSS on.
  - 20685: CSS AND V 19366 AND M AND (NOT G). Column 8 NAND3 out 20820, which sets bit 3, takes V 19366 and M too, with a third input that is probably NOT G. So V 19366 looks like "two-colour graphics": palettes 8-9, or 10-11 with CSS on. VCC's source has the same numbers (`CC2PaletteSet` = 8, 0, 10, 4 in `tcc1014graphics.cpp`; text uses 12-15). V 19366's driver is not found.
- **Screen byte, second stage, all eight bits:** each D row meets the true output of the matching third-register latch. R0 = 38, R1 = 46, R2 = 39, R3 = 37, R4 = 44, R5 = 41, R6 = 45, R7 = 43. (39 and 41 do not share a D: both cross x 18114, a tracer merge.)
- **Semigraphics, all four bits** (`verilog/gime_oldsemi.v`). One gate per quarter for each colour bit. Every gate has NOT G, P and R7, and:

| Quarter | row half | side | shape bit | bit 0 (R4) | bit 1 (R5) | bit 2 (R6) | bit 3 (shape bit inverted) |
|---|---|---|---|---|---|---|---|
| upper left | NOT d | left | R3 | column 8, 16394 | column 8, 20437 | column 8, 19809 | column 8, 15767 |
| upper right | NOT d | right | R2 | column 9, 18170 | column 8, 20751 | column 9, 20299 | column 8, 18101 |
| lower left | d | left | R1 | column 7, 16431 | column 7, 21625 | column 9, 19741 | column 9, 20055 |
| lower right | d | right | R0 | column 8, 17404 | column 7, 21031 | column 9, 19286 | column 8, 17123 |

  - Lit quarter = palette 0-7 from bits 6-4, unlit = palette 8. Same as VCC's code (`(Character & 112) >> 4`, else 8). **Proved with yosys** (`check_oldtext.py`) together with the letters and with "CoCo 3 text is never changed".
  - **d = 1 is the lower half of a block.** That settles the older guess: it goes with R1 and R0.
  - Wires: R0 = V 16058 (from V 17002, latch 38); R1 = V 17213 / 16027 / 15705, inverse from column 9 20645 -> 20613; R2 = V 18757 -> 18243 -> V 17685 -> 18381 -> 18449 -> V 15621, inverse 18346; R3 = V 17500, inverse 15452; R4 = V 17747 -> 17546 -> V 15497; R5 = V 19518 -> 21138 -> jog x 18848 -> 21103 -> V 17493; R6 = V 17033 -> 19879 -> V 16344; R7 = V 18139 and V 16000. NOT d = column 8 inverter 20997 -> 20962 -> V 16318 / 16327 / 16111.
  - Right = V 17706 -> 18208 -> V 15649 / 15659; left = V 18352, column 7 inverter 19117 (in) -> 19079 (out).
  - **Supply ties:** column 7 row 20229 (V 17029) and column 9 row 17820 (V 14790) are tap strips with one contact missing on the right, where the wire picks up the supply. They hold spare gate inputs on.
  - **Left and right, traced: left = NOT (text AND NOT HRES2 AND Z), Z = the half-character clock.**
    - V 15912 = V 18352, one wire: column 8 row 16497 -> jog at x 16990 -> H 16531 -> column 7 row 16534. No longer an assumption.
    - Back to the driver: V 18352 -> 20023 over column 6 -> 20033 over column 5 -> jog x 20236 -> H 19891 over column 4 (cell with input 19961, outputs 19926 / 19996; row 19891 has no pin) -> jog x 21785 -> **column 3 NAND3, output 19927, inputs 19962, 19997, 20034.**
    - 19962 <- V 22763 <- 17696 over column 2 -> via (23200, 17696) -> metal 1 -> via (23200, 17767) -> H 17767 -> 17768 over column 1 -> V 24238 = **NOT HRES2** (V 24232 of the dot rate gates). **CORRECTION: the first reading of this input was CK/32, wrong.** Row 17766 left of the column (V 22643, buffered CK/32) ends at x 23129; the wire at x 23191 is another one (photo).
    - 19997 = V 22635 = V 21662 = text (NOT M).
    - 20034 = **Z = output of a D flip-flop, column 1 20669-21193**: inverse output 21193 (not wired), output 21123, clear 20914 (V 23463, source not traced), D 20704, clock 20669 (own clock buffer at +524, the same place as F2's).
      - D = V 23596 / 23603 <- column 2 buffer, output 15744, input 15675 = **NOT CK/32** (column 0 inverter 11906).
      - Clock = V 23348 <- column 2 NOR2, output 16821 (series pair on the right), inputs 16753 = NAND2 14904 (14871, 14940) and 16787 = V 23331, true output of the latch at column 2 13370-13650. 14871 (V 23721, FF3), 14940 (V 23750, FF2's D) and the latch are taps of the start-up ring. With L = 1 the ring just shifts NOT T along, so this is a short pulse once per T cycle, every 8 crystal clocks, in every mode. It falls in the second clock after T goes high (worked out 2026-12-24).
      - So Z is NOT CK/32 delayed by a fixed few clocks: 16 clocks low, 16 high, one cycle per 32-column character. This holds for any phase of the pulse.
      - **WRONG, false join at x 21900, see the RAM address selectors:** Z also clocks the flip-flop at column 3 14724-15252 (clock 15252, D 15212 = the F1 AND F2 gate) and feeds column 3 15355, column 1, columns 5 and 6 (20311 / 20303). Not read.
      - Buffered NOT CK/32 (V 23596, V 24517) also feeds five gates of the mode-dependent bank in column 0 (16685-17804). That bank is the next place to look for the load signal.
    - **From HRES2 (FF99 D4), no CoCo 3 gate on it:** with D4 on in CoCo 1/2 text the right half never comes, so blocks would repeat their left half. The dot rate changes too. A prediction, not tested. **(CONFIRMED on both chips by Luc Dion, see "THE LEFT AND RIGHT OF A BLOCK".)**
    - Not checked: that Z's edges line up with the pixels after the pipeline delay. **(Checked since, same section.)**
- **Old graphics, all four bits** (`verilog/gime_oldgfx.v`). M = graphics, C = four colours in graphics, q0/q1 = pixel register:

| bit | gate | inputs |
|---|---|---|
| 0 | column 5 NAND2, out 18700 | M, q0. Shared with the CoCo 3 modes |
| 1 | column 6 NAND4, out 20512 | 20371 = C, 20407 = M, 20442 = NOT G, 20478 = q1 |
| 1 | column 6 NAND4, out 20685 | 20545 = CSS, 20581 = NOT C, 20616 = M, 20652 = NOT G |
| 2 | column 9 NAND4, out 18623 | 18483 = C, 18519 = CSS, 18554 = M, 18587 = NOT G |
| 3 | column 8 NAND3, out 20820 | 20855 = NOT G, 20892 = M (via V 16972; H 20822 stops outside the cell), 20927 = NOT C (V 17672 -> V 18115) |

  - Two colours = palettes 8/9, or 10/11 with CSS. Four colours = 0-3, or 4-7 with CSS. Same as VCC's `CC2PaletteSet` (8, 0, 10, 4).
  - **Proved with yosys** (`check_oldgfx.py`): every byte, every pixel, all eight 6847 graphics modes with their documented SAM V0, and no effect in CoCo 3 mode. No conditions left.
  - Routes: C = V 14988 -> 18483 -> V 15498 -> 18798 -> V 17034 -> 18906 -> V 18568; NOT C = column 6 inverter 21627 (in) -> 21592 (out), V 19366; q1 = column 11 9788 -> V 13701 -> 11777 -> V 14939 -> 12094 over column 9 -> V 15889 -> 12273 -> V 17228 -> 12978 -> V 18337 / 18324 -> 20478.
  - Two wires on one track, x 14983, split between 19079 and 19111: above = 18623's output, below = 20299's.
  - Every input of the four `old` collectors now has a named gate behind it.
  - **WITHDRAWN, C here is NOT GM0, see "THE 1986 TEXT PATH":** **What the depth hangs on:** C depends on SAM V0 as well as GM. Only GM = 0 gives four colours with V0 = 1, and every GM but 7 gives four colours with V0 = 0. So a wrongly paired mode (GM = 1 with V0 = 0) should show four colours here, where a 6847 shows two. A prediction, not tested.
- **The second attribute pair (K, M', N): SOLVED, it can never act.**
  - N = NOT G (net of V 18235): CoCo 1/2 mode.
  - M' = P = NOT A/G: column 7 row 21380 -> H 21381 -> jog at x 18315 (one unbroken wire on the photo) -> H 21348 over column 6 -> V 19701 -> H 21218 over column 5 -> V 20890 -> H 21011 over column 4 -> V 21508 -> 20801 -> V 22338.
  - **(WRONG: K = R7, see "THE 1986 TEXT PATH".)** K = NOT R5: the inverse output (row 20904) of latch 34, D = 21114, shared with latch 18. **Correction:** row 20974 is a pass-over row of that latch, not its output.
  - So the pair needs CoCo 1/2 mode, A/G off and C on. In CoCo 1/2 mode C needs A/G on (9955 and 9918 both take A/G). Proved in `check_oldgfx.v` for every register setting.
  - It looks like colour attributes for CoCo 1/2 text, wired but never switched on. That is a guess about intent. It would need C with A/G off, and no gate gives that.
- **Next (done, see "The load timing is read"):** the load timing.
- **Tools:** `farnet86.py` follows one wire across the tile cuts; `pinnets86.py` lists every wire that meets two or more pins in given stretches of columns.

## Question from Discord: FF99 bits 6-5 = 10
brizalevivacoco asks what the "210" lines-per-field setting does and where it latches. **ANSWERED: latches 23 (D5) and 22 (D6) feed a 3-to-8 decoder whose two "10" outputs are not connected, so (see also "The three frame latches": the picture/border switch freezes) that setting has no first or end line (see "THE VERTICAL COUNTER IS READ")**; not a priority by itself.

## THE 1986 TEXT PATH: screen byte to font ROM, inverse letters, and a false join corrected (2026-12-24)
`verilog/gime_oldfont.v`, proved by `check_oldfont.py`; `check_fetchseq.py` now runs text on both chips.
- **The font ROM takes its character straight from the third RAM-data register,** all of it. Bit 0 = latch 30. Bit 1 = latch 33: 18074 -> V 21616. Bit 2 = latch 29: 18770 -> V 20301 -> 18110 -> V 21645. Bit 3 = latch 26 (red). Bit 4 = latch 28: 18214 -> V 20641 -> 18148 -> V 21463 -> V 22314 (green). Bits 5 and 6 go through gates (blue, yellow).
  - **CORRECTION: green is bit 4, not bit 1.** V 21463 is two wires end to end, with vias at 18148 and 18180. Only the lower one is latch 20 (bit 1, to the byte switch). So "red and green come from two different registers" is gone: both are the third register.
  - The tracer also joins 18110 to latch 34 (bit 5) through the track x 19861-19866. By use that is a false join (bit 5 goes to blue); the spot was not looked at.
- **Yellow = font bit 6 = NAND3 column 6, output 14793** (-> V 19783 -> 14724 -> V 20748 -> 14660 -> 14589 -> V 22591), inputs:
  - 14899 <- V 18765 <- 15419 = NAND2 column 7: 15385 = G (V 17749), 15455 = latch 21 (V 18701);
  - 14864 <- V 18798 <- 15594 = NAND3 column 7: 15629 = NOT G, 15664 = NOT P (V 18413), 15700 = latch 21;
  - 14829 <- V 18390 <- 17927 = NAND3 column 8: 17961 = NOT G, 17999 = P (V 17057), 18035 = NOT S5 (V 17094).
- **Blue = font bit 5 = NAND2 column 7, output 17686** (-> V 18850 -> 17582 -> V 20310 -> 15842 -> V 22606 -> V 22237), inputs 17721 = NOT S5 (inverse of latch 34, 20904 -> 20895 -> V 19252 -> 20720 -> V 18477) and 17652 <- V 18445 <- jog <- **20893 = NAND5 column 6:** 20720 = NOT S5, 20755 = NOT S6 (V 19223 <- 20545 <- V 20533 <- 20415, inverse of latch 21), 20790 = V 19366 = GM0, 20824 = P, 20859 = NOT G.
- **So (S = screen byte, old = CoCo 1/2 text):** bit 6 = old ? NOT S5 : S6. Bit 5 = S5 OR (old AND GM0 AND codes 0-31).
- **Inverse letters = NAND4 column 5, output 21392** -> V 20264 -> XOR input 20765. Inputs:
  - 21427 <- V 20296 <- 21356 = NAND6 column 5: 21148 = NOT G, 21183 = GM1, 21217 = P, 21251 = GM0, 21287 = NOT R6, 21323 = R5;
  - 21462 <- V 19861 <- 20928 = NAND5 column 6: 20963 = NOT G, 20998 = P, 21035 = GM1, 21069 = NOT GM0, 21104 = NOT R6;
  - 21498 <- V 19482 <- 21208 = NAND6 column 6: 21243 = NOT R5 (inverter 21139 -> 21174), 21279 = NOT R6, 21314 = GM0, 21349 = P, 21383 = NOT GM1, 21418 = NOT G;
  - 21532 <- hook at x 20260 <- 21568 = NAND4 column 5: 21602 = NOT G, 21637 = P, 21672 = NOT GM1, 21706 = R6 (V 18754).
  - NOT R6 = inverter column 6 21697 -> 21660. GM1 = inverter 21487 -> 21452. R5, R6 = second stage (latches 41, 45).
- **NOT GM1:** latch 100 inverse 8417 -> V 9706 -> 8630 -> V 10969 -> 8667 -> jogs -> 8778 over columns 10 and 9 -> 8812 -> V 15958 -> 19531 -> bend -> 19638 -> V 18285. The spot at (15800, 8812) is crowded; the function it gives is the documented one.
- **FALSE JOIN: V 13180 is two wires,** vias at 10905 and 10940, bare chip between them (whole-chip photo at 5x). Upper = attributes wire C. **Lower = NOT GM0:** latch 103 inverse 10372 -> V 9703 -> 10551 -> V 10742 -> 10830 -> V 12102 -> 10937 -> V 13180 -> 11113 -> V 14988 -> 18485 -> V 15498 -> 18798 -> V 17034 -> 18906 -> V 18568. So "C" on V 14988 / V 18568 is NOT GM0, and V 19366 is GM0, not NOT C.
  - **Old graphics depth hangs on GM0 alone,** as on a 6847. `gime_oldgfx.v` corrected, proof still holds. The prediction "GM = 1 with V0 = 0 shows four colours" is WITHDRAWN. (The shift step still comes from the real C, so mismatched modes stay odd.)
- **K of the dead attribute pair is R7, not NOT R5:** row 5:20974 is a wire that only passes over latch 34, from V 19830 <- 21558 (R7). So the pair is attribute colours for SEMIGRAPHICS. It takes the real C (V 20511), so it still can never act.
- **SENSE OF S SETTLED.** Proved: with GM0 = GM1 = 0, codes 64-127 are inverted, so ink is S = 0 = palette 12 (black in BASIC's palette) on 13 (green), and codes 0-63 are the other way round. GM0 = 1 makes 0-31 small letters, not inverse. GM1 = 1 swaps everything. This is the 6847T1. The cell is an XOR, not an XNOR: the other one would swap CoCo 3 text colours (check_text fails).
- **Second-stage registers** (screen byte R0-R7, attribute): one clock wire, NAND3 column 6 output 14061 = NOT (dot clock 13957 AND LOAD 14027 AND 13992) -> buffers column 6 17585-17720 and column 4 17865-18010. 13992 <- V 19876 <- 13925 <- V 22290 <- 13963 = column 2 13885-14040 **(CORRECTED 2026-12-24, twice: 13963 is the INVERSE OUTPUT OF RING LATCH column 2 13894. Rows 13997 = F1 and 14031 = A0 only pass over it. See "LOAD PULSE AND DOT CLOCK, SOLVED".)** Which level opens the latches is not read either.
- **Clock by clock, both chips:** at every text load the third register holds the next character, and with attributes on the first register holds that character's own attribute, at 32/40 and 64/80 columns. Same bus assumption as for graphics. The second-stage clock itself is not in the run.

## THE 1987 TEXT PATH: the same font and inverse gates as the 1986 (2026-12-24)
- `verilog/gime87_oldfont.v`, proved equal to `gime_oldfont.v` by `check_oldfont87.py`; four broken copies fail. Pins of every gate are in the Verilog comments.
- **Seven wires enter the right side of the font ROM.** 3669 = bit 4, 5310 = bit 6, 5903 = bit 5, 6357 = bit 3, 7894 = bit 2, 8103 = bit 1, and 4264 = clock W, the clock of the screen byte latches, which runs along the ROM. Bit 0 comes in at the lower edge: V 9991 -> 8417 -> 8335.
- Bits 0-4 come straight from the W latches: bit 0 5378 -> V 10787 -> 8101 -> V 9991; bit 1 8205 -> V 12013 -> 7089 -> V 11557 -> 7822 -> V 10762 -> 7717 -> V 9941 -> 8101; bit 2 9707 -> V 12212 -> 7647 -> V 10823 -> 7892; bit 3 7368 -> V 12017 -> step under row 6775 -> V 12040 -> 6251 -> V 11560 -> 6984 -> V 10642 -> 7054 -> V 9940; bit 4 4540 -> V 10701 -> 3528 -> V 9904 -> 3668. S6 = 6949 -> V 12153 -> V 12176 -> 4716 -> V 11331 -> 5937 -> V 10822 -> 5239. S5 = 3737 -> V 11560 -> 5518 -> bend -> 5587.
- **Mode wires.** CoCo 3 = row 5413, as known. Text = NOT A/G = V 11240 -> step under row 7647 -> V 11217 -> 6634 -> bend -> 6669 -> V 9778 (one wire up to 4995). Old mode = V 11297 -> step under row 7575 -> V 11269 -> 6669 (column 2) -> bend -> 6704 -> V 9969. NOT GM0 = latch 25 13336 row 13425 -> step at y 13395 -> V 11043 -> 12127 -> V 9009 ... V 9010 -> 6927 -> metal 2 up at x 9100 -> 6704 over column 0 -> via (9718, 6597) -> V 9717 -> V 9749 -> 5308. GM0 = inverter 1 5288 -> V 10542, and inverter 0 6648 -> V 9242. NOT GM1 = V 12238 -> 6879 -> V 11381 -> 6599 -> V 10698 -> 6529 -> steps left to right -> V 10712; GM1 = inverter 1 6474 -> V 10571. The west end of V 12238 is named by use; the others are followed to the latch.
- **Invert goes to the library XOR 3 6310** (output 6320, inputs 6390 and 6495, not in cells87.csv). 6495 <- V 11962 -> V 11992 going down, by use the text dot, not followed. Output -> V 11525 -> 5483 over column 2 -> V 10572, not followed further.
- **Flip-flop 1 8018-8600** (gap in the cell map) is on the text clock V 10027; output 8030 -> V 9738 -> V 9752 -> 6111, 5797, 5657 (column 1). Rows 8415, 8450, 8485 on it come from second-stage screen byte latches. By use the semigraphics dot. **(READ since: no flip-flop but a four-way selector, see "THE 1987 COLOUR BITS".)**
- **False joins removed** (each looked at):
  - Column 0 pin stubs end at x 9665-9670: 5239, 5273, 5308, 5484, 5657, 5692, 6320, 8030 do not reach the wires that start at x 9700-9760 on the same rows.
  - 5555 (x 9762-9811) is a step of V 9802 to V 9773, not a row. 5487 is the step V 9749 to V 9717. The step V 9774 to V 9745 at y 5505 is hidden under row 5518.
  - Rows 6564, 6669, 6704 and 6774 of column 1 all bend up one row before column 2 (to 6530, 6634, 6669, 6704). The tracer ran them straight across, which made "text" and "old mode" one wire.
  - 6984 over column 3: two rows, the left one ends in the via (11545, 6980).
- Tool: `tools/colpins87.py col y0 y1` lists every row that touches a column with its nearest wires.

## THE 1987 COLOUR BITS: all four read, every mode, proved equal to the 1986 (2026-12-24)
- `verilog/gime87_color.v`, `check_color87.py`: equal to the 1986's gime_textcolor + gime_oldtext + gime_oldsemi + gime_oldgfx + gime_gfxcolor for every register setting, screen byte and attribute byte. Six broken copies fail. The pins of every gate are in the Verilog comments.
- **One wide gate with an output inverter per bit:** bit 0 = 1 4040, bit 1 = 0 6930, bit 2 = 0 7660, bit 3 = 0 7382. Every input is accounted for. They give the inverted colour, as on the 1986. Bit 1 -> V 9212 -> 8032 = D of flip-flop 0 7940; bit 2 -> V 9296 -> 8659 (0 8568); bit 3 -> V 9768 -> 7229 -> V 10761 -> 6809 (2 6718); bit 0 -> 4052 -> V 12175 -> 4157 -> V 12931 -> 5308 (5 5218).
- **Built differently, same result.** (a) One selector picks the lit quarter of a block, where the 1986 has 16 wide gates. (b) The attribute enable is attr_en AND (blocks OR CoCo 3 text), so the 1986's dead "attributes on blocks" gates are in the 1987 too, folded in. Dead here as well: attr_en needs A/G on in the CoCo 1/2 modes. (c) One gate, 1 5050, draws plain letters in both the CoCo 1/2 and the CoCo 3 text mode.
- **THE BLOCK SELECTOR, column 1 8018-8600** (gap in the cell map; CORRECTS "a flip-flop" in "THE 1987 TEXT PATH"): the 590 px cell of the six border selectors, upside down. Offsets from the S1 end: +16 S1 = 8589, +51 = 8554 = R1, +120 = 8485 = R0, +155 = 8450 = R3, +190 = 8415 = R2, +399 S2 = 8206, +470 = 8136 = A/G (forces 0), output +575 = 8030. Row 8380 passes over it.
  - 8589 = left = NAND3 5 7104 of text (V 13928), NOT HRES2 (7158 -> via (13983, 7155) -> V 13987) and V 13903 = the half-character clock (by use; it comes from the flip-flop 6 9092-9692). The 1986 has the same gate.
  - 8206 = lower half: V 8980 -> V 8981 -> 12621 -> V 8518 -> 13392 -> V 8180 -> hidden step under row 17127 -> V 8209 -> 17407 = NAND2 21 17350, cross-coupled with NAND3 21 17490. **It does not touch the reset row 17127.** Set by 17372 (V 7791); cleared by 17512, which is also on row counter flip-flops (20 18850, 20 19828), or by 17547 (V 7580). Which counts set it: not read. **(WRONG and read since, see "THE HALF OF A BLOCK".)**
  - 8136 -> V 11561 -> 11208 = output of inverter 3 11188 of NOT A/G.
- **Names:** semigraphics = NAND3 1 6022 (6041 = R7 by use, old mode, text) and the strong inverter 1 4938. Attributes on = V 11300 -> 7438 -> V 10585 -> step under metal 2 -> V 10488 -> step under 6041 -> V 10515 -> step under 5692 -> V 10482 -> 4750 -> V 9999. R4 = latch 0 3648 (3947 -> metal 2 at x 9872 -> 3772). CSS = inverter 5 8848 of NOT CSS -> V 13048 -> 7577 -> V 11498 -> 7194 -> metal 2 at x 10787 -> 7263 -> V 10641 -> 7578 -> V 9713 -> V 9712. (The step from V 12879 to V 12898 near y 10260 is from the net data.) Graphics bit 3 = 6705 -> V 11325 -> 7158 -> metal 2 at x 10755 -> 7194 (column 1) -> V 9972 -> 7438.
- **Attribute latches by which gate they feed:** ink 0 4066 (bit 0), 0 3228 (bit 1), 1 3194 (bit 2); paper 1 4346 (bit 0), V 10821 (bit 1), V 10516 (bit 2). **(Matched to the RAM data bits since, see "THE 1987'S SIXTEEN SCREEN LATCHES".)**
- **False joins removed** (each looked at): 6949 / 6950 at x 10580 (gfx1 and attributes on); 6041 over column 1; 6251 and 6425 between columns 1 and 2; 7229 left of x 9765; 7158 over column 6; V 9107 at y 6440 (two wires); 6984 left and 7017 at x 9880 are one wire, through via (9764, 7050).

## THE 1987'S SIXTEEN SCREEN LATCHES: second stage matched to the RAM data bits (2026-12-24)
The block right of the font ROM, columns 0-4. Each data input was followed back to the first-stage latch it copies. First stage: W = character byte, X = attribute byte.

| Bit | First stage, character | Second stage, character | First stage, attribute | Second stage, attribute | Attribute bit is |
|---|---|---|---|---|---|
| 0 | column 2 5080 | column 2 8048 | column 2 4556 | column 1 4346 | paper 0 |
| 1 | column 4 8188 | column 1 7688 | column 4 8606 | column 3 7848 | paper 1 |
| 2 | column 4 9698 | column 2 7618 | column 4 9278 | column 3 7420 | paper 2 |
| 3 | column 4 7350 | column 1 7034 | column 4 6058 | column 0 4066 | ink 0 |
| 4 | column 2 4240 | column 0 3648 | column 2 3100 | column 0 3228 | ink 1 |
| 5 | column 3 3728 | column 2 5498 | column 2 3508 | column 1 3194 | ink 2 |
| 6 | column 4 6940 | column 2 5918 | column 4 6476 | column 3 8430 | underline |
| 7 | column 4 5638 | column 3 5708 | column 4 7770 | column 3 8838 | blink |

- **This is the documented attribute byte** (7 blink, 6 underline, 5-3 foreground, 2-0 background). The names ink, paper, underline and blink came from the gates these latches feed, so the two readings are independent.
- **False join, bits 0 and 3:** row 4366. Its left piece (via (9967,4367)) bends down at x 10020 to row 4401 = bit 3's wire; the pin of latch 1 4346 has its own rounded end at x 10105 = bit 0.
- **Hidden steps:** bit 2 under row 7787 (V 12044 to V 12020); bit 6 at y 7950 (V 12072 / 12097) and y 7060 (V 12097 / 12071).
- **False join, bit 7 and the clock:** row 7787 at column 3. The clock pin of buffer 3 7748 comes from the left, bit 7 (V 11936 / 11937) from the right; clear gap in the photo.
- **Clock of columns 2 and 3:** V 11435 / 11436 / 11439 / 11441 (y 5459-8788), inputs of the two-stage buffers column 2 5394, column 2 5812, column 2 7522, column 2 7942, column 3 5602, column 3 7748, column 3 8166, column 3 8326, column 3 8744. Source: 8799 over column 3 -> 8834 over columns 4 and 5 -> V 13589 -> 9741 = output of **NAND3 column 6 9722**.
- **Clock of columns 0 and 1:** V 9878-9881 and V 9883 / 9884 (y 3150-7636), inputs of the two-stage buffers column 0 3124, column 0 3542, column 0 3960, column 1 3088, column 1 4240, column 1 7592. Where it meets the other clock wire is not found; one register by use.
- **NAND3 column 6 9722:** pin 9777 = LOAD (the left row 9811 bends up to it at x 14040); pin 9811 -> right -> V 14750 -> 9916 -> bend at x 15680 -> 10020 over columns 8 and 9 -> V 17393 -> 10368 -> V 19052 -> 10472 -> V 20023 -> 10298 = **inverse output of the ring latch column 13 10222** (row 10298 west of column 12 is another wire, rounded end); pin 9846 = the dot clock. The 1986 has the same NAND3 with LOAD and dot clock.
- **Pixel register closed:** q3 and q6 reach their flip-flops (corrected in place). Outputs: q3 column 4 4906 -> V 12004 / 13699, q6 column 5 6184-6599 -> 6180 -> V 13728.

## LOAD PULSE AND DOT CLOCK, SOLVED: the two ring latches add a whole clock, on both chips (2026-12-24)
- `tools/clkring86.py` (ring and divider from the gates, half clocks), `verilog/ring_taps.v`, `check_ring.py`.
- **The conflict was:** LOAD read as count 5 only, while the dot clock at 7.16 MHz and slower rises only in counts 3 and 7. Nothing would have loaded in 40 columns.
- **The mistake:** which clock wire reaches which contact in the ring's latches. It was judged by the nearest row. **The two contacts are joined CROSSWISE to the neighbouring rows** by a short piece of metal 1: the via sits on one row, the contact on the other.
  - 1987 latch 13 10222: left contact (20635,10443) <- via on row 10472; right contact (20915,10467) <- via on row 10437. 13 9908 is drawn the same, with the two clock wires exchanged.
  - 1986 latch column 2 13370: left contact (22885,13588) <- via on row 13614 = CK; right contact (23163,13612) <- via on row 13581 = NOT CK. The latch before it, column 2 13894, is drawn the same with the wires exchanged (14103, 14138). Sharper photo than the 1987's.
  - The right contact opens the latch when high. So on both chips the first ring latch is open while the crystal clock is high, the second while it is low.
- **The flip-flops were read again from the transistors:** 1986 column 1 14283 (contact (23815,14322) <- via (23800,14418) = CK; contact (23950,14355) = NOT CK) and 1987 13 11154. Same cell, first half open while the clock is high, output changes when it falls. Standing.
- **So the latch pair delays by one whole clock.** Taps after reset, count = crystal/8, /4, /2: t1 high 1.0-6.0, first latch 1.5-6.5, second latch 2.0-7.0, t2 3.0-8.0, t3 4.0-9.0, t4 5.0-10.0. NOT crystal/8 enters the ring cut to three clocks, by the latch L.
- **Load pulse = counts 6 and 7.** At each of the four dot rates exactly one rising edge of the dot clock falls inside each load, in count 7, with LOAD up one clock before. `check_ring.py` shows it for text and graphics in every documented width and depth, on both chips.
- **The ring now locks from all 2048 power-up states** within 16 clocks. That is what a start-up circuit is for.
- **What moves with it:** picture strobe clock 13 (was 12), second byte still clock 1, RAS low 1.0-6.0, CAS 3.0-6.5, row to column at 2.0. The processor's times (E, Q, read slots 5 and 7) come from the divider and do not move. **Two older oddities go away:** the even byte needed an assumed delay on the board, and the latches seemed to do nothing.
- **What does not change:** the comparison between the chips, the slot table, every value a program can see.
- **SOURCE OF V 20307 (1987) = the crystal.** 9704 over column 12 -> V 19311 -> 3560 = output of the input buffer 11 3378 (type 117), input 3385 <- V 18517 <- row about 2215 <- the EXTAL pad's circuit (this last row not followed end to end). The same buffer drives V 18124 -> 9110 = the clock driver of column 9 8894. Both ends of V 20307 are inputs: 3281 of driver 13 3128, 9704 of buffer 12 9580.
- **The LOAD driver 12 10780-10942 (1987) is two stages, no inversion** (one small gate 10910, then three wide ones), as `gime87_load.v` has it.
- **The 1986's text load input is CLOSED too:** see the next section. It is the same ring latch as on the 1987.
- **TRAP for other cells:** a latch's clock sense cannot be told from the nearest row. The register latches keep "strobe low = open", because their strobes are low only during the write.

## ROW OR COLUMN: the switch of the RAM address pins, and the 1986's text load input (both chips, 2026-12-24)
- **1986, text load NAND3 column 6 14061, third input: the ring latch column 2 13894, inverse output, row 13963.** The "two-stage driver column 2 13885-14040" was the top half of that latch. Laid over the other ring latch, column 2 13370, the two agree at 524 px distance (metal 0.84, transistors 0.75); 13963 lies where that one has its inverse output 13442. Row 14031 = processor A0 passes over, as row 13511 does there. **The name A0 for V 23576 and the bank select stand.** Both chips now have the same three inputs: LOAD, dot clock, NOT first ring latch.
- **1986, s1 = NAND2 column 2 14451** (14417, 14487), output 14557, three-finger inverter 14660 -> V 22696 -> the nine selectors.
  - 14417 does not join V 22770 (the read strobe). In metal 2 it bends up at x 22775 over that wire to row 14385 and a via at (22705,14385) -> V 22702 / 22705, unbroken up to (22705,12917) = OR2 3 12810 = "access wanted" (crystal/16 OR u), the same wire that feeds RAS's gate at 13056. Photo.
  - 14487 = V 23321 = true output of the second ring latch, column 2 13370.
- **1987, the same gate: NAND2 13 10874.** 10891 <- V 20415 / 20416 = true output of ring latch 13 9908; 10961 <- V 20249 <- 11379 = output of OR2 11 10804, also the input of RAS's NAND2 12 11364. Output 10926 -> V 21017 -> 10647 = three-finger inverter 13 10630-10766 (10751 out) -> V 20529 -> 12722 -> V 16541 -> jog at y 16905 -> V 16521 (looked at from 16918 to 18750, unbroken) -> S1 of the selectors 30 18676, 31 18886, 30 19130, 31 19340. (The other five followed since, see "BOTH SELECTS OF THE RAM ADDRESS".)
- **So s1 = access wanted AND second ring latch: 1 from 2.0 to 7.0 of the 8 clocks.** Verilog: `gime_colsel` in `gime_ramctl.v`. RAS falls at 1.0, the address changes at 2.0, CAS falls at 3.0. `check_ramboard.py` now proves this order in both halves (two broken copies fail).
- **Which half comes first: s1 = 0, A1-A8 (and A17 on Z8), is the row.** It agrees with the refresh, which steps exactly A1-A8.

## THE 1987 UNDERLINE AND BLINK GATES: the 1986 circuit, gate for gate (2026-12-24)
- `verilog/gime87_textdot.v`, `check_textdot87.py` (five broken copies fail). With this the 1987 text path is read from the screen byte to the colour bits. Pins and routes are in the Verilog comments.
- **Five gates into one:** plain letter 5 8710 (NAND2), letter without blink 5 9652 (NAND3), blinking letter 4 10350 (NAND4, map says t161), underline 4 10176 (NAND4), blinking underline 4 10560 (NAND5) -> NAND5 3 10060 (map: t157 upside down, output +31, inputs +66 to +206) -> 10091 -> V 11985 -> V 11959 -> **hidden step under row 8903** -> V 11992 -> V 11963 -> V 11962 -> 6495 = inverse gate.
- **Attribute bits, by the gates they feed:** 7 (blink) = latch 3 8838, Q 9148, inverse from the inverter 4 10106; 6 (underline) = latch 3 8430, Q 8729.
- **Plain letter output 8763 -> V 12775 -> 9147 PASSES OVER the palette address switch 4 9068** -> V 12356 -> 10161. Three other copies of that cell have no metal at this height. So +79 and +115 are no pins of that cell type.
- **Attributes off** = inverter 5 7976 (7996 -> 8030) -> V 13075 -> 8729, and 5239 over 4 and 3 -> V 11471 -> 5065 -> bend at x 10820 -> 5099 of 1 5050. The stub of latch 2 5080 beside it is another wire, so "V 11271 -> 4785" is not NOT X. V 12045 / V 12928 (attributes on) is named by use.
- **THE 1987 BLINK CLOCK IS THE TIMER:** V 6151 (the timer event, bit 5 of FF92 / FF93) -> 14545 = clock of flip-flop 19 14084 -> inverse 14021 -> V 6207 -> 13917 = clock of 18 13458 -> 13393 -> V 5952 -> 11997 -> V 12351. Both cleared by V 5962. Their data is tied to their own output by a strip inside the cell (x + 130, both copies alike; a ripple stage of the line counter uses an outside loop instead). Rows 13882 (R/W) and 14510 only pass over. So: every second timer expiry, as on the 1986 and as measured by Luc Dion.
- **UNDERLINE DECODER:** NAND3 24 18226 (18278, 18313, 18348 -> 18243 -> V 10992 -> V 10978 -> 12817 -> V 12282) of two NAND6 (24 17970, 24 18364) and one NAND7 (23 17666, output 17964 -> V 10128 -> 18278). 18382 -> 18348 is a short metal-1 piece hidden under V 10530.
  - Followed: 18103 = 18487 = row bit 3 (V 7576); 17825 = its inverse (V 10386); 18417 = 17894 = LPR1 (V 8254); 18173 = NOT LPR1 (V 10412 -> 18068 -> V 9364 -> 17721 -> V 8462 -> 18698 of 21 18642); 18591 = 17720 = row bit 0 (V 9920).
  - By elimination: 17999 = NOT row bit 0; 18034 = 18557, 18069 = 18522 and 18138 = 18452 are LPR2, NOT bit 1, NOT bit 2; 17755, 17790, 17860, 17929 are NOT LPR2, LPR0, bits 1 and 2. 17929 is the inverse of 18138 (inverter 24 19620).
  - A real 1987 underlines the lines 7, 8, 8, 9, 9 for LPR 3 to 7, which is what this decoder gives.
- **CORRECTION to "THE 1987 COLOUR BITS":** 20 18850 and 20 19828 are not row counter flip-flops but gates of the row end decoder (20 19828 = count 11 / 15). The wire 17512 of the lower-half latch has to be read again. **(Done, see "THE HALF OF A BLOCK".)**
- False joins: 10161 (west part and inverter), 10196 (output of 4 10176 west, NOT attribute 7 east), 9270 and 9242 at row 18279.

## THE HALF OF A BLOCK: the latch is the same on both chips, and it depends on FF9C (2026-12-24)
- `verilog/gime_semihalf.v`, `check_semihalf.py` (four broken copies fail; the first version of the check missed one of them, lines-per-row bit 0, and was tightened). One module for both chips, the gates are the same.
- **1987 gates:** code 110 = NOR3 22 18644 (18767 = NOT LPR2, 18732 = NOT LPR1, 18698 = LPR0 -> 18663 -> V 8490 -> 17512 -> V 7461 -> 18873, and V 7491 -> 19851). NOT count 15 = 20 19618 (19642, 19677, 19712, 19746 = row bits 0, 1, 2, 3 -> 19781 -> V 6947 -> 18978 -> V 7580 -> 17547). Set = NAND4 20 18850 (18943 = bit 0, 18908 = bit 2, 18873 = code 110, 18978 = NOT count 15 -> 19012 -> V 7791 -> 17372).
- **What it does:** 0 at count 15, 1 from the first count with bits 0 and 2 set (5), held to the end of the row. With BASIC's FF9C = 15 the lines run 15, 0-4 upper, 5-10 lower: 6 + 6. In every other lines-per-row setting it stays 0.
- **WHAT FOLLOWS (PREDICTION, both chips, not measured):** only count 15 clears it. In the CoCo 1/2 modes every row starts at FF9C. With FF9C = 0 to 10 the count never gets to 15, so the latch stays set: **every line of a block shows its lower half**, blocks with only the upper half lit turn black. Letters are not touched. Test: `hwtest/SG4HALF.BAS`. Not in the published data of Luc Dion or Daniel Spears (looked today; Luc's FF9C photos are text and graphics).
- **MEASURED, the prediction holds (2026-12-24, later the same day):** Luc Dion, gime-measurements 1.5, section 9, real 1986 and 1987, both the same. Lines showing the upper half, then the lower: FF9C = $0F 6 + 6; $00, $01, $03, $07 none + 11, 10, 8, 4; $0B 2 + 2; $0C 1 + 2; $0D 0 + 2; $0E 1 + 0. The latch gives all nine. The photos were taken on November 16 and December 11, before the circuit was read; the rule was written down after. 2, 4, 5, 6, 8, 9 and 10 have not been photographed.
- **Names gained for the underline decoder** (replaces "by elimination"): 17755 = row bit 2 (V 9142 -> 18279 -> V 8406 -> 18559 -> V 7378 -> 18908); 17860 = LPR0 (V 9115 -> 18698); 17790 = row bit 1 (V 9282, step under row 18279, V 9270 -> 18942 -> V 7548). That leaves 17929 = NOT LPR2 and, through the inverter 24 19620, 18138 = LPR2. Still by elimination: 17999, 18034, 18069.

## THE LEFT AND RIGHT OF A BLOCK: the half-character clock is the same on both chips (2026-12-24)
- `verilog/gime_semiside.v`; `check_fetchseq.py` now also runs it clock by clock (three broken copies fail).
- **1987, z = Q (9602) of flip-flop 6 9092.** Data 9182 = V 14416 = NOT h0 = NOT crystal/32. Clock 9147 -> via (14804,9147) -> V 14804 -> 10264 over the OR2 7 10246 -> bend x 15585 -> 10404 over 8 -> V 16288 -> 10787 over 9 -> V 17059 -> 11240 over 10 -> V 18221 -> 10681 = output of NOR2 11 10600 (acid photo: two gates in parallel on the left, two in series on the right).
  - Its inputs: 10612 = V 19577 = the load pulse (10996); 10646 <- V 19050 <- 10751 <- V 20416 <- 9914 = true output of ring latch 13 9908. The 1986 has the same NOR2 with the same two signals.
  - Clear 9392 = V 14014 / V 14015, shared with other cells; its source is not traced, nor is the 1986's. **(1987 SOLVED: the chip's reset, next section.)**
- **Result, 32/40 columns:** from the clock a character lands in the second register, `left` is 1 for 16 crystal clocks and 0 for 16. Nothing is fitted: z is taken in the same pulse that loads the character. This closes "the half-select sense is not provable by the run" and "not checked: that Z's edges line up".
- **64/80 columns (HRES2 on):** left stays 1. **CONFIRMED on both chips** by Luc Dion for FF99 bit 4 in CoCo 1/2 text: "A semigraphics block shows only its left half" (gime-measurements, section 9, CC BY 4.0). The gate was read and the prediction written down before this was noticed.
- **With this the 1987's semigraphics are read from the screen byte to the colour bits.**
- **False join:** row 9147 between columns 6 and 7 (via at x 14804; the stub at x 14910 belongs to column 7).

## FROM THE COLOUR BITS TO THE PALETTE, AND THE CLEAR LINE IS THE CHIP'S RESET (1987, 2026-12-24)
- `verilog/gime87_paladr.v` (parses; no proof, its limits are in the file).
- **Each colour bit shares a switch with the CPU address bit of the same number.** Colour side and CPU side were followed separately, and all four pairs match:

| Bit | Flip-flop | Colour side of the switch | Switch | CPU side |
|---|---|---|---|---|
| 0 | 5 5218 | buffer 5 5726, 5797 -> V 12986 -> 9218 | 4 9068 | A0: 9113 -> V 12267 -> hidden step -> V 12246 -> 12228 -> V 11197 -> 14403 |
| 1 | 0 7940 | 8520 -> V 9704 -> 9463 | 0 9396 | A1 (9568, read before) |
| 2 | 0 8568 | 9148 -> V 9937 -> 9673 | 0 9606 | A2: 9778 -> V 9206 -> bend y 12490 -> V 9462 -> 12782 -> V 11490 -> 14018 |
| 3 | 2 6718 | 7299 -> V 10698 -> 9078 over 1 -> V 9998 -> 9253 | 0 9186 | A3: 9359 -> V 9189 -> jog y 9473 -> V 9144 -> 12097 -> V 12373 -> bend y 13270 -> V 12459 |

- **At x 9200-9490, y 12470-12490 two metal 2 bends lie on top of data bit D7's row 12487:** V 9206 -> V 9462 (A2) and V 9329 -> V 9490 (reset). The tracer joins both with D7.
- **The clears of all four, of the half-character flip-flop 6 9092 and of the line logic are ONE WIRE: THE CHIP'S RESET.** This answers "what drives V 16968 is open again".
  - Reset tree A -> 3354 -> 3320 -> V 10625 -> hidden step at y 6420 -> V 10612 (bit 3: 7019) -> V 10614 -> 8659 over 2 -> V 11409 -> 8554 over 3 -> V 12103 -> V 12100 -> hidden step under row 10196 -> V 12126 -> 11417 over 4 -> V 12993 -> 11452 over 5 -> V 14015 / V 14014 (6 9092: 9392; bit 0: 5517) -> 11451 over 6 -> V 14805 -> 11346 over 7 -> V 15554 -> V 15546 -> V 15531 / V 15530 -> 3876 over 8 -> 3875 over 9 -> V 16969 -> V 16968.
  - It passes over cells only on their clear or reset pins, and no driver sits on it. Bits 1 and 2: V 9327, tree A as listed before.
  - So OR2 9 11258 = reset or test, as it was called by use.
- **FALSE JOIN that hid this: row 11310 between x 16510 and 16620.** The west wire ends at its via (16505,11310); the pin of 9 11258 begins with its own cap. West wire = output of inverter 8 11616 (gate contact on 11660, output 11625) of 27 18294's output (18382 -> V 13848 -> hidden step y 17580 -> V 13860 -> 13774 -> V 13942 -> 12125 -> V 15636) = **high when the CPU address is RAM**. A second inverter, 8 11536, sends the same signal out on 11554. Its loads in columns 10 and 11 are not read; by place the RAM strobes. **(The west wire's loads are read since: "THE EIGHT LATCHES BETWEEN RAM AND PROCESSOR".)**
- **Open:** whether the four clock pins (V 10027 for bits 1 and 2, V 11243 for bit 3, V 12759 for bit 0) are one wire **(SOLVED: yes, the dot clock, next section)**; the clear of the 1986's half-character flip-flop.

## THE COLOUR REGISTERS RUN ON THE DOT CLOCK (1987, 2026-12-24)
- **One wire for all four clock pins** (closes the open point of the section before):
  - V 10027 (bits 1, 2; also the text register) -> 9288 -> V 10760 -> 9567 over 2 -> **one piece of metal 2** at x 11268 with rows 9672 and 9497 and the via of V 11267 -> V 11243 (bit 3).
  - 9497 over 3 and 4 -> V 12749 -> 6739 = V 12759 (bit 0) -> over 5 -> via (13765,6737) -> V 13765 -> V 13761 -> 9846 over 6 -> V 14856 -> hidden step right at y 9461, back left at y 9285 -> **V 14852 = output of driver 11 4798, the dot clock** ("One clock wire", the sync and side border flip-flops).
- So colour, text dots, sync and side border all move on the same edge of the same clock.

## THE EIGHT LATCHES BETWEEN RAM AND PROCESSOR (1987, 2026-12-24)
- `verilog/gime87_ramread.v` (parses; no proof).
- **There are exactly eight type 149 cells, one per bit,** each followed by about 190 px that are not in the cell map: the same driver end as in the text dot cells (enable, then bus 35 px on). Offsets from the 149's start: data +19, clear +123 (chip reset), **enable +333, bus +368**.
- **All eight enables are one wire: "the address is RAM"** = output 11625 of inverter 8 11616 -> V 15404 / V 15400 (7 11222, 8 10980, 7 10664) -> V 15399 -> step at y 9531 -> V 15414 (7 7034) -> V 15410 (7 6474); and 11310 -> V 16510 -> V 16488 / V 16489 (9 4276, 9 3752, 9 3194).
- **Bus side, followed to the known branches of the CPU data wires:**

| Bit | Cell | Route |
|---|---|---|
| D0 | 9 4276 | 4644 -> V 16140 -> V 16167 -> 10578 over 8 -> V 15492 |
| D2 | 7 11222 | 11590 -> V 14656 -> 12453 |
| D3 | 7 6474 | 6843 -> V 14472 -> 9567 over 6 -> V 13676 -> 9917 over 5 -> bend x 13085 -> 10021 over 4 -> V 12213 -> V 12183 -> 11103 over 3 -> V 11395 -> 11277 over 2 -> V 10824 -> 11452 over 1 -> V 9916 -> 11627 -> V 9299 |
| D4 | 9 3194 | 3561 -> V 16374 -> V 16396 -> 11171 over 8 -> V 15372 -> 11416 -> bend x 14888 -> 11487 over 6, 5, 4 -> V 12160 -> 11557 over 3 -> V 11395 -> 11312 -> V 10761 -> 11627 -> V 10086 |
| D5 | 9 3752 | 4120 -> V 16350 -> V 16342 -> V 16370 -> 11136 over 8 -> V 15286 -> 11311 over 7 -> V 14666 (lower piece) -> 11521 over 6 -> bend x 13761 -> 11556 over 5 -> V 12796 -> 11452 over 4 -> V 12326 -> 11522 over 3 -> V 11480 -> 11626 -> V 10818 |
| D6 | 7 7034 | 7402 -> V 14712 -> 9532 over 6 -> V 13534 -> 9881 over 5 -> V 12789 -> 9951 over 4 -> V 12021 -> 10475 -> V 11506 |
| D7 | 8 10980 | 11346 -> V 15706 |

  - Vias looked at in the photo at the doubtful spots; the plain runs are the tracer's.
- **Check from the other side:** the data pin of 7 11222 (11241 = V 14666, upper piece) is the wire called RAMD2 by its pad. RAM bit 2 in, CPU bit 2 out. The other seven data pins are not followed. (RAMD1 since followed from its pad to 7 10664, see "THE 1987 FF9F COUNTER IS COMPLETE".)
- **D1 IS OPEN (SOLVED in the next section; the "broken row" below is wrong).** By elimination 7 10664, whose bus wire is 11032 -> V 14596 -> 11417 over 6 and 5 -> V 13023 -> 11277 -> V 12324 -> 10685 -> V 11480 -> 10580 = the open bus pin of text cell 1 9910. But text cell 0 10090 sits on D1's own branch V 9268, and no joint between the two wires is found.
  - D1's branch goes 10755 over 0 and 1 -> bend x 10823 -> 10823 at the left of cell 2 10266. **Row 10824 at the right of that cell is D2** (-> bend x 11557 -> 10859 over 3 -> V 11990 -> 11313 over 4 -> V 12852 -> 11382 over 5 -> bend x 13791 -> 11556 over 6 -> 11590). As D1 and D2 cannot be one wire, the row must be broken inside 2 10266 (taken from this logic, the photo there is unclear).
  - The piece of row 10754 east of x 11213 is another wire (V 11213).
- **Not settled:** what opens the latches (READ since, next section but one). And the enable has no read/write term: on a write to RAM these drivers and the pins' input side would meet on the inner bus, unless the data port slices are built for that (their transistors are not read). **Read since ("THE DATA PIN SLICE"): they do meet, and it does no harm.**
- **Fits Luc Dion's leftovers:** a latch keeps the last RAM byte. For FF80-FF9F these drivers are off, so what a read there returns is the charge or value left on the inner bus, not a latch: LIKELY, not proved.
- The second inverter, 8 11536 (output 11554 -> V 17478 -> 11484 of 10 11328 and 11031 of the AND2 10 10910), is not followed further. Row 11554 east of x 17560 is another wire.

## D1 AND D2 SORTED OUT; A SEVENTH TEXT CELL, D0 (1987, 2026-12-24)
- **D1 and D2 change places between columns 5 and 6** (x 13740-13800, seen in metal and acid photos):
  - Row 11382 over 5 bends down in metal 2 at x 13790 and goes on as **11417** over 6.
  - Row 11417 over 5 ends in a via at (13748, 11417). Metal 1 runs under the bend to x 13791 and down to the via (13791, 11556), so it goes on as **11556** over 6.
  - The tracer had joined each pair of rows straight across. That false join made the whole conflict.
- **D1** = V 9268 -> 10755 over 0 and 1 -> V 10823 -> 10824 over 2 -> 10859 over 3 -> V 11990 -> 11313 over 4 -> V 12852 -> 11382 -> 11417 -> V 14596 -> 11032 = **RAM latch 7 10664**. On the way: text cell 0 10090, data pin of latch 4 11282.
- **D2** = 12453 -> V 14656 -> 11590 (RAM latch 7 11222) -> 11556 over 6 (data pin of latch 6 11268) -> V 13791 -> 11417 over 5 -> V 13023 -> 11277 over 4 -> V 12324 -> 10685 over 3 -> V 11480 -> 10580 over 2 -> **text cell 1 9910**.
- So all eight RAM latches have their bit by wire, and the row over cell 2 10266 is not broken: D1 runs straight across it.
- **Cell 2 10266 is the seventh text cell, D0.** Sliding the mean driver end of the RAM latches over columns 0-4 (`tools/findtail87.py`) finds the six known cells, and one more, upside down, bus row about 10307 (score 0.67; the six score 0.71-0.89).
  - Bus pin 10301 -> V 11393 -> 10650 over 3 -> V 11962 -> 11173 over 4 -> bend at x 13040 -> 11242 over 5 -> V 13817 = D0. Its enable is on the text dot enable row 10370.
  - Clocks 10719 and 10789 are 418 and 488 from the bus row, exactly as in the other six cells. It has no load switch.
  - Output 10439 -> V 10822 -> 10196 over 1 -> bend at x 10020 -> 10161 = shift input of the D1 cell.
  - **Chain: D0 -> D1 -> D2 -> D3 -> D4 -> D5 -> D6 -> NAND.** D0 is first and has no load input, so it can only supply a constant. Its data input is not read; by its place the empty dot column that follows the glyph.
- **The driver end is the same in the RAM latches and the text cells** (means agree 0.93 metal, 0.92 acid). So the reading made for the text cells holds for both: enable high = the bus carries the stored bit.
- **Data port slices, looked at, NOT read (READ since, "THE DATA PIN SLICE"):** the average of all eight (`tools/port87.py`) shows the pad's wire at row 8688 on one inverter-like gate pair, the only control stub (V 3613) on gates in the right-hand block, and the inner bus on a via at (3465, 8845). The layers in the middle are too dense to join up. Whether the CPU's data and the RAM latches can meet on the inner bus during a write to RAM stays OPEN.

## WHEN THE CPU'S BYTE IS TAKEN: THE STROBE OF THE EIGHT RAM LATCHES (1987, 2026-12-24)
- `verilog/gime87_ramtake.v`, `check_ramtake87.py` (proved; a broken copy fails).
- **Each of the eight latches has its own type 340 buffer right above it,** input about 50 px above the latch: rows 6423, 6983, 10613, 11172 (column 7), 10927 (8), 3142, 3700, 4224 (9). Its two outputs enter the latch at x -36 and x -148 from the column centre, the same places as in latch 4 6476 / buffer 4 6804, where the sense was read: **input low = open**.
- **One wire for all eight:** V 17306 (3142, 3700) -> (17309,3875) -> 4224 over 9 -> V 16193 (jogs at y 5690-5790 and 7880) -> 10927 over 8 -> V 15314 / 15315 -> V 15306 / 15305 -> steps at y 6770 and 6630 -> V 15308 -> 6423. The whole wire looked at in the photo.
  - **NOT a via:** the small ring at (15303,9143), where it crosses T1's row 9147. It is half the size of the real via 100 px to the west: a speck. T1 (3.58 MHz) is not the strobe.
- **Back to the source:** 3875 = output of inverter 10 3790 <- 3805 <- V 18548 <- 3350 = output of the two-stage buffer 11 3192-3362, input 3211 <- V 19258 <- 3630 = inverter 11 3614 (three fingers on one poly piece; a single inverter, first taken for two stages) <- 3734 <- V 19254 <- 6456 = **NAND2 12 6404**. Row 3280 only passes over 11 3192-3362: it is RAM data on its way to latch 9 3194.
  - Input 6422 <- V 20056 <- 6946 = **NOR3 13 6918** of 6982 (V 21053 <- 5062 = NOT crystal/2), 7016 (V 20536 <- 6039 = crystal/16), 7051 (V 20281 <- 6702 = NOT crystal/8).
  - Input 6492 -> V 19254 (another piece, 6502-7458) -> 7470 -> bend x 19470 -> 7505 = **switch 12 7488** (type 150): 7644 = crystal/4 at select 1, 7540 (V 19284 <- 7121) = NOT crystal/4 at select 0; select 7679.
  - In the inverters behind the divider stages (type 328 flipped) +60 is taken as the true output and +26 as the inverse, as in the entries before.
- **Result: open for one crystal clock (35 ns) in every 16: clock 5, or clock 7 when the select is 1.** Same count as the video strobe: video takes its two bytes at clocks 13 and 1 of the next 16 (corrected, was 12). So every 16 clocks (0.56 us) hold three bytes from RAM: two for the picture, one for the processor.
- **No address, no R/W, no E in it:** the latches take whatever is on the RAM pins in every such slot. At 0.89 MHz that is twice in one CPU cycle; the last one before the end of the cycle counts.
- **On a write** the latches also open and see the RAM pins. That does not settle whether their drivers meet the CPU's data on the inner bus. **Read since ("THE DATA PIN SLICE"): they do.**
- **The select** 7679 <- V 19055 / V 19050 (also row 6003 at 12 5916 and row 5759 at 12 5744) <- 8342 over 11 -> metal 2 bend down at x 18392 -> 8482 over 10 -> bend down at x 17475 into a crowded spot near y 8580. **LIKELY the processor's A0**, see the next section. (First guessed to be a memory speed choice: WRONG.) This V 19050 is not the NOT HRES2 wire of the same number.
- The cell beside this one, 12 6200, is the write gate (first guessed to be RAS or CAS: WRONG).

## THE WRITE ENABLES WE0 AND WE1 (1987, 2026-12-24)
- `verilog/gime87_we.v`, `check_we87.py` (proved).
- **12 6200-6365 is an AND-OR-INVERT, not a driver:** output 6283 = NOT((6213 AND 6248) OR 6317 OR 6352), from the gate contacts in the acid photo. High = write.
  - 6317 = V 19229 = the R/W pin, high = read. So a read can never write.
  - 6352 <- V 20511 <- 6842 = NAND2 13 6790 of 6807 (V 20967 / 20966 = NOT crystal/16) and 6876 (V 20225 <- 7575 <- V 19241 <- 9843; called u). So writes happen only while crystal/16 = 0, the half that also holds the processor's read slot.
  - 6213 = s: V 19514, V 20245 -> same-layer bend at y 9774 (photo) -> V 20274 <- 11414 = output of NAND2 12 11364. Its input 11379 = V 19156 = output 10925 of OR2 11 10804 (inputs crystal/16 = V 19078, and V 18163). The other input, near 11449, is not followed. s also goes to 3770 = buffer 11 3760 -> 3909 -> V 18269 -> 3351 -> V 17536: a widely used wire (tracer route only).
  - 6248 = t <- V 19424 <- 7226 = output of NAND3 12 7210. Inputs not followed.
- **The split:** 6283 -> V 19605 -> 5934 -> metal 2 bend x 20330 -> 5899 feeds two NAND2:
  - 12 5814 with NOT select (inverter 12 5744, 5794 -> bend -> 5829): output 5864 -> V 19605 (another piece) -> 4293 = driver 11 4114 -> 4189 -> V 18573 -> 2950 -> V 2424 -> 2815 -> V 2255 -> **pad WE0**.
  - 12 5916 with the select (6003): output 5968 -> V 19368 -> 4014 -> V 18237 -> 3910 = driver 10 3880 -> 4015 -> V 17398 -> via (17392,2883) -> 2887 -> 2892 -> 2904 -> V 2323 -> 3793 -> V 2232 -> **pad WE1**. (Corrected: row 2918 beside it is CAS, see the next section.)
- **So select 0 = bank 0, select 1 = bank 1.** The same select moves the read slot from clock 5 to clock 7. A signal that picks the byte of a 16-bit word is the processor's lowest address bit: **the select is LIKELY A0** (even byte = bank 0 = clock 5, odd byte = bank 1 = clock 7). By use, not by wire: the route to the A0 pad is not closed.
- It fits the video side, whose two bytes also come one after the other (clocks 13 and 1).
- **OPEN:** the wire from the select to A0. (The clocks of the write pulse are read in the next section.)

## RAS, CAS AND THE WHOLE RAM CYCLE (1987, 2026-12-24)
- `verilog/gime87_ramctl.v`, `check_ramctl87.py` (proved over 32 crystal clocks, together with `gime87_we.v`).
- **RAS pad (7462,1190):** both output gates on one wire: V 7500 / V 7699 -> 2339 -> bend x 8743 -> V 8743 -> 2833 -> V 17362 -> 3456 = driver 10 3336 (type 154), input 3351 <- V 18269 <- 3909 = two-stage buffer 11 3760 <- 3770 = **wire s** (the write gate's input 6213).
- **CAS pad (6538,1190):** V 6596 -> 2225 -> V 6795 -> via (6793,2259) -> 2263 -> V 11410 -> 2753 -> V 11603 -> via (11597,2920) -> **2918 to the right** -> V 17433 -> 4224 = driver 10 4100 (type 154), input 4119 <- V 18269 (lower piece, 3955-4108) <- 3945 = two-stage buffer 11 3938 <- 4084 = **wire t** (6248). Types 154 / 156 invert once; the pad inverts once more (one wire on both output gates), so pin = s and pin = t.
  - **Trap:** V 18269 is two wires, vias at 3898 and 3955.
- **CORRECTION to the WE1 route in the section before:** rows 2887 and 2918 between x 11610 and 17430 are TWO wires. WE1 = V 17398 -> via (17392,2883) -> 2887 -> 2892. Row 2918 / 2920 / 2923 is CAS. The result for WE1 stands.
- **u = the processor gets this slot.** V 18163 (one wire through the via at 10890, photo) <- 11344 = output of the two-way switch 10 11328. Select 11519 <- 12456 <- V 20391 = SAM speed bit R1 (known, 36 14314). At 1: 11484 = V 17478 = the address is RAM. At 0: 11380 <- 10926 = AND2 10 10910 of RAM (11031) and **NOT h0** (10960 <- V 17933 <- 9565). So at 1.79 MHz every slot of 16 clocks, at 0.89 MHz every second one. This is where the second inverter 8 11536 goes.
- **s = NAND2 12 11364** of 11379 = OR2(crystal/16, u) and 11449 <- V 20475 = first ring tap 13 11572. RAS low: 1.0 to 6.0 of each 8 clocks (corrected, was "clocks 1 to 4").
- **t = two gates feeding each other:** NAND3 12 7210 (output 7226; 7261 <- via (20000,7155) <- 7156 = the other gate; 7296 <- V 19971 -> 8733 -> V 19997 -> 9251 -> V 19970 -> 10193 = latch 13 10222, the first tap again; 7331 <- V 20396 / 20397) and NAND2 13 7070 (output 7156; 7121 = t; 7191 <- V 20140 <- 7051 <- V 19367 / 19371 <- 9774).
  - 9774 = OAI21 11 9720 = NOT(9739 AND (9808 OR 9843)): 9739 -> via (19480,9735) -> V 19489 = ring tap 13 9380, one clock after the first; 9808 crystal/16; 9843 u. So CAS falls two clocks after RAS and rises half a clock after it. CAS low: 3.0 to 6.5 (corrected, was "clocks 2 to 4").
  - V 20396 / 20397 = the divider stages' own reset, by its loads (4922, 5864, 6562 at column 13). Its source: OR2 9 11258, reset or TEST (see "WHAT RESET CLEARS ON THE 1987").
  - Row 7156 right of column 12 (gate) and left of it (crystal/4) are two wires.
- **The cycle** (n = crystal clocks 0 to 15, crystal/16 = 0 first):

| Half | Who | RAS low | CAS low | Write enable low | GIME takes data |
|---|---|---|---|---|---|
| 0-7 | processor, only if the address is RAM and the slot is its own | 1.0-6.0 | 3.0-6.5 | 1.0-6.5 on a write, WE0 or WE1 | 5 or 7 |
| 8-15 | picture, always | 9.0-14.0 | 11.0-14.5 | never | 13 and 17 (= 1 of the next) |

- (Table corrected 2026-12-24, see "LOAD PULSE AND DOT CLOCK, SOLVED"; times are the moments of the edges.) The write enable falls with RAS, two clocks before CAS. The term s AND t in the write gate holds it to the end of CAS, half a clock after RAS.
- Clock numbers are whole crystal clocks from the ring's taps; gate, driver and pad delays are not in them. (WITHDRAWN: "L1 is open in the first half of the clock". It opens in the second half.)
- **OPEN:** the picture's half runs RAS even where no byte is fetched (no fetch term in the gate): LIKELY this is the refresh. (How data taken at 5, 7 and 17, after CAS has gone high, is held on the pins: by a 74LS374 on the board, see "THE BOARD HOLDS THE BYTE".) The wire from the bank select to A0. (The 1986's RAS and CAS: READ, see the next section.)

## THE 1986'S RAM CYCLE: THE SAME GATES (2026-12-24)
- `verilog/gime_ramctl.v`, `check_ramctl86.py` (proved equal to the 1987's gates for every input). So RAS, CAS and the write enables have the clock table of the section before, at the drivers' inputs.
- **RAS = NAND2 2 13056** (13056 <- V 22702 <- 12917 = OR2 3 12810 of N1 and u; 13129 = first ring tap V 23204), output 13091 -> V 23752 -> 11765 = input of the strong driver 1 11620, output 11624 -> V 24200 -> 10193, then toward column 0.
- **CAS = two gates feeding each other:** NAND3 2 12743 (12743 <- V 21914, reset by use; 12777 <- V 23237 <- 13650 = the ring latch; 12813 <- 12952), output 12847; NAND2 2 12917 (12917 = CAS; 12988 <- 13756), output 12952. 13756 = OAI21 2 13719 (13719 = V 23750 = second ring tap; 13789 = N1; 13823 = u). CAS -> V 23728 -> 10262 = input of a strong driver of the same kind, column 1.
- **Write gate = AND-OR-INVERT 3 12600:** 12600 RAS, 12635 CAS, 12707 <- V 24166 = the R/W pin (known), 12739 = NAND2 3 12947 (u, NOT N1). Output 12670 -> V 23667 -> two NAND2 in column 1: 11484 (select 11484 <- V 23576) -> V 23758 -> 11169, and 11836 (NOT select 11904 = inverter 11974 <- 12011 <- V 23576) -> V 24127 -> 11415. By the 1987 the first is WE1, the second WE0.
- **u = switch 4 14204**, output 14205 -> V 21520 / 21530: select 14375; at 1 14345 = V 20939; at 0 14237 = AND2 5 15109 of 15215 (V 20939 again) and 15145 = NOT crystal/32 (V 24682 <- inverter 0 11906). Same pin offsets as the 1987's switch 10 11328.
- N1 on 13789 and 12499: V 22672 <- 16158 <- V 23714, the N1 wire of the earlier section. 12847 joins it by the via at (22679, 12848) (photo).
- **Two of the three control wires are followed since, see the next section:** bank select = processor A0, "address is RAM" = the decoder. (Their "ends in column 7" were a misreading: rows 16744, 14271 and 13363 cross that column.)
- **The speed select and the four routes to the pins are followed since:** section "THE 1986'S SPEED WIRE, AND THE FOUR RAM PINS". The route 14445 -> V 19099 -> 14550 -> V 18515 -> ... -> V 14569 given here before was WRONG: that is the clock of FF99.

## THE 1986'S RAM DECODER, AND WHAT CHOOSES THE BANK (2026-12-24)
- `verilog/gime_ramsel.v`, `check_ramsel86.py`: proved equal to the 1987's decoder and to the documented map, for every address, MMU page and mode.
- **Bank select = processor A0:** V 23576 -> 14033 -> V 21851 -> 14168 -> 14131 -> 14271, crosses column 7 -> 14269 -> V 17131 -> 15383 = V 17123, known as A0. So even addresses are written with one enable, odd ones with the other. On the 1987 the same place was only LIKELY A0.
- **"Address is RAM":** V 20939 is TWO wires: 14331-15774 = output of the inverter column 4 15774, 15809-16647 = its input (gap seen). The input is NOT RAM -> 16640 -> V 19715 -> 16744 over 6 and 7 -> 16880 over 8 -> 17055 over 9 -> V 14444 -> **17189 = NOR2 column 10** (17224, 17260). Other loads: inverter column 4 16085; 17294 -> 17290 -> 17454 = input of NAND3 column 13 17383, whose output 17488 goes to the data pin gates (V 10291): the chip answers a read from RAM, same place as on the 1987.
- **Seven terms, in two groups,** each 0 for "RAM":

| Gate | Inputs | Means |
|---|---|---|
| NAND2 10 17086 | 17086 <- V 14594 <- inverter 9 17855 (mapped A18, 17925), N | A18 = 0 |
| NAND2 9 16598 | 16598 <- step at x 14665 <- 16562 <- V 14381 <- inverter 9 17017 (17087 <- V 15012 <- 20820 <- V 13772 <- 20960 <- V 12607 <- 21204 = V 8927, mapped A17), N | A17 = 0 |
| NAND2 11 17187 | 17187 <- V 12529 <- inverter 11 16943 (16873, mapped A16), N | A16 = 0 |
| NAND2 18 20762 | T, 20832 <- V 5288 <- inverter 17 20622 (20694 = V 6203, mapped A15) | last 64K, A15 = 0 |
| NAND4 18 21005 | T, top, 21112 = V 5682 = NOT TY, 21146 = V 5352 = FF90 D3 | constant RAM at FE00-FEFF |
| NAND3 18 20865 | T, top, 20973 = V 5442 = TY | all-RAM mode, FExx |
| NAND3 18 21181 | T, NOT top (V 5413), 21287 = TY | all-RAM mode, below FE00 |

- N = V 14253 / 12029 -> 16941 -> 16161 = V 7279 = 0 in page FF. T = V 4574 = inverter 18 21634 of NAND4 17 21531 (21531 = V 7279; 21567, 21602, 21636 = A16-A18, followed by metal since, see "TWELFTH BLOCK").
- First group -> NAND3 10 16945, out 17052 -> 17224. Second -> NAND4 18 20588 -> V 5560 -> 19474 over 17 -> 19193 over 16 -> 19197 over 15 -> V 8448 -> 18431 over 14 -> 18084 over 13 -> 18408 over 12 -> V 12759 lower piece -> 18305 over 11 -> V 13819 -> 17260.
- TY's cells (column 15 19383 / 19688) are now read on both sides: true output 19755 -> V 7471, inverse 19439 -> V 7950.
- **Differs from the 1987 only here:** the last two terms use top / NOT top; the 1987 has FExx and a wire that is likely reset. Same result.
- **Traps:** V 12759 is two wires, vias at 18270 (FF93 enable) and 18305 one track apart. V 14633 likewise at 16597 / 16633. In both a photo shows bare chip between the vias.

## THE 1986'S SPEED WIRE, AND THE FOUR RAM PINS (2026-12-24)
- **Speed select = SAM bit R1, followed end to end:** 14359 = output of OAI21 column 11 14324 -> V 13559 / over column 10 as 14361 -> over 9 -> 14366 / 14364 -> over 8 -> 14373 -> metal 2 bend at x 17573 -> 14408 -> metal 2 bend at x 17604 -> 14443 -> over 7 -> 14446 -> over 6 -> 14445 -> bend x 19845 -> 14375 over 5 = select of switch 4 14204. No flip-flop between: the one in column 10 14255 is only passed.
- **Sense:** that OAI21 is the set side (14323 <- V 12676 from the clear side; 14393 <- decoder 1001; 14430 <- strobe V 12265). A write to FFD9 makes it 1 = 1.79 MHz.
- **What I had wrong:** V 19099 is metal inside latch 36, not a joint. 14550 -> V 18515 -> 13362 -> V 17256 -> 14617 (latch 49's clock pin) -> V 16545 -> 15482 -> V 14569 -> 13313 -> V 13562 -> V 13452 is **the clock of FF99**, driven by the clock buffer column 10 13244-13313 from V 13693 (the write gate 13642). So FF99's clock is now traced to its write gate.
- **The photo seams on V 14569 (y 14000 and 13700)** are settled with single frames (7,142 / 7,199 / 7,256, anchored positions): the gaps between tracks match one to one, first track right of the wide gap in all three.
- **Traps:** row 13313 holds two wires, vias at 14570 and 14605. x 17573 / 17604 at y 14373-14443: metal 2 bends that the tracer took for vias to V 17573 and V 17604 (V 17604 is NOT R7, unrelated).
- **RAS and CAS to the pins:** 1 11620 (in 11765, out 11624) and 1 10119 (in 10262, out 10121) have pins 141 apart, like the 1987's two-stage buffer 11 3760 (139): LIKELY the same cell, no inversion. Then one strong driver each in column 0 (inverts), then the pad's own output pair (inverts):

| Signal | Driver in -> out, column 0 | Route | Pad |
|---|---|---|---|
| CAS | 9950 -> 9845 | V 25050 upper -> 10615 -> V 25230 -> 9320 -> V 25465 -> 7460 and 7660 | 21 CAS |
| RAS | 10193 -> 10090 | V 25110 -> 10655 -> V 25325 -> 9410 -> V 25585 -> 8290 and 8495 | 22 RAS |
| E | 10405 -> 10300 | V 25085 -> 10582 -> V 25205 -> 9295 -> V 25440 -> 6620 and 6820 | 20 E |
| Q | 10655 (V 25050 lower) -> 10545 | V 25180 -> 9270 -> V 25415, not looked at above y 6500 | 19 Q, by order |

- **WE1:** gate 11520 -> driver 1 (in 11169, out 11065) -> 11099 -> V 22390 -> 10991 -> V 21741 -> 11130 -> V 20686 -> 11022 -> V 19394 -> 11267 -> V 18340 -> 11090 over 7 -> V 17399 -> 10530 over 8 -> 10528 -> V 15495 -> 3123 -> 3088 -> x 13540 -> 2370 -> x 14030 -> 2087 -> 2152 -> 2228 -> 2235 -> **pad 15**. Select 1, so A0 = 1.
- **WE0:** gate 11870 -> driver 1 (in 11415, out 11310) -> 11272 over 2 -> 11237 -> V 21768 -> 11268 -> V 19758 -> 11162 -> V 18809 -> 10986 over 7 -> 10984 -> V 17051 -> 10496 over 8 -> V 16463 -> bend 8500 -> V 16236 -> 3090 -> x 15035 -> 2111 -> 2179 -> 2262 -> **pad 16**. Select 0, so A0 = 0.
- The two were followed from both ends and meet. The WE1 / WE0 names no longer rest on the 1987.
- The crossings over columns 6, 7 and 8 pair up row by row on both sides; not looked at inside the cells.

## THE 1986'S DATA PINS: WHEN IT ANSWERS, AND WHEN IT TAKES A BYTE (2026-12-24)
`verilog/gime_cpurd.v`, `check_cpurd86.py`: proved equal to the 1987 for every address, setting and clock; three broken copies fail.
- **17488 = NAND3 13 17383** of 17454 = NOT RAM, 17421 <- V 9807 <- 15425, 17383 <- V 10074 <- 18186 <- V 7288 <- 15393.
  - **15425 = NAND4 column 14 = NOT FF80-FFBF:** 15459 = V 8454 = 15596 = 15595 (row runs on through the cell) = FFxx; 15493 = V 8781 = NOT page FE; 15531 = V 8611 = 15039 = V 7445 = A7; 15564 = V 8901 = NOT A6. V 8901's driver is strong inverter 15 16330-16400 (input 16400 = V 7925 = A6): row 16260 bends down on metal 2 at x 8332 to 16330, missed by the tracer.
  - **15393 = NAND5 column 16 = NOT FFC0-FFDF:** 15358 FFxx, 15320 NOT page FE, 15285 A7, 15252 = V 7925 = A6, 15216 = V 7546 = NOT A5 (strong inverter 16 13715 -> 13786, input V 6579 = A5).
  - So the 1986 also drives the pins on every read of RAM and of FF80-FFDF, plus always with FF91 bits 1 and 2.
- **The eight latches between RAM and processor** are the eight that had no ordinary output: D0-D7 = 31, 32, 27, 15, 40, 18, 17, 24. RAM bit and CPU wire agree in all eight:

  | bit | bus row | way to the known CPU wire |
  |---|---|---|
  | D0 | 19745 | V 19315 -> 9905 -> bend at x 18628 -> V 18631 |
  | D1 | 19853 | V 19435 -> 10775 -> V 18256 |
  | D2 | 17794 | V 19466 -> 9656 -> V 18528 |
  | D3 | 16503 | V 20613 -> 9553 -> V 19481 -> 9486 -> V 18561 |
  | D4 | 18106 | V 18297 -> 12068 -> V 18311 |
  | D5 | 18878 | V 20872 -> 15039 -> V 19531 -> 13712 |
  | D6 | 18460 | V 20803 -> 14690 -> V 19783 -> 12873 -> V 18557 -> 10882 |
  | D7 | 15808 | V 19843 -> 14584 |

  - Enable (+333) of all eight = V 20738 = inverter 4 16050 of NOT RAM. No read/write term, as on the 1987.
- **Their clock:** one buffer, column 5 16221-16361 (input 16257, C 16290 -> V 20451 / V 19840, inverse 16326 -> V 20901 / V 19806) <- V 20278 <- 15563 = two-stage buffer 4 (input 15427) <- 15428 over column 3 <- V 22770 <- 14347 = strong inverter 2 14246 <- V 23358 = NAND2 1 13824.
  - 13793 <- V 23637 <- 13935 = **NOR4 1 13907**: 13969 = NOT F2 (V 23720 and V 24465, one wire), 14037 = NOT T (V 24250), 14004 and 14074 = N1 on both (metal 2 bend at x 24300). The 1987 has a NOR3 of the same three.
  - 13856 = **switch 3**: 13997 = F1 at 1 (V 23692 <- 12709), 13891 = NOT F1 at 0, select 14031 = **V 23576 = processor A0**, the bank select.
  - **So the byte is taken at crystal clock 5 for even addresses, 7 for odd,** the 1987's numbers. The 1987's unnamed select sits in the same place, more support for A0 there.
- V 22770 above 14334 and V 22770 at 12675-13891 (NOT F1) are two wires on one track.
- **CORRECTION, published before: "top page" is page FE alone.** The NAND beside the FFxx detector has eight inputs; NOT A8 had been missed. With seven, the two gates above could never fire (FFxx AND NOT FFxx). The mapper is therefore bypassed by FF90 D3 for FE00-FEFF only. Page FF is never RAM, so no program can tell from memory.
- **OPEN:** clear pins of these latches on the 1986. (The stretch from 3996 to the port, and how the byte is still on the pins after CAS has gone high: next section.)

## THE BOARD HOLDS THE BYTE; THE RAM DATA PINS ARE INPUTS ONLY; DATA PIN ENABLE CLOSED (1986, 2026-12-24)
- **Enable, last stretch:** 3996 = input of the two-stage buffer column 10 3852-3996 (upside down, no inversion), output 3852 -> passes over column 9 -> step at x 15410 -> 3820 -> V 16235 -> 3675 = the row with a stub into all eight slices. **High = drive the processor's data pins.**
- **RAMD0-RAMD7 have no output transistors** (acid photo, all eight): the same surroundings as the inputs A9 and RESET. CPUD7 and CAS, for comparison, have banks of wide transistors on both sides. `maps/pads86.txt` said bidir; corrected. The 1987's pads were not looked at for this.
- **The board fits** (Ty Sopko's redrawn schematic, colorcomputerarchive.com): the processor writes to RAM through two 74LS244 (U10 enabled by WE0, U11 by WE1), so the GIME never drives RAM data.
- **Between RAM and RAMD:** U12 74LS244, enabled while CAS is low, passes the WE0 bank. U13 74LS374, clocked when CAS rises and enabled (through U15A, 7404) while CAS is high, holds the WE1 bank. **So one CAS delivers two bytes one after the other: the even one while CAS is low, the odd one from its rise until the next CAS.**
- **This explains the strobes:** picture bytes at clocks 13 (CAS low 11.0-14.5) and 17 (CAS high); processor even 5, odd 7. It is independent support for select = A0 and for WE0 = even.
- **Proof with the board in the loop:** `verilog/board_ram.v`, `check_ramboard.py`, using the 1986's RAM control and strobe gates. The picture's two bytes and the processor's odd byte are right even with no delay. **CORRECTED: the even byte at clock 5 is taken while CAS is still low** (it rises at 6.5), so no delay has to be assumed: the check now passes with the pins 0, 17 or 35 ns behind the chip, and must fail at 52 ns. The older text needed a delay of about 35 ns; that came from the wrong ring time. The picture's clocks 13 and 17 are not from gates in this check.
- **At 0.89 MHz** the slot without a processor access opens the latches too. CAS stays high then, so the 374 still shows the picture's last odd byte. The processor must have read before that, so E has to fall between its own slot's strobe and the next one, 16 clocks later. **Confirmed on the 1987 in the next section: E falls at clock 10.**
- **Data port slices:** averaged over all eight (1986: x 16440 + 378 k, y 3080-3720; matches 0.84-0.97), transistors clear, metal dense. **Read since, see "THE DATA PIN SLICE".**

## WHERE E AND Q FALL IN THE CRYSTAL COUNT (1987, 2026-12-24)
- `verilog/gime87_eq.v`, `check_eq87.py` (proved; four broken copies fail).
- **Two flip-flops, one switch, four NOR2:**
  - Q = 8 9236. Data = switch 9 9572: crystal/16 (V 17059 = V 19078) when fast, h0 = crystal/32 (9635) when slow. Clock = NOR2 9 9338 of NOT crystal/4 and 9390. 9390 = metal 2 bend at x 17095 = 9460 = NOR2 9 9442 of NOT fast (V 16566 <- 9845) and crystal/8 (V 17424 = V 17230). So clocked by crystal/4, when fast only while crystal/8 = 1.
  - E = 9 10630. Data = Q. Clock = NOR2 9 10422 of NOT crystal/4 and 10472 = V 17260 = NOR2 10 9992 of fast (V 17174) and NOT crystal/8. So clocked by crystal/4, when slow only while crystal/8 = 0.
  - fast = 9 9914: SAM R1 (V 17331) taken over when h0 rises.
- **Wires:** NOT crystal/4: V 17144 -> V 17178 -> V 17154 -> 6912 -> V 18236 -> 5271 -> V 19284 -> 7121 (tracer). NOT crystal/8: 10019 -> V 18138 -> 10402 -> V 19518 -> 9739 over the tap 12 9718 -> V 20266 -> (20279,7051) -> V 20281 -> 6702; both ends of the last piece seen in the photo.
- **Edge read from the transistors** (9 9914, type 40): the output of the clock inverter (contacts at y 10350 and 10403) goes up the left side to the gate contact at y 10278, which with the data gate at 10300 pulls down the first latch (narrow strip = N, as before). So the first latch follows while the clock is low: **data taken on the rising edge.** The other edge would drop E at clock 4, before the byte is taken at 5 or 7.
| Speed | Period | Q high | E high |
|---|---|---|---|
| 1.79 MHz | 16 | 14 to 6 | 2 to 10 |
| 0.89 MHz | 32 | 18 to 2 | 26 to 10 |

- (Numbers = the crystal clock at which the edge comes; delays of the pads not included.) Both speeds: half the period high, Q a quarter ahead, **E always falls at clock 10 of the processor's half**, 3 to 5 clocks (105 to 175 ns) after the byte is taken.
- **The leftover byte at 0.89 MHz never matters:** the latches take it at 21 or 23, after E has fallen at 10. This was predicted in the section before.
- **Changing speed is safe:** proved for any sequence of speed changes at the rise of E: every other cycle still ends with its own RAM byte in the latches, and no E level is shorter than 8 clocks. A change gives one E level of 24 clocks (0.84 us) in the cases simulated.
- (Explained since, see "THE PALETTE MARK ON THE RULER".) Not explained by it: Daniel Spears' 0.89 MHz palette mark, about 2 dots longer than expected; the quarter there is 8 clocks = 4 dots, as assumed before.
- The same circuit on the 1986: READ, next section.

## E AND Q ON THE 1986: THE SAME CIRCUIT (2026-12-24)
- `verilog/gime_eq.v`, `check_eq86.py`: equal to the 1987 for any speed bit at any time (proved; three broken copies fail). So the table and the proofs of the section before hold for both chips: E falls at clock 10 at both speeds.
- **From the pads inwards:** E driver input 10403 <- V 24685 <- 11138 = two-stage buffer in column 0, input 11279 -> V 25095. Q driver input 10648 <- V 25066 <- 10961 = the same buffer, input 11102 <- V 24590. The buffer does not invert, driver and pad invert once each: pin = flip-flop.
- **E = flip-flop 0 12012:** output 12082 (V 25095), data 12502 = V 24590 = Q, clear 12292, clock 12537 = bend x 25100 = 12641 = NOR2 of 12714 (NOT F1, V 24347, 14392) and 12676 = V 24379 -> 14636 over column 1 -> V 23719 -> 14731 = NOR2 of 14765 (fast) and 14802 (NOT T).
- **Q = flip-flop 2 11728:** output 11799 (V 24590), data 12220 = V 22807 = 12358, clear 12005, clock 12252 = V 23210 = 12602 = NOR2 of 12675 (NOT F1, V 23427) and 12638 = V 23700 = 12079 = NOR2 of 12114 (NOT fast, V 23387) and 12150 (T, V 24621).
- **Switch 2 12358** (type 150 upside down): select 12533 = fast; 12499 = N1 = crystal/16; 12392 = V 24562 = h0 = crystal/32.
- **fast = flip-flop 3 13125:** output 13196, inverse 13125, clear 13401, data 13614 <- V 21886 <- 14386 = the speed wire (SAM R1), clock 13651 = h0. Its clock end looks like the 1987's in the acid photo (strip from contact 13680 up to the gate contact 13558): rising edge.
- **NOT T on 14802:** 14803 -> V 23606 -> via (23600,14037) -> 14037 = pin of NOR4 1 13907 -> V 24250. The via beside it, (23565,14037), belongs to the A0 wire V 23576; two wires end to end (photo).
- **Also there:** NOR2 0 12817 of 12747 (Q) and 12782 (E): NOT(E OR Q), the start of the palette select, as on the 1987.
- The E wire goes on west from 10750: next section.

## WHEN THE 1986 TAKES A REGISTER WRITE: WHILE E IS HIGH AND R/W IS LOW (2026-12-24)
`verilog/gime_regsel.v` (now with inputs E and R/W instead of three unnamed wires, new `gime_irqsel`), `check_regsel.py`. Four new broken copies fail (each page without NOT A4, clocks without NOT E, SAM without E).

- **The three unnamed wires:**

  | Wire | Is | Driver |
  |---|---|---|
  | V 8492, third input of every write clock's NOR3 | **NOT E** | strong inverter column 12, output 11631, input 11737 |
  | V 6523 | **NOT R/W** (high = write) | inverter column 17, input 12805, output 12769 |
  | V 5220 = V 6102 = V 7382 | **NOT A4**, not timing | inverter column 17 12340-12400, input 12356 = A4 (V 5195 / V 6656), output 12392, bends down at x 6104 |

- **So** a register latch is open while E is high (clock 2 to 10 at 1.79 MHz, 26 to 10 at 0.89) and closes when E falls at clock 10. The SAM bits also change only while E is high. The 1987 does the same.
- **CORRECTIONS:** the page gates at FF20 and FFA0 cover 16 addresses each, not 32. FF32 / FF33 do not reach the FF22 copy, and the palette page does not switch the mapper to its register side. Both chips are alike here.
- **How the mistake nearly got worse:** the tracer has E and NOT A4 as ONE net. They meet only in "V 8206", x 8206 inside the NAND8 column 15 13823: that is the gate's own output strap (its contacts alternate with the supply contacts in the acid photo), not a wire. The twin NAND8 15 14987 settles it: A4 on two inputs (15106, 15177) where this one has V 7382 on two (13883, 13990).
- **E's route west:** 10750 over column 1 -> 10746 -> V 21890 -> 10849 -> V 20915 -> 11687 -> 11756 -> V 18838 -> 11860 over column 7 -> V 16992 -> 12483 -> V 16492 -> 12657 over column 9 -> V 14454 -> 12896 over column 10 -> 12894 -> V 13458 -> 11881 over column 11 -> V 12685 -> **11737** -> V 11239 -> V 11226 / 11224 -> 17142 (column 13 17140, an input) -> V 9900 -> 17381 -> V 8746 -> **14131 and 15212 = inputs of the two SAM NAND8s**. The crossings of columns 10 and 11 pair up row by row, dark inside the cells.
- **NOT E's route:** 11631 -> via (11052,11633) -> V 11047, tapped by the NOR3s in column 13 (13235, 13797, 15602); 13235 -> V 9820 -> 11110 over 14 -> V 8492 -> 11138 over 15 -> V 7616 -> 11208 over 16 -> 11416 / 11555. East: V 12710 -> 12999 over 11 -> V 13356 -> 13698, 13838 (column 10).
- **R/W's route:** row 10340 / 10342 at column 13 (= V 11065, the R/W wire already named at latch 102) -> V 9640 -> V 9621 -> 20807 over 14 -> 20805 -> 20802 over 15 -> V 7308 -> 21150 over 16 -> 21149 -> V 6242 -> V 6256. The crossings of 14 and 15 are dark inside.
- **Loads of R/W on V 6256:** 12805 (the inverter above) and **the two read numbers: NAND5 column 17 11797 (number 2) and 12041 (number 3), inputs 11974 and 12218.** So FF92 / FF93 are read when R/W is high; nothing else is needed to tell reads from writes. Also 21288 and 21357 in column 17, not read.
- **Trap:** row 13698 ends at a rounded cap (x 14205); the tracer's "V 14230 -> 12827" beside it is another wire (input of the inverter column 9 12795).
- **Not read:** the page gates of the read selects (column 17 10896, 11106).

## THE DATA PIN SLICE: WHEN THE CHIP DOES NOT DRIVE THE PIN, THE PIN DRIVES THE CHIP (BOTH CHIPS, 2026-12-24)
Verilog `gime_cpuport.v`, proof `check_cpuport.py`. Read from the average of all eight slices (`tools/port87.py`; 1986 the same way). Coordinates: 1987, first slice (x 2990-3650, y 8630-9030); the pad is on the left.
- **One control wire S** (V 3613, via (3614, 8802), poly contact (3548, 8830)). High = drive the pin, known from its gates.
- **Output half, right-hand blocks** (x 3345-3430 and 3485-3555): NAND2 8740 + 8771 / 8760 (S, NOT D); NAND2 8866 + 8897 / 8888 (D, S); inverter 8803 / 8832 makes NOT D; inverters 8708 and 8928 / 8950 follow the two NANDs. D is the via (3465, 8845). An ordinary three-state output.
- **The poly of S goes on to the left** at (3320, 8897), to two more gates: 8878, one of two P transistors in line, and the inverter 8940, whose output reaches the contact (3135, 8893) = gate 8846, one of two N transistors in line.
- **Input half, left-hand blocks:** pad -> inverter 8688 (wide N, narrow P) -> inverter 8757 -> inverter 8792 -> gates 8825 (N) and 8858 (P) of that in-line stage, which drives D. Four inversions = true.
- **So the input driver is on exactly when S is low.** Which side is P: the wide blocks. If they were N, the two output gates would be NORs and S would drive the pin when LOW, against the gates that make S.
- **1986: the same cell, turned by 90 degrees.** S from (235, 3685) -> contact (198, 3623) -> poly 3645 -> x 140 -> output gate 128 -> (100, 3395) -> gate 85 (inverter, N part at y 3190) and the in-line stage's gate 150. Local x, pitch 378.
- **Not joined one by one:** the last stages before the big pad transistors, and which of the two pad wires pulls high **(both READ since, "THE LAST STAGES OF THE DATA PINS")**. In crowded places the metal was matched by position; the transistors and the poly are clear.
- **THE COLLISION IS REAL.** On a write to RAM S is low, so the processor's byte drives D0-D7, and the RAM latches drive them too (their enable is "address is RAM", without R/W). Both drivers are on for as long as the address and R/W stay like that.
- **It does no harm to the data (proved for this model):** it happens only for RAM addresses, never in FF00-FFFF, so no register is loaded then, and the processor's byte goes to RAM through the board's 74LS244s, not through the GIME. How much current it costs, or whether the latch happens to hold the same byte, is not read.
- **EMPTY REGISTERS: WHERE LUC DION'S $1B COMES FROM (LIKELY).** On a read of an address the chip answers for but has nothing in, S is high, so the pin does not drive D, and nothing else does. The eight wires keep the byte of the cycle before. A 6809 read with an extended or direct address has a dead cycle just before the data, with FFFF on the address bus. FFFF is ROM, outside the chip, and its byte there is **$1B** (reset address 8C1B, checked in the ROM). Luc measured $1B on 1987 machines (gime-measurements, section 7; M26 log).
- **PREDICTION, CONFIRMED by Luc Dion on a 1987 (126):** with `LDB ,X` the cycle before the data reads the next byte of the program (from the 6809's documented cycles, from memory). BASIC's PEEK is `E6 84 7E B4 F3` in ROM at B752, so **`PRINT PEEK(&HFF80)` should give 126 ($7E) on a 1987.**
- **Bits 7-6 of FFA0-FFAF on a 1987:** Daniel Spears reads 00 on one machine and argues that floating bits would give 10 (from the operand $A8). With the dead cycle in between, the leftover is $1B, whose top bits are also 00. So that test does not tell a zero from a leftover. `LDB ,X` followed by an instruction whose first byte has its top two bits set (for example `STB >addr`, $F7) would.
- **(Closed, see "HARDWARE: LEFTOVER.BAS ON BOTH CHIPS": nothing has to pull them low.)** Was open: the 1986 reads $00 there (Luc), with the same pin circuit. Something on that chip must pull the wires low. Not found. (Searched in the next section: the palette and the MMU registers are not the cause, and D0, D1, D3 have no unknown driver.)

## READ AND WRITE GATES OF THE PALETTE AND THE MMU REGISTERS (1986, 2026-12-24); WHAT PULLS THE EMPTY REGISTERS TO 0: NOT FOUND
**(A 1986 has since given 126, not 0: see "HARDWARE: `PRINT PEEK(&HFF80)` GIVES 126 ON A 1986". There may be nothing to find.)**
Verilog `gime_arrayrw.v`, proof `check_arrayrw.py`.

| | Select AND E | Read | Write |
|---|---|---|---|
| Palette, FFB0-FFBF | NAND2 column 12: 11388 = E (V 11239, the wire of row 11737), 11460 = V 12073 = palette select; out 11425 -> V 12720 | NOR2 column 11: 9262 = V 12720, 9298 = NOT R/W; out 9334 -> OR2 with E2 | NOR2 column 11: 8671 = V 12720, 8635 = R/W; out 8600 |
| MMU, FFA0-FFAF | NAND2 column 9: 12654 = E (12896 over 10 <- V 13458 <- 11881 over 11 <- V 12685), 12723 = V 14869 = MMU select; out 12691 -> V 14968 | NOR2 column 9: 10072 = V 14968, 10035 = NOT R/W (V 14973); out 10000 | NOR2 column 9: 10175 = V 14968, 10210 = V 14357 = R/W; out 10138 |

- **MMU read wire to the array:** 10003 over column 9 to x 15556-16406 -> V 16402 -> 9760 over 8 -> V 17301 -> 9343 over 7 -> V 18379 -> 9101 over 6 -> V 19550 -> 8785 -> V 19342, the innermost of the bundle beside the right array -> row 4680, its control buffer. The write wires were not followed to the arrays; their job is by the gates.
- **CORRECTION, 9298 is NOT R/W, not the wire that leads to column 16 about 13219.** V 12106 is two wires, broken between the vias at y 9297 and 9330: the lower part is data bit D7 (9329, 9471), the upper part is NOT R/W: inverter column 12 (in 8631 = R/W, out 8596) -> V 12106 -> 9297 -> V 13867 -> 8566 over column 10 -> V 14973.
- **So both memories take part only while E is high,** and both the read drivers and the writes stop when E falls. (The palette's ADDRESS switches without E, see "THE 1986 PALETTE SELECT"; that is the mark on the screen.)
- **Read driver per column:** at the top of each array column (y 3780-4200) there is a driver on the data wire, with two control rows 3785 and 3815 (the control and its inverse).
- **Why the 1986 returns $00 from empty registers (Luc Dion) is STILL OPEN.** Looked for: anything besides known cells on D0-D7. Method: every row of each data wire that touches a cell column (`busbits86.py` nets), minus the known latches, RAM latches, flags and arrays.
  - For D0, D1 and D3 nothing is left that is not a known register latch (the five rows in column 16 are the latches of `latches16.json`), an interrupt flag, or a gate input. No repeated pull-down cell, no unknown driver.
  - **D4 cleared too (same day, later):** 16574 (column 15) and 16491 (column 10) = interrupt flags; 9563 only passes over column 16 (-> V 6662 -> columns 17 and 16, 9006 / 8972: LIKELY the way to latch 120, not followed to the pin); the rows 15683, 16683, 16858, 17048, 17730, 18046, 14714, 16316 are the flags' clear wire, joined to D4 by the tracer. **So all four bits known to read 0 (0, 1, 3, 4) have no unknown driver and no pull-down cell.**
  - D2, D5, D6, D7 (these are 0 in $1B anyway): D2 15445 and 16983 turn on vias just left of column 8, D6 17264 passes over it. The rest not cleared row by row.
  - **The text dot drivers (E1) are only three:** the wire V 16038 / V 16046 ends on 9795, 10703, 11366 (drivers of D0, D1, D5) and on the OR2 input 12169. No other load found. The 1987 has seven.
  - **What is left is not a separate cell:** something inside the port slice or the arrays' column drivers, or an effect of charge on the long D wires (they run through both arrays). The gates alone do not give the 0.
  - The arrays are out: their gates above are closed for empty registers.
  - Luc's test value on the 1987 was $1B, so $00 on the 1986 proves a 0 on bits 0, 1, 3 and 4 only.
  - Not excluded either: a different cycle before the read in Luc's program.

## HARDWARE: `PRINT PEEK(&HFF80)` GIVES 126 ON A 1986 (2026-12-24, tested by Leep)
- **The leftover-byte reading holds on this 1986:** 126 = $7E is the byte after `LDB ,X` in BASIC's PEEK, as predicted from the pin circuit. The prediction was made for the 1987; for the 1986 a 0 was expected from Luc Dion's list. **That expectation was wrong for this machine.** The die was right: no pull-down was found, because LIKELY there is none.
- **So "empty registers read $00 on a 1986" is not general.** Do not use it as a rule in an emulator.
- **Why Luc's 1986 gave $00 is open.** One difference: before PEEK's read the last byte came from RAM, through the chip's own latches. With an extended address (LDA $FF80) the last byte comes from the ROM through the data pins (the dead cycle at FFFF, $1B). Which instruction Luc's program uses is not known here.
- **CoCoSDC:** nothing on it should answer at FF80, and it would not explain a $7E. **Repeated on the same machine without the CoCoSDC: 126 again.**
- **Next test:** `hwtest/LEFTOVER.BAS` does both kinds of read. Predicted from the gates, both chips: PEEK 126, LDA 27 ($1B). A 0 for LDA on a 1986 would repeat Luc's result and point at the way in from the pins.
- One machine, with and without the CoCoSDC. (Luc Dion has since run LEFTOVER.BAS on both chips: next section. The 0 is the LDA kind of read.)

## HARDWARE: LEFTOVER.BAS ON BOTH CHIPS (Luc Dion, reported 2026-12-24)
| Chip | In the slot | PEEK | LDA |
|---|---|---|---|
| 1986 | nothing | 126 | 0 |
| 1986 | CoCoSDC in a Multi-Pak | 126 | 0 |
| 1986 | CoCoSDC straight in the slot | 126 | 8 |
| 1987 | each of the three | 126 | 27 |

- **1987: both predictions confirmed** (126 and 27). **1986: PEEK confirmed, LDA was predicted 27 and gives 0. WRONG for the 1986.**
- **Luc's old $00 is explained:** it was the LDA kind of read. Luc withdraws it as a rule. So a 0 is not a value the chip supplies, and no pull-down needs to be found.
- **Why the two reads differ, LIKELY, from the pin circuit** (`gime_cpuport.v`): it depends on who supplied the byte before.
  - PEEK: that byte comes from RAM through the chip. S is high in both cycles, so the inner wires are never connected to the pins and hold $7E by themselves.
  - LDA: that byte comes from the ROM, outside the chip, in the cycle at FFFF. S is low, so the inner wires follow the pins until the new address turns S high. The ROM lets go of the board's data wires at about the same time. If those wires fade before S turns, the faded levels are what stays inside.
  - The cartridge fits this: plugged in straight it hangs on the same data wires and changes what survives ($08 = one bit of $1B). Behind a Multi-Pak it does not.
  - NOT KNOWN: why the 1987 keeps all of $1B. Its S may turn sooner, or its board may hold the wires longer. The pin cell is the same on both; the delays are not read. One machine of each.
- **For an emulator:** the byte of the cycle before, on both chips. On a 1986, if that byte came from outside the GIME (ROM, cartridge, PIA), 0 is closer to this machine, but not dependable.

## 1986: A5-A8 OF THE VIDEO ADDRESS ARE READ, AND THEY SHOW THE MEMORY REFRESH (2026-12-24)
`verilog/gime_refresh.v`, `check_refresh.v/.py` (proved; four broken copies fail). Closes "NOT READ: A5-A8" and the question whether the 1986 does what the 1987 does: it does.
- **Four two-way switches (type 150)** stand between the adder and the RAM address selectors:

| Bit | Switch | Select | Input 1 (visible) = sum | Input 0 (blanking) = line counter |
|---|---|---|---|---|
| A5 | column 16, 13497 (out) - 13682, upside down | 13682 | 13638, LEFT side -> 13648 -> V 6737 -> NAND4 column 19 3240 (WRONG cell: it is column 17 3767-3908 -> 3910 -> V 6757, see "THE CARRY CHAIN") | 13533 -> 13500 -> V 8747 -> 13363 -> V 11409 -> 13308 -> corner x 13520 -> 13279 -> 13212 -> 14162 = V 19662 = **b1** |
| A6 | column 11, 13941-14116 | 13941 -> V 13289 -> 14671 | 13976 -> V 12676 -> NAND4 column 11 13660 | 14081 -> x 13556 -> 13592 -> V 14804 -> 13455 -> V 15561 -> 14199 -> V 19817 = **b2** |
| A7 | column 12, 14671-14846 | 14671 | 14706 -> V 12056 / 12071 -> NAND4 column 12 11946 | 14812 -> 14009 -> x 13851 -> 13349 -> V 14964 -> 13073 -> V 15504 -> 14300 -> 13885 = V 19879 = **b3** |
| A8 | column 12, 15614-15788 | 15614 | 15648 -> V 12032 -> NOR2 column 12 15404 | 15753 -> 15651 -> V 13169 -> 15582 -> 15271 -> V 16238 -> 15033 -> V 17071 -> 14233 -> V 18768 -> 11790 = V 19846 = **b0** |

- **The select is one wire, V 6517 = the horizontal blanking latch** (column 17 18110), directly, with no flip-flop between as on the 1987: 17063 over column 15 -> V 9151 -> 15913 -> 15706 -> V 11137 -> 15604 and 14660.
- **What it means: refresh.** A1-A8 is the row address of the RAM chips. In blanking the FF9F counter supplies A1-A4 and the scan line supplies A5-A8. 16 counts x 16 lines = all 256 rows, each once, in 16 lines = about 1 ms. Blanking lasts 20 counts of the 114, so 16 fit. The order b1, b2, b3, b0 does not matter for that.
- **A3's row start is held at 0 in blanking:** AND2 column 17 15597 (V 6517), 15667 (<- V 5423 <- 13432 <- V 4753, the A3 flip-flop) -> 15702 = V 5297. For A4 the same: READ since, column 11 14936. The refresh works without it too; proved both ways.
- **Adder operands:** counter bits: A5 V 5504 (column 18 3241, 3417, 3697); A6 Q 7745 -> corner x 5340 -> 7886 -> V 10904; A7 Q 7988 -> 8482 -> V 7400 -> 9811 -> V 9980. Row starts: A5 V 4335 -> 3834; A6 V 4494 -> 9945 -> V 7689 -> 11348 -> V 11139; A7 V 4787 -> 13084 -> 12940 -> V 9904 / 9916; A8 12320 -> 12591 -> V 9160 -> V 10239.
- **A7's full adder:** NAND3 column 13 11530 (11425, 11460, 11496), NOT carry V 10950, NANDs 11563, 12264, 12404 -> NAND4. **A8 is a half adder:** AND2 column 13 15288, NOR2 15322; its carry V 11437 -> 17254 is A9's operand, so the chain joins the part read before. Carry into A6 = V 11412 / 11425, from A5's place at the top of columns 18 and 19.
- A5's gates and the carry A7 -> A8: READ since, see "THE CARRY CHAIN". The counter's clock during blanking: READ since, next section.
- **False joins found:** V 8903 (a CPU data wire) and the A5 switch at (7220, 13638); reset row 14417 and V 11137 (which starts at 14670); V 11595 joins A8's output 15788 to the stub 15858; V 10758 and row 14590. The timer flag's gate column 12 15486 looks like part of A8's adder and is not.
- **Q of upside-down counter flip-flops:** counted from the other end: A6 7745, A7 7988.

## 1986: THE CLOCK OF THE FF9F COUNTER IS READ, AND IN BLANKING IT ALWAYS TAKES THE FASTEST RATE (2026-12-24)
`gime_xclk` in `verilog/gime_refresh.v`, `check_xclk.v/.py` (proved; four broken copies fail). This closes the refresh: the 16 steps in blanking are now read, not expected.
- **Route back from the counter** (all crossings and bends seen on the photo): column 18 17307 -> x 5210 -> 17063 -> x 6213 -> 16961 -> V 7837 -> 16854 over column 15 (the horizontal border flag's flip-flop 16680-17204, no pin there) -> V 8451 -> 17240 over column 14 -> V 10231 -> 16823 over column 13 -> V 11624 -> 16695 over column 12 -> bend x 12757 -> 16666 over column 11 -> V 13194 -> 16735 over column 10 -> V 14598 -> 16808 over column 9 -> V 16266 -> 16358 over column 8 -> V 17010 -> 16464 -> bend x 17180 -> 16499 -> V 17748 -> 16221 over column 7 -> bend x 18858 -> 16258 over column 6 -> V 19526 -> 16396 over column 5 -> V 20268 -> 16714 over column 4 -> V 21435 -> 16644 = output of a three-finger inverter, column 3 (input 16543, right side) -> bend x 22375 -> 16614 = **output of a four-way selector (type 56), column 2 16297-16681.**
- **Selector pins:** S1 16297, S2 16681. Data: +35 16332 = V 23228 = NOT CK/128; +105 16403 = V 22612 = CK/64; +140 16437 = V 22643 = CK/32; +175 16473 = V 23257 <- buffer 16158-16228 <- N1 = CK/16.
- **Selects:** two AND2 (type 260) in column 3. 21219 (-> V 22426 -> 16298) = 21254 AND 21324; 21358 (-> V 22397 -> 16681) = 21394 AND 21464. 21324 = Q and 21464 = P, the row length code of `gime_vsel.v`. **21254 = 21394 = one wire, V 21812 -> 15492 over columns 5 and 6 -> 15489 -> V 17632 -> 15105 -> 15059 -> 14671 = V 6517, visible.**
- **Check that was not put in:** with these pins each row length gets exactly its fetch rate: 16, 32, 64, 128 clocks per step for 128, 64, 32, 16 bytes. One step = one fetch slot = two bytes.
- **In blanking both selects are 0, so the counter runs at CK/16 in every mode:** 20 steps in the 20 blank counts, and 16 are needed. Without the two AND gates only 128-byte rows would get enough steps, so the gates have no other use than the refresh.
- **Traps:** V 8451 / 8442 is broken between 17247 and 17283 (lower part = x5). V 13194 broken between 16735 and 16771, V 14598 between 16703 and 16737.

## 1987: A6 AND A8 IN BLANKING ARE READ. THE SAME REFRESH AS THE 1986 (2026-12-24)
In blanking the 1987's video address switches take A5 = b1, A6 = b2, A7 = b3, A8 = b0 of the scan-line counter: the same four bits on the same four address lines as the 1986. A5 and A7 were read before; A6 and A8 replace the older routes, which held a false join each.
- **A6:** 19114 -> V 13149 -> 16566 over column 26 -> metal-2 bend up at x 12462 -> 16427 over column 25 -> metal-2 bend up at x 11530 -> **16357** over column 24 -> V 10411 -> 17441 over column 23 -> metal-2 bend at x 9389 -> 17476 over column 22 -> V 8662 -> 16533 over column 21 -> V 7591 -> 15907 over columns 20 and 19 -> V 5938 -> **15559 = Q of column 18 15552, b2.**
  - FALSE JOIN before: V 12468 / 12433 -> 14577. The wire does not go up to the inverter column 26 14520, so the flip-flop column 28 14470 (row counter bit 2) has nothing to do with the refresh.
  - So row 16357 is b2 by tracing, not only by elimination, and the NAND4 column 24 16232 = 14 stands.
- **A8:** 17891 -> V 15918 -> 17963 -> V 15677 -> under row 18310 the lower metal jogs right to x 15710 -> under the metal-2 step of row 18380 it jogs back left to x 15677 -> V 15687 -> 19637 over column 29 -> V 15093 -> 17753 over columns 28 and 27 -> V 13780 -> 16776 over column 27 -> V 13030 -> 16706 over column 26 -> V 12141 -> 17127 over column 25 -> metal-2 bend at x 11530 -> 17090 over column 24 -> metal-2 bend at x 10070 -> 17161 over column 23 -> V 9141 -> 17407 over column 22 -> V 8342 -> lower-metal jog at y 17617 -> V 8370 -> 17722 over column 21 -> V 7524 -> 17093 over column 20 -> V 6882 -> 15942 over column 19 -> V 6075 -> 16501 over column 18 -> V 5315 -> 16675 over column 17 -> V 4698 -> **16501 = Q of column 16 15986 (upside down, inverse 16571), b0.**
  - FALSE JOIN before: the via (15715, 18415) starts another wire. A8's wire goes round it, hidden under two rows.
- The counter's clock in blanking and the polarity of the switches: READ since, next section.

## 1987: THE CLOCK OF THE FF9F COUNTER IS READ. FORCED TO CK/16 IN BLANKING, AS ON THE 1986 (2026-12-24)
Same circuit as `gime_xclk` in `verilog/gime_refresh.v`, pin for pin. With the entry above, the refresh is now read on both chips.
- **Four-way selector (type 56), column 11 11118-11534.** S1 11135, S2 11519, output 11449. Data: +35 11170 = V 18248 = NOT h2 = NOT CK/128; +105 11239 = V 18480 = h1 = CK/64; +140 11275 = V 19213 = h0 = CK/32; +175 11309 = V 18510 = two-stage buffer 11 10700 (out 10786, in 10716) <- V 19078 <- 9948 = CK/16. The 1986 has the same four on the same pins.
- **Selects:** two AND2 (type 260). S1 <- V 19130 <- 11065 = column 11 10944 (10960, 11030). S2 <- bend x 18575 <- 11554 = column 10 11536 (11589, 11657). **Shared input: 11030 = V 17932 = 11589 -> V 17054 = signal E, the visible line,** the very wire that switches the address bits (it was listed as a load of E long ago).
- **Q** (to S1) = 10960 = V 18578 (9435-10949) = output of NAND3 column 11 9304. Input 9355 = V 18453 = output of 11 8432 (text, HRES2, NOT CRES0), a term only Q has on the 1986. **P** (to S2) = 11657 -> bend x 18302 -> 11589 over column 11 -> V 20100 -> V 20075 -> 8447 = output of NAND2 column 13 8408. Input 8482 = output of 13 8500 (text, NOT HRES2, NOT CRES0), a term only P has. The other inputs (9320, 9390; 8412 <- 13 7930) are not followed to their gates.
- **Output:** 11449 -> V 19157 -> 11554 -> three-finger inverter 11 11536 -> 11658 -> V 18571 -> through the supply bus -> 12776 -> V 12030 -> hidden step under row 17196 -> V 12048 -> hidden step left under row 17475 -> V 12018 -> 18732 -> **two-phase clock driver column 25 18606 (type 105, the type that drives the crystal divider, 13 3128)** -> 18661 and 18870.
- **ALL STAGES SHARE THE CLOCK: the 1987's FF9F counter is synchronous.** The two phases go to +384 and +454 of the counter cell. Looked up at six of the seven stages (25 18941, 25 20095, 24 20199, 23 18452, 23 20164, 24 18802): the same two wires (V 11261 / 10383 and V 11141 / 10035). The pins are 70 apart, like the clock pins of the divider stages. So the link from the -2 end of one stage to +104 of the next, called ripple before, is a carry. (The inside of the cell is read since: they are the clock pins, see the next section.) The 1986 counter ripples.
- **Switch polarity:** E = 1 in the visible line, the sum enters at +35, and select 1 picks +35 on type 150. So E = 0 passes the line counter.
- Load wire: READ since, see "THE 1987 FF9F COUNTER IS COMPLETE". The seventh stage (23 19292)'s clock pins are not followed.

## THE 1987 COUNTER CELL AND TIMER ARE READ (2026-12-24)
`verilog/gime87_timer.v`, `check_timer87.py` (proved, three broken copies fail, ten cases measured by Luc Dion on a 1987 agree).

**The cell** (795 px, 35 copies, mean picture of all of them; seventh FF9F stage found = column 23 19292 flipped). Narrow strip = N, as everywhere. From the cell start:

| Pin | Use |
|---|---|
| +104 | carry in |
| -2 | carry out = carry in AND Q (NAND2, inverter) |
| +174 | select: 1 = data, 0 = Q XOR carry |
| +279 | data |
| +384, +454 | the two clock phases. First latch open while +384 = 1; data taken when +454 rises |
| +589 | clear, active low |
| +728, +763 | inverse of Q, Q |

- Half adder (NAND2, OAI21, inverter), an inverting switchable driver for the data against a pass switch for the sum, then two latches. **So a load needs a clock edge, and a chain of these cells is a synchronous counter.** That +384 / +454 are clock pins no longer rests on where the wire comes from. It agrees with the earlier reading "the step is taken when E rises" (+454 = the step, buffered).
- Not read: how the clear acts inside the second latch (the lower metal between +560 and +660), and a second input (contact +490) of the NAND2 in the first latch's feedback. Q going to the XOR is by function: with the inverse the cell could not hold its value.

**The group of 12 in columns 14-17 is the timer.** It was placed by the number 12 only. Now:
- **Data** (+279 <- inverse outputs of the latches): bit 2 14 13788, 3 16 14208, 4 15 17700, 5 15 18712, 6 16 17980, 7 18 14068, 9 16 15152, 11 16 14686, followed wire by wire. 8 (18 14384) and 10 (16 15570): the rows meet the latch pins (14616, 15805), not seen end to end. 0 and 1 by order.
- **Carry:** 14 14160 -> 15 13357 -> 15 15101 -> 15 15973 -> 14 17093 -> 14 17965 -> 14 16149 -> 17 14962 -> 17 14091 -> 15 14229 -> 14 15277 -> 15 16847, the same order as the data bits. Links 6-7, 7-8 and 8-9 go through short jogs taken from the tracer. Bit 0's carry in (14862 -> V 2889 -> 17027) ends on the tie 14 16952; that it is tied to 1 is by use.
- **Load = OR2 16 17698:** output 17724 = V 3512 (columns 14, 15) and V 4806 (column 17); inputs 17759 = carry out of bit 11 (V 4050) and 17794 -> V 4728 -> 18910 -> V 5317 = 18665 = **the FF94 write signal** (NOR2 18 18572).
- **Event = flip-flop 17 18152:** data 18247 <- V 4816 = the same carry out; clock 18211; output 18666 = V 5261 -> V 6151 (interrupt, text blink, known).
- **So at 0 the event flips on the very edge that reloads: period N + 1.** The 1986 registers the zero first and lets the load act by itself for one more clock, N + 2. Both known figures now have their cause.

**The clock.** Two-phase driver 16 17302-17650 (one large cell, the map has 365 + 105 there): input 17445 = V 4485 = also the event's clock; outputs 17312 (inverted) and 17650. V 4485 -> 18213 -> bend x 5440 -> 18246 over 18, 19, 20 -> V 7408 -> 18140 over 21 -> bend x 8645 -> 18175 over 22, 23 -> V 10062 -> 19010 over 24 -> V 11023 -> 18139 = **output of the switch 25 17954** (type 162).
- Input at select 1: 17998 = HSYNC (V 11991, known). Input at select 0: 18103 -> V 11425 -> 19849 over 24 -> 19885 over 23 -> 19920 over 22 -> V 8604 -> 19816 over 21, 20 -> V 6871 -> 20166 = crystal / 8 (known at the step x 6220).
- Select 17964 <- V 11288 <- 18941 <- V 10327 <- 18766 <- V 9300 <- 18837 = **NOR2 22 18782** of 18906 = V 9474 = FF91 D5 (latch 23 17350) and 18872 = V 8284 -> 18384 -> V 7555 -> 18664 = **the FF94 write signal again**.
- **So while FF94 is written the timer runs on crystal / 8, whatever D5 says.** Needed: the load waits for a clock, and a line is far longer than a write.
- FALSE JOIN: row 18213 at column 16. The left piece is the pin of latch 16 17980 and ends in a cap at x 4435.

**What this explains (measured by Luc Dion, gime-measurements section 1, before this was read):**
- "Write 0 to a running timer, 0.89 MHz: flag at once" on the 1987 (the 1986 waits for the next HS). At 0.89 MHz a write lasts two fast clocks: the first loads 0, the second finds it.
- "1.79 MHz: at once if written 0 to 8 cycles after HS, otherwise at the next HS". The write lasts only one fast clock. When it ends the clock goes back to HSYNC, and if that is high there is one more rising edge. The sync of the 1987 is 9 cycles wide.
- "Pending reload is cancelled": there is none, a write loads directly.
- With N > 0 that extra edge must not count, or a restart during sync would run out one line early. Measured, M5_V0.6_1987 Z001-Z012 (+0 to +11 cycles): no shift. So the edge still finds the load on. This order of two falling signals can't be read from the photos.

## THE 1987 FF9F COUNTER IS COMPLETE: LOADED AT THE PICTURE START (2026-12-24)
`verilog/gime87_xcount.v`, `check_xcount87.py` (proved, four broken copies fail). Seven copies of the counter cell above.

| Bit | Latch (true output) | Way | Cell (data pin) |
|---|---|---|---|
| 0 | 21 20692 (21002) | V 9328 -> 20652 over 23 -> V 10009 -> 20478 | 24 20199 |
| 1 | 25 17596 | V 11933 | 25 20095 (20374) |
| 2 | 25 18294 (18592) | V 11991 | 25 18941 (19220) |
| 3 | 21 19656 (19676) | V 8519 -> 19431 over 22 -> V 9242 | 23 18452 (18731) |
| 4 | 24 19700 (19705) | row bends at x 10413 -> 19744 -> V 9983 -> 19814 | 23 19292 flipped (19808) |
| 5 | 21 20180 (20479) | V 8436 -> 20094 -> V 9130 | 23 20164 (20443) |
| 6 | 23 18084 (18382) | V 10126 | 24 18802 (19081) |

- **Carry** in the same order. 4 -> 5 is a short vertical at x 9475 (20093 -> 20268, photo). Carry in of bit 0: 24 20303 -> V 11117 -> row 20129 = tie cell 24 20096 (type 313). The same row runs on over 23 and 22 and serves other cells. That it is tied to 1 is by use.
- **Load = all seven select pins (+174) on one net:** 18626, 19115, 19913, 20269, 20338, 20373 and 18975, by V 9892/9894/9923 and V 11480. Hidden metal 1 jog under row 19115.
- **Its way back:** V 9892 -> 17617 -> V 9915 -> under 16987 -> V 9890 -> under 15342 -> V 9917 -> 15100 -> V 9890 -> under 14647 -> V 9905 through the supply bus -> 12520 -> V 12822 -> 10480 -> V 12840 -> 8938 = **two-stage buffer 5 8918-9052** (input 9043) -> V 13495 -> 6985 -> V 13525 -> 6564 over 6 -> V 14658 -> 6459 over 7 -> V 15445 -> **4818 = output of flip-flop 8 4818** = picture start (gates 9 6546 at 27, 9 6856 at 19, NAND2 8 6824), one stage late. The next stage 8 3664 takes the same wire.
- **When.** Step clock: 18732 is the input of driver 25 18606; its inverted output 18661 -> V 11261 / 10383 (+384), its true output 18870 -> 18836 / V 11368 -> V 11141 / 10035 (+454); the 18871 row also runs on to V 10033. PARTLY BY THE TRACER: the ends 18661 -> V 11261 and 18871 -> V 11141 are not seen joint by joint; the pairing follows the driver's two outputs. So the counter steps when row 18732 rises, i.e. when a count begins.
- The start flip-flop's clock: 5167 or 5028; the tracer gives candidates, and the inverter 10 5114 on the strobe (5165) makes the clock of the neighbour 9 4696 (4748, 5272, 4120 of 8 3664 are one net). Which edge is not read. The strobe is low for the second or third quarter of a count, so the flip-flop changes at the end of the 1st, 2nd or 3rd quarter. **The proof holds for all three.**
- **Result:** the load is on for one count's time, across the beginning of count 20 (wide) or 28 (narrow). In every mode, also with the slowest clock of 8 counts, exactly one step falls in it, because both numbers leave 4 when divided by 8 and CK/128 changes there. So FF9F is taken once per line, at the picture start, as on the 1986.
- **Traps:** cells87.csv has 5 8918 and 5 8986 as two cells; they are one buffer. Row 8973 only passes over it (RAMD1). The ring at (13528,6950) is a surface mark, smaller than a via.
- **RAMD1 from its pad:** (19040,1190) -> V 20592 -> pin buffer 13 3728 -> 3909 -> V 20026 -> under 7330 -> V 19996 -> 8691 -> V 19344 -> 9285 -> V 18394 -> 9984 -> V 17424 -> 10264 -> V 16453 -> 10612 -> 10683 = data of RAM read latch 7 10664 (D1, as named) -> V 14525 -> 8658 -> V 13676 -> 8973 -> 9007 -> V 12916 -> V 12904 = d1 screen byte latches 4 8606, 4 8188 (as named).

## 1986: THE CARRY CHAIN OF THE VIDEO ADDRESS IS READ FROM A3 TO A8; A5'S ADDER PIN BY PIN (2026-12-24)
Closes "not read" for A5, the carry into A3, A3 -> A4, A4 -> A5 and A7 -> A8. The equations in `verilog/gime_vsum.v` and `gime_refresh.v` were right; only the labels change.
- **A5 = one full adder in columns 18 and 17, y 3100-3910** (photo and transistors). x = counter bit 4 = V 5504 (18 3241, 3417, 3697; 17 3210). y = row start = V 4343 (18 3171, 3765; 17 3171, 3279). z = carry in = V 5448 (18 3102, 3346; 17 3139, 3454).

| Gate | Output | To |
|---|---|---|
| NAND2 zy, 18 3102-3171 | 3138 | V 5240 -> 3626 |
| NAND2 zx, 18 3346-3417 | 3382 | V 4804 -> 3556 |
| NAND2 xy, 18 3697-3765 | 3730 | V 5210 -> 3591 and 3662 (tied) |
| carry gate (type 163), 18 3486-3662 | 3486 = NOT carry | V 5713 -> 17 3384, joins 17 3350 and 18 3313 by a metal 2 bend at x 5720 |
| NAND3 xyz, 17 3102-3210 | 3102 | V 6094 -> 3871 |
| NAND2 x, NOT carry, 18 3241-3313 | 3279 | V 5181 -> 17 3767 |
| NAND2 y, NOT carry, 17 3279-3350 | 3313 | V 6151 -> 3803 |
| NAND2 z, NOT carry, 17 3384-3452 | 3418 | V 6121 -> 3839 |
| NAND4, 17 3767-3908 | 3908 = sum | 3910 -> V 6757 -> V 6737 -> blanking switch 13638 |

  - **CORRECTED:** the sum gate was given as "NAND4 column 19 3240". That row is the output of the A0 pin's input buffer (type 117), V 4221.
  - Row 3520 over both columns only passes.
- **Carry into A3 = 0, a TIE CELL.** z of A3 = V 4780: rows 16015, 16713, 16290 (the LEFT piece only, a pin of column 19's NAND2 16221-16290; the right piece from x 4802 is V 5239) and 16258. Row 16258 of column 18 lies on a supply strip with ONE contact on its left side instead of two, and a via onto the left rail in its place, the mirror image of the tie-high cell of A17. The left strip is the N side here (series stacks without middle contacts), so the rail is ground.
- **A3's other operands:** V 5297 = row start; V 4400 = row 17306 = Q of counter bit 2 (column 19 17238-17885), checked on the photo.
- **A3 -> A4:** NOT carry 16435 -> V 6821 -> 16329 over column 16 -> V 7710 -> 18042 over 15 -> V 8331 -> 17904 over 14 -> V 9928 -> 17279 over 13 -> V 10724 -> 16965 / 16975 over 12 -> V 12698 -> **inverter column 11 16315 -> 16352** -> V 12764 / 12777 -> 9435 -> V 10777 / 10773 / 10758 = x of A4. The crossings of columns 12 to 16 mostly by the tracer.
- **A4 has gates in two places.** Up: NAND2s column 12 9364-9435 (zx), 9469-9539 (zy), column 13 10587-10656 (xy); carry gate column 11 10798-10973, inputs 10798 = 10868 (V 12575 <- 9505), 10833 (<- 10620), 10901 (<- 9399), output 10973. Down: the sum gates in columns 13 and 14, y 18780-19240, as read before.
  - z = V 10023 / 10038 -> 7858 -> bend x 8347 -> 7821 -> V 7828 -> 7680 -> bend x 6381 -> 7503 -> V 5260 -> 7327 -> V 4214 -> 7290 = Q of counter bit 3 (column 19 6823-7386, upside down).
  - y = V 11190 / 11198 / 11213 -> 9539 -> V 12302 / 12292 -> 14952 = **AND2 column 11 14936**; inputs 15059 (<- V 12084 <- 14671 = V 6517, blanking) and 14989 (<- 15148 <- V 9965 <- 14969 <- V 8490 <- 14827 <- bend x 7710 <- 14862 <- V 7580 <- 14273 over column 16 <- V 6735 <- 15003 over column 17 <- V 5214 <- 15281 = Q of the A4 stage, column 18 14806-15367). So A4's row start is held at 0 in blanking like A3's. (CORRECTED 2026-12-24: V 7674 and 11241 are another wire; row 14830 ends at its via at x 7674, and 14827 starts 36 px further on, at the bend. Two wires in one track, seen on the metal photo.)
- **A4 -> A5:** NOT carry V 11365 = 18689 = V 12473 / 12484 = 10973 -> V 12494 -> **inverter column 11 4167 -> 4131** -> bend -> 4055 -> V 10697 -> 4124 -> bend -> 3981 -> V 8418 -> 3594 -> bend -> 3454 = z of A5.
- **A5 -> A6:** NOT carry 3350 -> bend x 6884 -> **inverter column 16 3317 -> 3282** -> V 8364 -> 3632 -> V 11425.
- **A7 -> A8:** NOT carry V 10950 -> 14557 -> **inverter column 12 14566 -> 14602** -> 14590 -> V 10693 -> 15182 and 15357 = the two gates of A8's half adder (the other operand V 10239 on 15253 and 15393).
- **TRAP, A STITCH ERROR (REPAIRED 2026-12-24, see "TWO BANDS OF THE 50x PICTURES"):** in w2s, x 9790 to 11400, y 14316 to 14648 was drawn 58 to 64 px too far right. This made the false join of V 10758 (A4) with row 14590 (A7 -> A8). In coordinates read before the repair, subtract about 62 there.

## 1986: A12 AND A15 TO A18 READ, SO THE VIDEO ADDRESS ADDER IS READ COMPLETELY, A3 TO A18 (2026-12-24)
Closes the "not read" of `verilog/gime_vsum.v`; the equations were right. Each bit is the known half adder: carry out = AND2(Q, carry in), n = NOR2(Q, carry in), sum = NOR2(n, carry out). Pins on the metal photos; the cells of columns 10, 11, 12, 14 and 15 and A15's AND2 (column 17) also on the transistor photo, column 16 not (no picture there).

| Bit | Q | Carry in | AND2: inputs -> carry out | NOR2 n: inputs -> output | Sum NOR2: n, carry -> sum |
|---|---|---|---|---|---|
| A12 | V 9590 (19560 -> V 11587 -> 19655) | V 9643 | column 14: 19058, 19129 -> 19163 = V 8353 | column 14: 18990, 19025 -> 18953 -> V 8385 | column 15: 18674, 18637 -> 18601 -> V 7803 = Z3 |
| A15 | V 10285 -> 19967 -> V 7308 -> 19929 | V 6327 | column 17: 19926, 19996 -> 20031 -> V 6062 -> 19125 -> V 8327 -> 19269 -> 19342 -> V 11484 | column 16: 19892, 19929 -> 19857 -> V 6819 (lower) | column 16: 19160, 19125 -> 19089 -> V 6819 (upper) = Z6 |
| A16 | V 12018 (20713, 20922, 20992) | V 11484 | column 12: 20851, 20922 -> 20957 = V 12042 | column 12: 20991, 21026 -> 21061 -> V 12365 -> 21411 -> V 12435 | column 11: 21485, 21447 -> 21412 -> V 12724 -> 19631 -> V 9646 = Z7 |
| A17 | V 13813 (20400, 20579, 21623) | V 12042 | column 10: 20577, 20646 -> 20541 = V 13712 | column 11: 21622, 21658 -> 21692 -> V 12752 | column 11: 21587, 21553 -> 21516 -> V 12753 (lower) -> 21273 = Z8 low |
| A18 | 21239 -> bend x 14214 -> 21449, 21695 | V 13712 | column 10: 21379, 21449 -> 21484 -> V 14241 -> 21554 | column 10: 21660, 21695 -> 21623 -> V 14274 -> 21518 | column 10: 21518, 21554 -> 21589 -> V 13157 -> 20716 -> V 12753 (upper) -> 21238 = Z8 high |

- The carry of A18 goes only to its own sum. A13's AND2 looked at again: column 15 19930, 20000 -> 20035 = V 7892.
- **CORRECTION:** V 13813 is A17's Q, not its sum, so the Z8 table's "A17: V 13813" names the adder's input. V 13157 is A18's sum.
- **Traps:** row 21623 is two wires: A17's Q ends in a cap at x 13820, A18's n starts at 13863. V 6819 is two wires (break between 19100 and 19148). V 12753 is two wires (21243 / 21267). Row 19266 over column 15 (to x 8300, V 7737) is not the carry 19269 (from x 8327). 20991 left of column 12 at x 11481-11545 is the carry, bending down to 21026; 20991 from x 11638 on is Q.
- A4's row start is followed to its flip-flop as well (see the carry chain section): nothing of the adder is left open.

## 1986: TWO BANDS OF THE 50x PICTURES WERE DRAWN SIDEWAYS; REPAIRED AND TRACED AGAIN (2026-12-24)
- **Check:** `tools/stitchmap86.py NAME` matches 600 x 88 px patches of a stitch with the whole-chip photo and lists the ones out of place (12 s for the six w stitches together). Run on all 14 stitches in use: exactly two bad bands.

| Stitch | Band y | x, true position | Shift to apply to the old drawing |
|---|---|---|---|
| w2s | 14316-14648 | 9726 (from y 14436: 9784) to 11400 | -64 left of 10640, -58 right of it |
| w1s | 13703-14003 | 13258 to 13700; 13700 to 14733 | +12; -44 |

- The six other places of the earlier scan: looked at, one was the w1s band, the others are ordinary changes of wires. Four or five short reports of the new map lie on nearly empty rows, where the match is ambiguous.
- **Repair:** `tools/fixstitch86.py w1s|w2s` moves the bands back (47 px and 58 px at their right ends, 13 px at the left of w1s, come from the 1x photo). Then `trace86d.py` on both and `viascan86.py`. The old files are kept as `*_unfixed*`. The upper and lower edges stay soft: a row at y 14003-14020 in w1s shows a ghost 44 px to the right.
- **What it changed:** 11 contacts inside the bands now join another vertical wire. The tracer follows the carry A7 -> A8 by itself now. The routes in these notes that cross a band were checked again: FF9D's clock, F1 (V 10083 -> V 10859), b3, FF99's row 14392. No conclusion changes.
- **FF9D's clock, wire names corrected:** NOR3 column 10 13783, output 13767 -> V 14314 -> 13942 = input of the **two-stage buffer** (type 314, not an inverter) -> 14009 -> V 14348 -> 15514 -> clock buffer column 10 15422 -> V 13481 / V 13449 = all eight latches.
- **Traps there:** V 14314 is two wires (rings at 13942 and 13976, bare chip between); 13976 only passes over the buffer (it belongs to column 8 19426 -> V 16300 -> 14083). Row 14009 is two wires: b3 ends at its via at x 13854, the buffer's output starts inside column 10.

## 1986: ROM SELECT AND DEVICE SELECT READ TO THE PINS S0-S2, EQUAL TO THE 1987; TEST RESTS HIGH, SO FF91 BITS 1 AND 2 ARE ALWAYS 0 (2026-12-24)
`verilog/gime_romsel.v`, `verilog/gime_devsel.v`; `check_romsel.py`, `check_devsel.py` prove them equal to the 1987's (broken copies fail).

**How it was found.** Listing the largest patches with no name on the chip instead of following known wires. Columns 15 to 18, y 14300 to 21400, was the largest real one. Patches that only looked blank: columns 0-5 y 8000-12000 (vertical counter), columns 9/10 y 3000-5000 (hue gates), column 3 y 17200-21900 (latches, colour gates). `tools/look86.py` now also works for column 16, on the seam of two stitches.

**ROM select.** Inputs matched to the 1987's terms one by one.

| gate | output | inputs |
|---|---|---|
| e: NAND8 column 16 21158 + inverter column 16 21054 | 21430 -> V 7214; V 6695 | 21150 R/W, 21184 V 6540, 21219 V 6140, 21255 V 6351, 21291 NOT FFxx, 21325 A15, 21360 V 7950 = NOT all-RAM, 21395 NOT FFxx |
| h: NAND5 column 17 21330 + inverter column 17 20738 | 21321 -> V 6057 | R/W, A15 to A18 |
| n: NAND6 column 17 21086 + inverter column 18 20525 | 21077 -> V 5622; V 4771 | R/W, A14 to A18 |
| i0: NAND4 column 16 20005 | 20137 -> V 7308 | 19998 NOT mc0, 20033 mc1, 20067 NOT mc3, 20102 e |
| i1: NAND5 column 16 20145 | 20346 -> V 7250 | 20173 NOT mc0, 20207 mc1, 20242 mc3, 20278 NOT FExx, 20312 e |
| i2: NAND5 column 16 20740 | 20906 -> V 7217 | 20733 NOT mc3, 20766 NOT A14, 20802 and 20836 (**READ since: 20802 = FExx, 20836 = NOT mc1**), 20870 e |
| i3: NAND4 column 17 20899 | 20902 -> V 6810 | 20938 e, 20973 NOT A14, 21008 NOT FExx, 21043 NOT mc1 |
| i4: NAND5 column 18 21432 | 21424 -> V 5655 -> 19297 -> V 6090 | 21462 FFxx, 21496 NOT FExx, 21533, 21565, 21600 = A5 to A7 |
| internal: NAND5 column 16 20378 | 20381 -> 20313 -> V 9144 -> 20246 -> V 10100 | 20415 to 20555 |
| x0: NAND6 column 17 20073 | 20065 -> V 6175 | 20100 NOT FFxx, 20135 NOT all-RAM, 20169 NOT mc3, 20206 mc0, 20240 mc1, 20276 h |
| x1: NAND8 column 17 20317 | 20589 -> V 6145 | 20309 mc0, 20344 mc1, 20380 mc3, 20414 NOT all-RAM, 20448 h, 20484 NOT FExx, 20519 NOT FFxx, 20554 h |
| x2: NAND5 column 18 20314 | 20307 -> V 5596 | 20344 n, 20380 NOT mc1, 20414 NOT mc3, 20446 NOT all-RAM, 20484 NOT FFxx |
| x3: NAND6 column 18 20070 | 20063 -> V 5617 | 20098 n, 20134 NOT FFxx, 20170 NOT FExx, 20204 mc3, 20238 NOT all-RAM, 20274 NOT mc1 |
| cartridge: NAND4 column 17 19759 | 19750 -> V 6144 -> 19718 -> V 7604 -> 17413 | x0 to x3 |

- mc3 = V 6752, inverse V 6410; mc1 = V 6640, inverse V 6440; mc0 = V 6475, inverse V 6790. **Which wire is mc1 and which mc0 is by use** (it fits the latches near their ends: 19580 = D1, 18810 = D0), not followed into the latch.
- With E: rom = NAND2 column 13 17151 (17140 E, 17209; output 17175 -> V 9964 -> V 8523). cts = NAND2 column 15 17321 (17343 E, 17413; output 17378 -> V 8580).

**Device select.** A10 to A15 come as FFxx, A9 and lower through NOT FExx.

| gate | output | inputs |
|---|---|---|
| FF40-FF47, D2 = 0: NAND8 column 15 14341 | 14619 -> V 8712 | 14338 NOT D2, 14373 NOT FExx, 14408 FFxx, 14444 NOT A3, 14479 A6, 14513 NOT A4, 14548 NOT A5, 14583 NOT A7 |
| FF48-FF4F, D2 = 0: NAND8 column 15 15401 | 15387 -> V 8712 lower part | 15422 NOT A7, 15456 NOT A5, 15492 NOT A4, 15527 A6, 15562 A3, 15596 FFxx, 15630 NOT FExx, 15666 NOT D2 |
| FF40-FF5F, D2 = 1: NAND6 column 16 14317 | 14520 -> V 7285 | 14302 D2, 14344 FFxx, 14373 NOT FExx, 14406 NOT A5, 14448 A6, 14486 NOT A7 |
| FF50-FF5F, D2 = 0: NAND8 column 16 14769 | 15036 -> V 7381 | 14757 NOT D2, 14790 NOT FExx, 14830 FFxx, 14867 A4, 14896 NOT A7, 14934 NOT A5, 14971 A6, 15000 NOT A7 |
| SCS: NAND2 column 16 15083 + inverter column 15 15296 | V 7480 -> 14792 | the two above |
| PIAs: NAND5 column 15 15925 | 15910 -> V 8426 | 15946 FFxx, 15981 NOT FExx, 16016 NOT A4, 16051 NOT A6, 16086 NOT A7 |
| unused 1: NAND5 column 15 16134 | 16119 -> V 8332 | 16155 NOT FExx, 16191 FFxx, 16228 NOT A7, 16260 NOT A6, 16296 A4 |
| unused 2: NAND5 column 16 13968 | 14134 -> V 7746 | 13959 A5, 13994 A6, 14030 NOT A7, 14065 FFxx, 14100 NOT FExx |
| unused: NAND2 column 15 15773 + inverter column 14 15777 | V 9188 -> 15356 | the two above |
| x0: NAND4 column 15 14668 | 14652 -> V 7445 | 14688 rom, 14723 PIAs, 14758 FF40-47, 14792 SCS |
| x1: NAND4 column 14 14810 | 14794 -> x 10180 -> 14763 -> V 11598 | 14830 rom, 14865 cts, 14902 FF40-47, 14934 FF48-4F |
| x2: NAND4 column 14 15263 | 15249 -> V 9656 | 15286 cts, 15319 PIAs, 15356 unused, 15389 rom |

- The A4 at 16296 rests on one bend (row 16296 to 16259 at x 7545) seen in the photo.
- D2 = latch 104 (FF90 bit 2): Q 13222 -> V 9091 -> V 7614; inverse 13293 -> V 8339 -> V 7610.
- **False joins:** at (7610, 15666 / 15700) NOT D2 and NOT A1 are two wires, bare gap at y 15683. V 8712 is two wires, split between 14902 and 14934.

**Encoder to pads, every hop seen.** Three two-way switches (type 150), three strong drivers of two stages (no inversion), then the pads:

| pin | switch | encoder side, passed at select 1 | other side, passed at select 0 | way out |
|---|---|---|---|---|
| S0 | column 16 11104 | 11242 <- V 7456 <- x0 | 11137 <- V 8411 <- 8870 = composite level b (V 7305) | 11102 -> V 6808 -> 9776 -> V 4182 -> driver column 19 9562 -> 9627 -> x 3290 -> pad y 7488 |
| S1 | column 12 11011 | 11145 <- V 11598 <- x1 | 11038 <- V 12073 = composite level a | 11003 -> V 10687 -> 6461 -> driver column 14 6291 -> 6355 -> V 7954 -> 6248 -> V 6783 -> 6457 -> 6416 -> pad y 6384 |
| S2 | column 14 10096 | 10235 <- V 9669 <- x2 | 10129 <- V 10310 <- 8594 = composite level c (V 10908) | 10094 -> V 9648 -> 4191 -> driver column 14 4011 -> 4083 -> 4045 -> 4115 -> 4077 -> pad y 5298 |

- The code table then needs one more inversion in the pad drivers, on both chips. Not read there; it is what the board needs.
- **In test mode S2, S1, S0 carry c, a, b,** the three composite level wires, as a three-bit number. Their weights 4 : 2 : 1 had been inferred from the video levels; the designers' own order on these pins says the same. It also fixes which switch belongs to which pin.

**THE TEST PIN RESTS HIGH.** All three selects are the TEST pad's buffer (V 6496, V 7246, V 9607). The encoder is on the side passed at select 1. Four things agree:
- the switches here, the line clock switches 17 10236 and 16 10477, and the 1987's (its level 1 was already concluded there);
- the pad buffer (type 117, column 17 10600) counted stage by stage in the transistor photo: four inversions, so none;
- the board: pin 39 TEST - R8, 4.7K - +5 V (Tandy service manual, PAL schematic; the NTSC one shows the same, with worn lines);
- the 1987's OR2 9 11258 (reset, test): clears act on low, so a high TEST keeps RESET off the clock divider in normal use. That gate had been the argument for the opposite sense.

**Consequence for FF91.** Bits 1 and 2 are ANDed with the inverse of this line before their latches (1986: 13 10088 and 13 10833 with inverter 13 11112; 1987: column 36 15430 with inverter 35 15046). TEST is high, the inverse is low, so **on a real CoCo 3 both bits are always stored as 0 and do nothing, on both chips.** The earlier warning (every read answered by the chip, expect a crash) holds only with the TEST pin pulled low. What they switch is unchanged. Not tried on a machine.

## Rebuilding the 1987 wire data (2026-12-24)
Work directory W, not in git. Everything runs with `python -I` from the repo root.
1. `W/m1.npy`, `m8.npy`, `m9.npy`: grey uint8 arrays of gime87metal.jpg, the second metal picture, and gime87-9metal2a.tif (cut short; load with truncated images allowed). Acid pictures 2, 3, 5 as `a2.npy`, `a3.npy`, `a5.npy`.
2. First via scan of each metal picture -> `v_m1.npy`, `v_m8.npy`, `v_m9.npy`; then `tools/viafit87.py W`.
3. Create `W/avg87.npy` (uint8) and `rv87.npy`, `rh87.npy` (bool), all 24122 x 24171. Run `tools/avg87.py W y0 y1`, then `tools/ridge87.py W y0 y1`, in bands of 1500 rows, side by side.
4. `W/c87_NN.npz` per column from `maps/cells87.csv`: `cells` = y0, y1, match, type, flipped; `x` = centre.
5. `tools/nets87.py W`, `tools/jogs87.py W`, `tools/healjoin87.py W` -> `nets87k.npz`.
6. `tools/follow87.py W H:row:x V:x:y ...` follows a wire outward and names the cells it meets. **"over" means the same row on the far side of a column. It may be another wire: look at the photo before using it.**

## 1987: FIRST AND LAST PICTURE LINE ARE READ; line bit 7 found (2026-12-24)

`verilog/gime87_vcount.v`, `check_vcount87.py` (proved over every line and setting; three broken copies fail). The 1987 has the 1986's circuit gate for gate, so the picture starts and ends on the same lines: 41/39/24 at 60 Hz, 68/64/51 at 50 Hz, heights 192, 199 (201), 225. This closes "the 1987 line numbers themselves are NOT checked against the 1986 table".

- **The missing counter flip-flop: line bit 7 (a3) = 25 15220**, inverse on row 15799 / 15804, which clocks bit 8 (21 15744). It is clocked by row 15275 = NOT a2. It was listed as "not placed".
- **Settings.** Outputs of the decoder 20 15676, 1986 rows turned round, each with its own inverter:

| Setting | Decoder row | Inverter | Way to the gates |
|---|---|---|---|
| 60 Hz, 192 | 16638 | 19 15080 | 15139, V 6772, 15068, V 7592, 15731, V 8661, 15625, V 9161, 15346, V 10274, 15555, V 11477, 16323 |
| 60 Hz, 199 | 16568 | 21 15454 | 15556, V 8342, jog under 16673, V 8370, 17127, V 9139, 16917, 16952, V 9922, 16253, bend at x 10140, 16218 |
| 60 Hz, 225 | 16290 | 21 15640 | 15696, bend at x 8340, 15591, V 9193, 16078, V 10361, 15799 |
| 50 Hz, 192 | 16115 | 21 15570 | 15626, V 8233, 16463; then 16707, V 9085 and V 10253 (the hop between is by use) |
| 50 Hz, 199 | 16046 | 20 16964 | 17023, V 7406, V 7372, 16220, V 8425, V 9248, 16323 |
| 50 Hz, 225 | 15836 | 20 15394 | 15452, V 7457, V 7428, 16848; 16149 |

- **Gate pairs, NOR2 then NAND2.** The NOR2 joins one decode of the high part and one of the low part:

| Setting | First line: decodes | NOR2 | NAND2 | Last: decodes | NOR2 | NAND2 |
|---|---|---|---|---|---|---|
| 60 / 192 | 2, 9 | 24 15990 | 24 15536 | 14, 9 | 25 16408 | 25 16268 |
| 60 / 199 | 2, 7 | 22 17210 | 22 17070 | 14, 14 | 24 15884 | 24 16094 |
| 60 / 225 | 1, 8 | 23 15536 | 23 15954 | 15, 9 | 24 15676 | 24 15780 |
| 50 / 192 | 4, 4 | 22 16372 | 22 16478 | 16, 4 | 22 15082 | 24 16942 |
| 50 / 199 | 4, 0 | 23 16094 | 23 16198 | 16, 9 | 23 16336 | 23 16476 |
| 50 / 225 | 3, 3 | 20 16862 | 20 16758 | 17, 4 | 21 15362 | 22 16024 |

- **Decodes, high part:** 1 = 22 14452, 2 = 24 15360, 3 = 22 16616, 4 = 22 14870, 14 = 23 15780, 15 = 23 15324, 16 = 22 16152, 17 = 22 15814. **Low part:** 0 = 24 16406, 3 = 20 17034, 4 = 21 16372, 7 = 22 17350, 8 = 24 16582, 9 = 24 17034, 14 = 24 16232.
- **What is read and what is not.** The wires from NOR2 to NAND2 to the two NAND6s are followed, all twelve. Not followed: the output of 22 14452, and the second NOR2 of 16 (row 15103 of 22 15082). The bits a decode takes are read at some pins of 2, 3, 4, 14, 15, 16 and of 8, 9, 14; the other numbers come from the setting and partner the gate is wired to, as on the 1986. So the proof shows that the structure read here gives the 1986 lines, not that every input pin was looked at.
- **Three bends the tracer misses:** 16114 leaves 22 16024 to the right and turns down at x 9270; V 10111 turns west at y 14961 to V 10081; 15696 turns up at x 8340.
- **False join:** row 14578 has one wire left of 23 14496 (NOT V2) and another right of it (the last-line gate for 50 / 199).
- Coverage: `tools/coverage.py` now also counts the cells named in tables and in chains with arrows. It had missed them on the 1987, where most tables are; the whole interrupt block looked unread. The rise from that is bookkeeping, not new reading.

## 1986: CELL INDEX of the vertical counter's gates and the row step, and the counter's decodes checked wire by wire (2026-12-24)

Both blocks were read and proved before (`gime_vcount.v`, `gime_vrow.v`); this ties each gate to its cell. For the vertical counter the inputs were read again from the nets, by the names of the flip-flop outputs, so the line numbers no longer lean on "the only bit missing" for these decodes. The 1987 has the same gates, see "1987: FIRST AND LAST PICTURE LINE ARE READ".

| Decode | Cell | Inputs seen | Output |
|---|---|---|---|
| 1 | column 3 9079 | NOT a3, NOT a2, NOT a1, a0 | V 22356 |
| 2 | column 2 9151 | NOT a3, NOT a2, NOT a0; row 9218 (a1) not joined by the tracer | V 22382 |
| 3 | column 1 9885 | NOT a2, a1; the rest not joined | V 22387 |
| 4 | column 2 8942 | NOT a3, NOT a1, NOT a0; row 8975 (a2) not joined | V 21391 |
| 14 | column 2 10582 | a3, a2, a1, NOT a0 | V 22804 |
| 15 | column 2 10791 | a3, a2, a1, a0 | V 22381 |
| 16 | column 3 8870 | a4, NOT a3, NOT a2, NOT a1, NOT a0 | V 21891 |
| 17 | column 3 9288 | a4, NOT a3, NOT a2, NOT a1, a0 | V 21835 |
| low 0 | column 5 10190 | all four | V 19274 |
| low 3 | column 4 10438 | all four | V 21893 |
| low 4 | column 5 9946 | all four | V 20723 |
| low 7 | column 4 10683 | all four | V 21329 |
| low 8 | column 5 9772 | all four | V 20351 |
| low 9 | column 5 10400 | all four | V 20655 |
| low 14 | column 5 11517 | all four | V 20487 |

| Setting | First line: NOR2 | NAND2 | End line: NOR2 | NAND2 |
|---|---|---|---|---|
| 60 / 192 | column 3 9880 (2, 9) | column 3 10846 -> 11096 | column 3 11126 (14, 9) | column 3 11268, upper half -> 11621 |
| 60 / 199 | column 3 9776 (2, 7) | column 3 9637 -> 11026 | column 3 11892 (14, 14) | column 3 12010 -> 11658 |
| 60 / 225 | column 4 9601 (1, 8) | column 4 11904 -> 11060 | column 3 10755 (15, 9) | column 3 11521 -> 11691 |
| 50 / 192 | column 4 9914 (4, 4) | column 4 12045 -> 10990 | column 4 10194 (16, 4) | column 4 12148 -> 11725 |
| 50 / 201 | column 4 10054 (4, 0) | column 4 11172 -> 10954 | column 4 10334 (16, 9) | column 4 12429 -> 11761 |
| 50 / 225 | column 3 10637 (3, 3) | column 3 10998 -> 10920 | column 3 9519 (17, 4) | column 3 11268, lower half -> 11799 |

- The last number is the pin of the NAND6: first line column 4 10857, end line column 3 11613. Column 3 11268 (type 175) holds two NAND2s.
- **Decoder of the settings:** column 4 12986-13880. The inverters around it are not sorted.

Row step, column 19 (terms as in "The bytes-per-row adder"):

| Bit | Terms | Sum |
|---|---|---|
| A4 | column 19 9933 (x5 m64) | column 19 10052 |
| A6 | column 19 12795 (x5 m32 a3 a4), column 19 13330 (m32 a5), column 19 13471 (x5 m128 a5), column 19 13876 (m16 a4 a5), column 19 14030 (nx m64), column 19 14170 (x5 m64 NOT(a4 a5)) | column 19 13609 |
| A7 | column 19 10224 (x5 m32 a3 a4 a6), column 19 10435 (m64 a6), column 19 10877 (m16 a4 a5 a6), column 19 11098 (x5 m64 a4 a5), column 19 14344 (x5 m128 NOT(a5 a6)) | column 19 10576 |
| A8 | column 19 11273 (x5 m64 a4 a5 a7), column 19 11820 (m64 a6 a7), column 19 12004 (m32 a5 a6 a7), column 19 12178 (m16 a4 a5 a6 a7), column 19 12426 (x5 m128 a5 a6) | column 19 11516 |

### 1986: the last unexplored corner is the RAM data pins' input buffers

- **Column 0 y 20950-21700 holds three pin input buffers**, each four inverters in a row (types 220 and 364 or 321, seen in the transistor photo), output 177 px above the input, no inversion: the 1987's type 117 in two pieces.

| Pin | Cells | Input | Output |
|---|---|---|---|
| R2 | column 0 20953, column 0 21125 | 21161 <- V 25042 | 20986 -> V 24201 |
| R5 | column 0 21221, column 0 21373 | 21441 <- V 24538 | 21266 |
| R4 | column 0 21463, column 0 21615 | 21685 <- V 24663 <- 22345 | 21510 -> V 24602 |

- Same cell for processor pin A0: column 19 3371 with column 19 3546.
- **What is still unknown on the 1986.** The cells `tools/coverage.py` calls unnamed are mostly read, but only by function or by wire, without a position. Of the 37,000 px of larger unnamed cells, about 3,700 px (22 cells) have at least half of their traced pins on wires these notes never mention, and those looked at (column 0, column 3 20668) turned out to be known as well. So the named share is a lower limit; no unexplored block of logic is left on this chip.

## 1986: THE MODULES ARE JOINED, AND THE CHIP DRAWS CORRECT PICTURES (2026-12-24)
`verilog/gime86_top.v` (wires and storage only, the logic is in the modules), `sim86_top.cc` (RAM chips and the board's latch), `check_frame86.py`, `tools/cxxfix.py`, `tools/demo86.py`. The video half: crystal and register bits in, RAM pins, R G B and sync out. The processor side is in the next section.
- **Result: 63 of 63 settings right in every dot.** All CoCo 3 graphics widths and depths, text at 32/40/64/80 columns with and without attributes, all lines-per-row and lines-per-field settings at 60 and 50 Hz, FF9C, FF9D/FF9E, FF9F, HVEN, eight CoCo 1/2 graphics modes, and text with semigraphics. The picture is drawn a second time from the documentation and compared. Eight broken copies fail.
- **Three things differ from the documentation and equal what Luc Dion measured on real chips** (gime-measurements, CC BY 4.0): the lost carry in 40-byte rows, the step of 16 in 20-byte rows, and 16 colours in 16- and 20-byte rows filling only the left half of each byte's space. The last one had not been checked against the gates before.
- **WHAT ONLY THE JOIN COULD SHOW. Each was first a wrong picture, then a wire:**
  - **CK/64 and CK/128 start again at every line end.** A line is 114 counts, not a multiple of 8, so without this every other line of the narrow modes is shifted. The clear V 22344 (rows 15988 and 15288, "source not read") = output 14384 of the AND2 column 3 14375: inputs 14416 = reset V 21914 and 14485 = V 21851, the end-of-line flip-flop. It is the mirrored twin of the AND2 column 3 14560 that clears the line's position counter. Photo.
  - **A row counts when horizontal sync ENDS.** Bit 0's clock 10086 = V 5345 = output 11062 of the inverter column 18 11050, input 11100 = V 5497 = the switched line clock (column 16 10482). As on the 1987. Counting at the start of sync would lose the count to the clear of the last step.
  - **Sync ends the row step.** The clear 9706 = V 6141 = NOR2 column 17 9222: 9285 = V 5497 (sync), 9321 = hooks round at x 5340 to 9353 = inverter column 17 9353, input 9389 = V 6401, a long wire with some 20 loads. That one is the chip's reset BY USE (on the 1987 the same place has FF91 D1; both rest at the same level).
  - **The scan-line counter and the end-of-frame flip-flop do not run on sync but on NOT the picture start strobe.** V 17501 -> 11093 -> inverter column 6 11093 -> 11127 -> V 19250 -> 11336 (clock of b0); 11233 -> inverter -> 11196 -> V 19513 -> 10987 (clock of the flip-flop). So the line number steps when the strobe ends, just after the three frame latches have used the old one. This closes "not traced: that the flip-flop and the counter step together".
- **A RACE at the first picture line, and which side must win.** In CoCo 1/2 modes with BASIC's $0F in FF9C the row counter stands at 15 above the picture, and count 15 also counts as a row end. So the first picture line makes a row step, at the very strobe that ends the border and with it the load of the start address. The load must let go last, or the first row of the screen is skipped (`LATE = 0` fails in exactly these modes). Real machines show the first row, so the load does win. The 1987 has a switch in front of its row step flip-flop that takes the race away. The delays on the 1986 are not measured here: this order is by use. **(Estimated since from the die, same order: "WHICH COMES FIRST AT THE FIRST PICTURE LINE".)**
- **The side border needs exactly two stages on the dot clock** between the picture latch and the RGB switch to fit the pixels in every mode. One is read (column 12 10232); the second is by this fit. (READ since, both: see "FOURTEENTH BLOCK".)
- **Still taken from the 1987:** (nothing any more: both READ 2026-12-25, see "1986: THE OLD-MODE LINES PER ROW AND THE TEXT SHIFT REGISTER ARE READ") the seven cells of the text shift register, the lines-per-row code of the old modes. (The old red border wire: read since.) The ring is its table (`ring_taps.v`, proved against the gates), not the gates.
- **Tool trap:** the C++ that yosys writes misses the edges of clocks made inside the design and drops the clocked value of flip-flops with set and clear. `tools/cxxfix.py` repairs both; without it the model stands still.

## 1986: THE PROCESSOR HALF IS JOINED; THE CHIP RUNS FROM ITS PINS (2026-12-24)
`verilog/gime86_chip.v` around `gime86_top.v`, `sim86_chip.cc` (a small CoCo 3 board: RAM, the second-byte latch, two ROMs behind S0-S2, data wires that keep their level, and a 6809's bus cycles), `check_chip86.py`. Joined: register writes, SAM bits, E and Q, mapper, palette, RAM and ROM selects, S0-S2, data pins, timer, blink, interrupts. Composite video and the TEST pin: see "COMPOSITE VIDEO IS JOINED".
- **No new wire was needed and none of the modules had to be changed.** All of it worked together at the first run.
- **Memory:** four runs of 6000 random cycles with the mapper, task bit, ROM map, all-RAM, constant RAM and speed changing on the way. Every byte, every S0-S2 code and the whole RAM at the end are as documented; empty registers and bits 7-6 of FFA0-FFBF give the leftover of the cycle before.
- **Pictures:** 16 settings made only by processor writes, with 62,000 bus cycles and speed changes going on during the frame. Every dot right, and no RAM byte disturbed. So the two halves share the RAM without wait states.
- **Interrupts:** timer N + 2 on both clocks, borders once per line and once per frame, the three inputs on their falling edge, flags cleared by the read, FF95 alone starting a stopped timer: as Luc Dion measured on 1986 chips.
- **Palette mark:** 8 dots at 1.79 MHz, 16 at 0.89 = one processor cycle, as measured. A READ of the palette makes the same mark (that part is a prediction).
- **What the join showed, not measured on a real chip:**
  - The clear pulse after a read of FF92 or FF93 lasts up to 70 ns after E falls. An event edge inside it is lost.
  - The timer is not at rest after a reset. The reset puts its counter to 0, not to "reached zero", so it runs once through 4096 counts and then stops with one event.
  - Setting an enable bit while its event wire is high gives a flag at once (predicted before from the gate, now seen in the whole chip).
- **Taken, not read:** that reset clears the register latches; that an undriven data wire keeps its level; that the pins win over the RAM latches when the processor writes to RAM; four of the eight clock gates of FF95.
- **Not shown by this test:** that registers open only while E is high (all address lines change at once here), and anything about gate delays.
- **For tool users:** `cxxfix.py` left out clocks whose net has no name in the Verilog, and the line counter stood still. Repaired, and it now stops with an error if one is left. The yosys C++ backend also needs `proc; flatten; opt_clean` first.

## 1986: BASIC BOOTS ON THE JOINED CHIP (2026-12-24)
`verilog/sim86_coco.cc` (a 6809 written for this, one bus cycle at a time, the two PIAs as far as BASIC needs them, a keyboard) and `verilog/boot86.py`. The ROM image is Tandy's and is not in this repository; the run used the owner's own copy (SHA-1 e0d82953fb6fd03768604933df1ce8bc51fc427d, Extended Color BASIC 2.0).
- **First run:** banner, OK and a blinking cursor, ready after about 0.7 s of machine time. No change to the chip was needed. An emulator (VCC) shows the same text.
- **Typed:** `PRINT PEEK(&HFF80)` -> **126**, as Leep and Luc Dion measured on real chips. Nothing in the simulator knows this number: it is the leftover byte in the chip's inner data wires. `WIDTH80`, and at 1.79 MHz `HSCREEN2` with `HCIRCLE`, work as well.
- **This exercises together:** reset values, ROM select, the copy of the ROM to RAM and the switch to all-RAM, the mapper, the FF22 copy, the SAM bits, both text systems, graphics, the palette, both speeds, and the field sync the PIA sees.
- **Not proved by it:** the 6809 model's cycle counts were written from the documented ones and not compared with a real 6809; BASIC does not use the GIME's own interrupts or its timer (`check_chip86.py` does).

## 1986: COMPOSITE VIDEO IS JOINED, AND ITS COLOURS ARE THOSE OF A REAL MACHINE (2026-12-24)
In `gime86_top.v`: burst window, composite sync, the phase line as eight latches on alternate halves of the crystal, the composite gates. `tools/tv86.py` decodes the level {c, a, b} like a TV, `check_video86.py` compares, six broken copies fail. TEST pin joined as well: low, S0-S2 carry NOT {c, a, b}.
- **Against Luc Dion's photo of a real 1986 on a TV** (gime-measurements section 11, CC BY 4.0; colour angles taken here from `photos/composite_bits_1986_1987.jpg`): all 15 hues, FF98 D5 = 0 and 1, within 29 degrees (one hue step is 22.5). A TV, a camera and clipped colours are in between.
- **The skipped step between hues 11 and 12 is real:** the photos show 63 degrees there (average of two), and 10 to 31 between all other neighbours. The gates give 45 and 22.5.
- **SENSE OF THE BURST SETTLED BY USE, both chips: FF98 D5 = 0 puts the burst on hue 3.** The other sense turns every colour by half a circle against the photo. BASIC leaves the bit at 0 and sets it when F1 is held at power-up (ROM C193). On the 1987 the gates say the same by themselves: its XOR takes NOT T5. `gime_composite.v`, `gime87_composite.v` corrected; until now both had it the other way, marked as not read.
- **Artifact colours:** white 640-dot patterns CC 66 33 99 give orange, magenta, blue, green, the four colours of the photo from top to bottom (which byte Luc used for which bar is by this fit). AA, 55 and FF give no colour. A line has 228 colour cycles and the divider is never restarted, so the phase is the same on every line, frame and start of the machine.
- **Times:** end of the 640-dot picture to sync 6.15 us, sync 5.59 us, as on Luc's scope. Burst 10 cycles. 4 lines of field sync.
- **Not read:** which half of the crystal opens the first latch (moves burst and picture together, so it cannot be seen) **(READ since: the high half, see "THE FIRST LATCH OF THE COLOUR PHASE LINE")**; the pad's weights stay by measurement.

## THE 1987 MODULES ARE JOINED: THE WHOLE CHIP RUNS, BOOTS BASIC, AND HAS ITS OWN FAULTS (2026-12-24)
`gime87_top.v` (picture half) and `gime87_chip.v` (whole chip), same ports as the 1986 files, so the same benches run them. `check_frame87.py`, `check_chip87.py`, `check_video87.py`; 20 broken copies fail.
- **Pictures:** 66 of 66 settings right in every dot, the 32-byte row fault included; 40-byte rows have no fault. Sync 12 counts after the picture and 9 long, nothing set by hand.
- **Processor side:** memory, ROM map, mapper, interrupts, 16 pictures under bus traffic. With the 1987's numbers as measured: timer period N + 1, palette mark 3/4 of a cycle, FF9D written 435 cycles after field sync counts and 480 does not (Luc Dion, section 4; the 1986 still takes 480).
- **Composite:** 6.70 and 5.03 us (Luc: 6.71, 5.03). Hues follow Luc's photo of a real 1987 within 32 degrees (35 allowed), double step between hues 11 and 12 included. Of the 640-dot patterns the largest miss is 35.
- **BASIC boots** (`CHIP=87 boot86.py`), PEEK(&HFF80) = 126, WIDTH 80 works.
- **Read because the join asked for it:**
  - **THE PALETTE'S OUTPUT REGISTERS.** Without them the picture was one dot off its window. Six flip-flops side by side: 1 8726, 1 9232, 2 8360, 2 9110, 2 9616, 3 9530, all on the dot clock (V 10027 / V 11268). Palette outputs 9485 and 9625 were already known to end on 2 9616 and 1 9232. Same stage as on the 1986 (`gime_rgbout.v`). The other four data wires, and the six outputs to the border cells, are not followed **(all followed since: "THE 1987's PALETTE OUTPUTS, FROM THE MEMORY TO THE BORDER CELLS")**. In `gime87_border.v`.
  - **THE CLOCK OF THE LOAD SELECT 36 15578:** 15621 <- V 20398 <- 17192 over 35 -> via (19445,17192) -> short V -> via (19442,17297) -> 17297 = the phase wire, crystal/16. So the select is the border signal one count late: the row step has passed by then. (V 20930, 17193 and 15622 east of column 36 are other wires by use; the tracer's "over" joins there were not looked at.)
  - **HVEN HOLDS A3-A7:** NOT HVEN = strong inverter 36 16152 (output 16250) -> V 21029 / 21033 -> AND2s 37 17734 (A6) and 37 18748 (A4); -> V 20379 / 20384 -> 18448 (NAND8 of A8) -> V 19451 -> AND2s 35 18958 (A5) and 35 19130 (A7); -> 18274 -> V 18767 -> 18204 -> AND2 32 18154 (A3, by what is left). The outputs of the first four meet the +101 pins of their stages. Joints by the tracer.
  - The line counter steps when signal E falls (inverter 16 14520 on the strobe, known before): the latches have used the old number by then.
- **TAKEN FROM THE 1986, not read here:** double line 0 and last-line gate, start and end line of field sync, row length selects, row / column switch of the RAM address, clear of the text shift register, opening count of the burst window, register write strobes, address side of the mapper (the last two READ since, see the next two sections; the RAM address switch too, see "BOTH SELECTS OF THE RAM ADDRESS"). The heads of the two files list them.
- **One assumption about order:** the frame latches open just after the flip-flops on the same strobe have taken their data (`strobe_d`). With the load select on the border signal itself, not delayed, the simulation gives the same pictures. **(DECIDED since by Luc Dion's measurement, see "THE ROW STEP SEES FIELD SYNC AS IT WAS".)**
- **LPRTEST on the 1987** was run by Luc Dion (gime-measurements 1.4, section 14 says so).

## THE 1987 MAPPER'S ADDRESS SIDE AND OFF SWITCHES ARE READ (2026-12-24)
`gime87_mmu.v`, proved equal to the 1986's in `check_mmu87.py` (five broken copies fail); used in `gime87_chip.v` in place of the 1986 modules. All cells here are in columns 21-26 of the 1987 die. Photos looked at for every step named, unless marked.
- **Register number, four two-way switches:**

| Bit | Switch | Processor side | Register side |
|---|---|---|---|
| 0 | 24 14348 | 14506 = A13 (also 24 13626's off input 13669, V 11281) | 14403 = A0 |
| 1 | 23 13534 | 13599 = A14 (V 10364, also 23 13324's off input 13495) | 13704 = A1 |
| 2 | 24 14032 | 14089 = A15 (V 10485, also 23 13882's off input 14053) | 14192 = A2 |
| 3 | 23 16570 | 16635 = task latch 23 16836 | 16741 = A3 |

- **Their select is one wire = FFA0-FFAF, address only:** 13739, 14228 and 14368 on V 9970 -> step at y 14714 -> V 9942 -> step at 15030 -> V 9972 -> step at 15310 -> V 9947 -> 16776 -> step at 16845 -> V 9973 -> via (9973,17510) -> row 17510, the term of the strong inverter 31 18746. So on the 1987 the palette waits for E OR Q and the mapper does not.
- **Six off switches:** 24 13626 = A13, 23 13324 = A14, 23 13882 = A15; 22 13324, 22 13858 and 24 13334 = A16-A18 (**named since: A16, A18, A17**, see "THE 1987's MEMORIES: WHICH DATA LINE IS WHICH ROW"). Array inputs go straight up on V 10391, 9399, 9258, 8616, 8645, 10424.
- **Off value 1 = three tie cells**, the 1986's kind: strips 13565 (from 13495, bend at x 8650), 17756 (from 14019, V 9202 -> 14439 -> V 9091 -> V 9110, by the tracer) and 13599 (from 13494, V 10436) each have ONE contact on the supply side where a passing row has two. Acid photo.
- **Their select:** row 13529 -> V 9407 / V 11377 -> 14227 = output of NAND2 25 14174. Inputs: 14261 = 14298 of latch 25 14288 (FF90 D6), and 14194 <- V 11926 <- 17510 (left) = output of NAND2 26 17420. Its inputs: 17475 = FF90 D3 (V 12949 -> 17615, the wire of 27 17594, 29 17104 and 29 17866, the gates that take MC3) and 17545 = page FE (via (13095,17650)).
- **False joins:** row 14996 is NAND6 24 14768's output and not on V 9970; row 15275 is NOT(NOT GM2) and not on V 9947; row 13599 ends at x 10865, the via (10893,13599) is another wire; rows 13355 and 14054 / 14053 are cut at the columns.
- **Map errors:** 24 13532 (type 313) and 22 13554 are supply strips. 26 17420 starts at about 17460 and has its output in the middle.
- Sense of the arrays' outputs: READ since, true, "A BIT COMES OUT OF THE MEMORIES AS IT WAS WRITTEN". (Selects: READ since, "WHICH LEVEL OF THE SWITCHES PICKS WHICH SIDE".)

## THE 1987 REGISTER WRITES ARE READ: ONE GATE TIMES THE WHOLE PAGE (2026-12-24)
`verilog/gime87_regsel.v`, proved equal to the 1986's gates and to the documented addresses for every address, E and R/W (`check_regsel87.py`, five broken copies fail); used in `gime87_chip.v`.
- **X, the FF9x write wire, low while written = output 17440 of 25 17286-17460** (a NOR3 and an inverter; the map's two types there are wrong). The 1986 repeats NOT E and the page at every register instead. Inputs, any one high keeps X high:
  - 17335 = NOT E (V 11366);
  - 17371 = page FF90-FF9F, low: V 12103 -> 18557 = output of buffer 26 18456 (also V 12891 -> 19149 -> V 14624 -> 20197 -> **bend at (14725,20197) down to 20233**, missed by the tracer -> 20232 -> 20266 -> V 17256 -> 19217 = output of NAND5 32 19190). Its inputs: 19251 FFxx, 19286 A7, 19322 NOT A6, 19357 NOT A5, 19390 A4. Address only;
  - 17405 = V 12162 -> 17162 -> V 12190 -> 16987 = V 12168 -> 16811 = **R/W** (high = read). Lower metal steps from x 12168 to 12190 under row 16952, seen in the photo; the tracer had joined row 16952 instead.
- **X's loads:** left V 11112 -> 19116 -> V 10530 -> 19780 -> V 8519 -> 19920 -> V 7793 -> 19502 (FF92) -> V 6774 -> 18838 (FF93) -> V 5909 -> 18769 (FF95), 18595 (FF94). Right V 12006 -> 16008 -> V 13356 -> 14437 -> bends at x 13810 and 14000 -> 14366 (FF9E) -> V 14900 -> 14785 -> V 15822 -> 15029 (FF90) -> V 16668 -> 15518 (FF91), 15134 (FF9F) -> V 17883 -> 14889 (FF9C), 14784 (FF9A) -> 14749 over 34 -> FF9D, FF98, FF99.
- **FF9A, the last gate not placed: NOR2 33 14696.** Inputs 14784 = X, 14749 = V 17881 <- 14575 = output +195 of the number decoder column 32, number A. Output 14714 -> V 18200 -> 13421 = buffer 33 13336 -> 13352 -> V 18590 -> 13024 -> V 18048 -> via (18043,12157) -> 12154 -> V 16572 -> 11485 = input of the **strong inverter 9 11400-11495** -> 11415 = V 16453, the known FF9A strobe, low when written. (cells87.csv has that inverter 40 px too low. Row 11518 is the next cell's input, E on its way to the pad. The same number wire also goes to the SAM pairs.)
- **So all twelve registers FF90-FF95, FF98-FF9A, FF9C-FF9F have their gate, and there is none for 6, 7 and B**, as on the 1986.
- **FF22's OR2, CORRECTED:** 25 16930 has its output on top (16952; inverter transistors in the acid photo), inputs 16987 = R/W and 17021 = number 2. The output -> bend at x 12353 -> 17021 = third input of NOR3 26 16896. That gate's 16985 (V 12409 -> 16673, the NOT E pin of 25 16584) is NOT E, not R/W as an older entry guessed.
- The read side: FF92 = OR2 24 17524 with NOR3 24 17808, FF93 = OR2 25 17104 with NOR3 24 18610 (notes above); their first term is NOT R/W by use.

## BOTH SELECTS OF THE RAM ADDRESS REACH ALL NINE SELECTORS, 1987 (2026-12-24)
The switch counted as TAKEN in `gime87_top.v` although its gate had been read the same day (see "ROW OR COLUMN"). Now complete.
- **The nine selectors (type 56):** 26 19408, 26 20038, 26 20494u, 27 20146, 27 20562u, 30 18676, 30 19130, 31 18886, 31 19340. S1 at +18, S2 at +402 (upside down: +401 and +16).
- **S1, row or column = access wanted AND second ring latch** (NAND2 13 10874). V 16521 / 16532 serves the four of columns 30 and 31. On to the other five: 19148 over 30 -> V 15919 -> 19218 -> via (15768,19218) -> lower metal hidden under that row to x 15825 -> bends at y 19285 -> V 15768 -> 20161 over 29, 28, 27 -> V 13214 -> 26 19430, 26 20058, 26 20896, 27 20163, 27 20966. Bend and vias seen.
- **S2, processor or picture = NOT crystal/16, from its own driver 13 10985-11145** (the large cell of the E pad's driver 9 11500, two inversions by its shape; map: two weak t365u). Input 10996 <- V 20501 <- 10612 = buffer 13 10526, the known NOT crystal/16. Output 11135 -> V 20586 -> 12720 -> V 20930 -> 15622 = 15621 over 36 (also the clock buffer of 36 15578) -> V 20398 -> 17192 over 35 -> V 19445 -> 17297 -> V 18568 -> 19111 -> V 18023 -> 19182 over 32 -> bend at x 17228 -> 19287 -> V 16589 (30 19078, 30 19532, 31 19287, 31 19742) -> V 15910 -> 20510 -> 20546 over 28 and 27 -> metal 2 at x 12920 (26 20442, 26 20513, 27 20582) -> V 12918 -> 26 19812.
  - The crossings of columns 35 and 36 are taken from in and out rows; inside those columns the photo is too crowded to follow. An older entry called V 20930 and 15622 other wires "by use": withdrawn, they are this wire.
  - "crystal/16" for 17297 in older entries = its inverse, as in the Verilog (`ck_n`).
- **FALSE JOINS on S2's west side, three:** the output of 25 19804 (row 19814, the buffer of A9, input 19989) bends down at x 12470 to 19849 just before the pin of 26 19408; that buffer's own west pin ends at x 11560 while the row beyond it bends up at x 11540; row 19466 only crosses a supply strip above 20 19478. The wire V 7458 = V 6245 further west is the SAM strobe FFCx.
- **THE FF91 TEST GATES are read on the 1987 too** (AND2 37 15850, latches 37 16026 and 37 16536, older entries); they were on the TAKEN list by mistake.
- **Still taken from the 1986:** double line 0 and last-line gate, start and end line of field sync, row length selects, clear of the text shift register, opening count of the burst window; `strobe_d` is an assumption on both.

## THE 1987 ROW LENGTH SELECTS ARE READ, FROM FF99 TO THE ADDER (2026-12-24)
The same decoder as the 1986's `gime_vsel.v`, gate for gate, in another place. `verilog/gime87_vsel.v`, `check_vsel87.py` (proved equal to the 1986 for every input and to the documented table; five broken copies fail). `gime87_top.v` uses it.
- **p = short rows (16 or 32)** = NAND2 13 8408, output 8447 -> V 20075 -> V 20100 -> 11589 over 12 and 11 -> V 18299 -> 12189 -> via (20425,12191) -> V 20425 -> 16285, 16495 -> V 20944 -> 17437 = inverter 37 17420, output 17472 = NOT p -> V 21622 -> 17508, 17647.
  - 8412 <- V 21051 <- 7994 = NAND2 13 7930: 7959 NOT HRES2 (V 20564 <- V 19024 <- V 19356), 8027 graphics (V 20424 <- 7923 <- V 19107).
  - 8482 <- 8518 = NAND3 13 8500: 8552 text, 8584 NOT HRES2, 8622 NOT CRES0. **8552's text comes up an upper-metal strip** at x 20215 (8580-8840) from row 8796; the lower-metal wire under the strip (V 20183 / 20215) is another one. The end of the strip at the via is by look, and by exclusion: V 20214, the wire below the via, only goes to an input (7715 of 13 7674).
- **q = 16 or 64** = NAND3 11 9304, output 9425 -> V 18578 (9435-10949) -> 10960 -> V 19183 -> 12426 -> via (20460,12427) -> V 20460 -> 16424 = strong inverter 36 16410, output 16458 = NOT q -> V 21162 -> 16318, 17542. q itself 16529 -> V 21138 -> 17681.
  - 9320 <- V 18168 <- 9494 = NAND2 11 9432: graphics (9529, V 19106), NOT HRES1 (9460, V 19156).
  - 9355 <- V 18453 = NAND3 11 8432: text, HRES2, NOT CRES0.
  - 9390 <- V 18578 (7621-9378, NOT the wire of the same x below it) <- 7609 = NAND3 11 7488: 7505 CRES0, 7539 NOT HRES2 (V 19025), 7574 text (V 19191).
  - **CRES0 (attributes on) to 7505:** V 14499 -> 9392 over 7 and 8 -> V 16540 -> 9180 over 9 -> bends up at x 17535 -> 9145 over 10 -> via (18398,9145) -> V 18395 -> step at y 8209 -> V 18416.
- **The four NOR2:** m16 37 17490 (NOT p 17508, NOT q 17542, out 17577); m32 37 17630 (NOT p 17647, q 17681, out 17716); m64 36 16268 (p 16285, NOT q 16318, out 16353); m128 36 16478 (p 16495, q 16529, out 16563).
- **To the adder:** m16 -> V 21060 / 21054 -> 16878 -> V 20104 -> 18762, 19391; V 21082 -> 19251. m32 -> 17193 = m32 & a5 (36 17106). m64 -> V 20294 -> 16634, 17890 -> **on in the lower metal under the two vias at (20300,17890) and (20300,17924)** -> V 20300 -> 17924, 18553, 19530, 19985; V 21194 -> 19147.
- **The two adder inputs that were open are closed:** m32 & a5 has m32 (above); x5 & m64 (A4) = NAND2 37 19062 (19078 x5, 19153 m64), output 19111 loops round at x 21597 to 19042 of 37 18922.
- **So the 32-byte fault is in the carry alone.** The length select is right in every mode.
- **FALSE JOINS:** V 18416 (7516-8199) and V 18422 (8242-) are two wires: CRES0 steps left to x 18395, NOT CRES0 ends at a via under row 8240. V 19970 only brushes V 19997 at the step (19980,9251). Row 14085 over 35 bends up at x 20435 to 13980 (FF99's strobe); p passes beneath it.
- **Still taken from the 1986:** double line 0 and last-line gate, start and end line of field sync, clear of the text shift register, opening count of the burst window; `strobe_d` is an assumption on both.

## THE 1987 END OF FRAME AND FIELD SYNC LINES ARE READ; LINE 0 COMES TWICE THERE TOO (2026-12-24)
The 1986's circuit, gate for gate. `verilog/gime87_vstep.v`, `check_vstep87.py` (proved equal to the 1986 for every line number, reachable or not; five broken copies fail). `gime87_top.v` uses it: two pieces off the list of borrowed parts.
- **Last line** = NAND2 19 15606 (15626, 15696; output 15662) of:
  - **60 Hz, line 261:** NAND4 17 16546, output 16604 -> V 5371 -> 16465 (passes over 18) -> V 6131 -> 15628. Inputs 16640 NOT 50 Hz, 16674 b0 (V 5315), 16710 b2 (V 5249 <- 15559 = Q of 18 15552), 16746 a4 (V 5853 -> 16710 right of x 5270, bends down to 16745). Two different wires share row 16710.
  - **50 Hz, line 312:** NAND5 20 15464, output 15487 -> V 6771 -> 15696. Inputs 15522 50 Hz, 15557 b3 (V 6937 <- 14930 = Q of 18 14924), 15591 a0, 15626 a1 (V 7488 -> 15975), 15661 a4 (V 6942 <- 15802).
- **50 Hz = the latch 19 15256 (FF98 D3), true output 15558,** without a gate: -> bends up to 15522; V 6657 -> 16744 (decoder 20 15676); V 6018 / 6021 -> 16011 (wide gate 19 15742), 16535 -> 16571 -> bends down at x 4635 to 16641 = inverter 16 16616 -> 16675 = NOT 50 Hz -> 16640 and V 4662 -> 16885 (NAND3 17 16746). **This closes the 50 Hz wire and its two senses, INFERRED in the entry on vertical blanking.**
- **The end-of-frame flip-flop is 17 15918** (it was open): data 16012 <- V 5460 <- 15873 over 18 <- V 6074 <- 15662. Clock 15974 <- V 5314 <- 15873 = inverter 17 15768 of 15838, the frame strobe; the counter's first stage has its own inverter on the same wire, 16 14520. So both step when the strobe falls. Its own clear 16221 = V 4754 = the chip reset.
- **Counter clear** = AND2 16 15010: 15036 reset, 15106 the flip-flop's inverse (V 4840 <- 16501); output 15141 -> bend x 4575 -> 15176. So the clear lasts a whole line and line 0 comes twice, as on the 1986.
  - **One wire to all nine stages:** V 4578 -> 16292 (b0); 15176 over 17 -> bends up at x 5455 -> 15140 (b3) -> V 5909 -> 15768 (b2), 16395 (b1, a0) -> bends up at x 6965 -> 16360 over 20 -> V 7400 -> 16045 (a4) -> V 8625 -> 15521 (a1) -> V 9471 -> 15032 (a2) -> V 10112 -> 15205 over a supply strip -> V 10899 -> 15520 (a3).
- **Field sync latch (21 17178 and 22 17522):** start 17232 <- V 7465 <- bends <- V 7480 <- 15766 <- V 6715 <- 15662 = last line. End 17616 <- V 8426 <- 16952 = NOR2 21 16862 of 16883 = NOT b1 and 16917 = a4 = line 2. High for the last line, 0, 0 and 1.
- **FALSE JOINS:** row 16394 of column 21 is not the clear (cap at x 7412); 16045 over 20 (the decoder's own output, ends at x 7315) and 16045 over 21 (the clear) are two wires; V 4747 / 4754 (reset) is not V 4662.
- **x5 on the 1987** was read earlier and is easily missed under that name: NAND2 35 14838 of CoCo 3 mode (14853) and FF99 D2 (14922), double inverter 35 14942, output 15030 -> V 19558. With it every output of `gime_mode` is read here; HRES1's two old-mode terms are named by use.
- **Still taken from the 1986:** clear of the text shift register, opening count of the burst window; `strobe_d` is an assumption on both.

## THE LAST TWO BORROWED PIECES OF THE 1987 ARE READ: BURST OPENING AND TEXT CLEAR (2026-12-24)
`verilog/gime87_burst.v`, `check_burst87.py` (proved equal to the 1986's gates; five broken copies fail). No circuit of `gime87_top.v` or `gime87_chip.v` is taken from the 1986 unread any more. Still by use: the wires listed in the head of each file; not read: the pad circuits.
- **Burst opens at count 10** = NAND6 9 7208. All six inputs named: 7436 NOT h6, 7332 h3 (via (17415,7332) -> 7225), 7295 NOT h2 (V 17067 -> 6979), 7401 h1 (via (17184,7401) -> 7749), **7366 NOT h0** (V 17273 <- 9250 <- 9635 = buffer 10 9548, the wire of the entry "Wire NOT h0"), 7262 blanking. The "level n2185, not named" of the burst window entry is NOT h0.
  - The tracer's list for 7401 still has V 17097 = h0 in it: the old false join at (17097,7053).
- **Text clear** = NOR2 0 10806, output 10893 -> V 9885 -> the shared pin at +387 of the text cells (10475, 10300, 11347; 11347 over 1 and 2 -> V 11213 -> 10754 over 3 and 10650 of the D0 cell). So +387 IS the clear, which was "by position, not proved".
  - 10860 <- V 9037 <- 12555 (x 9045 to 12346) <- via (12347,12553) <- V 12346 <- 15101 = true output of the row counter's fourth flip-flop 26 14610 = **row bit 3**. This is the "V 12346, not followed" of the row counter table.
  - 10824 <- V 9999 <- 10719 = inverter 1 10673 of 10685 = V 10613, **the chip reset** (low = reset). The same reset row goes on east, turns up at x 10820 -> 10615 -> V 11324 -> 7299 = input of NOR2 3 7208.
  - **FALSE JOIN:** row 10719 of cell 2 10266 (a clock pin, own cap at x 10843) is not the reset row that turns up beside it. Joined, the clear looks as if it were gated by the clock.
- **Pin rule, type 361 (inverter):** the input is the row with the gate contact, +18; the output is +53. Seen in the acid photos of 1 10673, 11 8360, 12 10142.
- The whole 1987 boots BASIC again with nothing borrowed: WIDTH 80, PEEK(&HFF80) = 126.

## BOTH CHIPS RUN OS-9 LEVEL 2 (2026-12-24)
`DISKROM=disk11.rom DISK=image CHIP=87 python boot86.py coco3.rom out.png 15.5 'DOS\n~~~~~~~~~sleep 9000&\n~procs\n~~~'`. Image: the 80 track, double sided installer disk of NitrOS-9/6809 Level 2 V3.3.0 (own copy; images and ROMs stay out of the repo).
- Result on the 1986 and the 1987: kernel, all modules accepted (CRC of each), startup file, Shell+ 2.2a at about 9 s; `sleep 9000&` then `procs` = Shell, Sleep, Procs; `mmap` = 14 blocks used, 50 free, 400K. **No change to the chip logic.**
- The two screens: equal after a shift of 8 dots (the 1987's later line sync), except 32 dots at x 146-161 in two border lines.
- **Every fault on the way was in the test's floppy controller, not in the GIME:** (1) the 6809 samples HALT before the last cycle of an instruction, so after a data byte is read its store still runs; without that the last byte of each sector is lost. (2) The HALT enable (FF40 bit 7) stays on until the command ends, a new write per byte is not needed. (3) The side is chosen by the NitrOS-9 boot AFTER the read command, so the controller must look at it when the sector comes, not at the command.
- `sim86_coco.cc`: WD1773 at FF48-FF4B, latch FF40, NMI, HALT; reads and writes work on a copy in memory, writes and formatting not tested. `CALLS=file` logs OS-9 system calls and disk commands; SYNC, CWAI or HALT that never end stop the run with a message.

## THE 1987 BANK SELECT IS A0, AND SEVEN MORE NAMES "BY USE" ARE NOW READ (2026-12-24)
- **Bank select = processor A0, pad to gate.** V 19055 <- 8342 over 11 <- bend x 18392 <- 8482 over 10 <- bend at x 17478 down to y 8552 -> 8552 over 9 (x 16921-17478), 8 and 7 -> via (14556,8553) -> V 14553, hidden under row 8588 -> via (14553,8622) -> 8622 over 6 -> via (13704,8623) -> V 13702 -> via (13704,9110) -> **9113 = A0**, known from the pad (V 12267, V 12246, V 11197, 14403, V 10212, 20372). Even addresses use WE0 and clock 5, odd ones WE1 and clock 7.
  - FALSE JOINS: 8552 at x 17490 (via (17510,8552) = sel14 of the dot clock NOR3 10 8502); 8588 with its own via at x 14528.
- **Tie-high cells on the 1987:** row 17027 of column 14 (timer, bit 0's carry in, V 2889) and row 20129 of column 24 (horizontal offset counter): ONE contact on the right strip, the neighbours have two. Right = supply side: NAND3 24 17210 has a contact between all its gates on the right (parallel), stacked gates on the left. So both carry inputs are 1, read.
- **HRES1's old-mode terms:** 13633 = NAND2 28 13440 of COCO (13458, V 13775, latch 27 13686) and NOT A/G (13527, V 14110). 13598 = output 13455 of NAND3 27 13290 (cell map: t217u, it has three inputs): the wire bends down in the UPPER metal at x 13380 on top of V 13381 and turns into the pin. Inputs 13353 = COCO, 13389 = A/G (V 13381, latch 27 14104), 13424 -> V 14197 -> 13843 = output of 28 13754 = **NOT V0** (its partner 28 13928 gives V0). Same as the 1986. FALSE JOIN: 13424 over column 28 (x 14183 / 14513), the right piece is CoCo 3 mode.
- **Vertical counter:** 15836 of the 50 Hz gate (line bit 5) <- V 6631 <- 15627 over 20 <- V 7488 <- 15733 <- V 7453 <- 15975 over 21 <- V 8481 <- 15313 of flip-flop 22 15308. a16 to its second NOR2: 16184 -> V 9054 -> sidestep under row 15312 -> V 9038 -> 15103. Every wire between the gates is followed now; some decode bits are still the 1986's numbers (head of `gime87_vcount.v`).
- **Old headers were behind the notes:** FF90 D0, D1, D3 and FF98 D0-D2 had been matched to data wires already.

## THE 1987'S LINE DECODES ARE READ PIN BY PIN (2026-12-24)

All 63 input pins of the fifteen decodes of `gime87_vcount.v` are followed back to the nine flip-flops of the line counter. They take the same bits as on the 1986, so nothing in the Verilog's logic changed; what changed is that no decode number is borrowed any more. This replaces "The bits a decode takes are read at some pins" in "1987: FIRST AND LAST PICTURE LINE ARE READ".

**Counter stage.** Pins of type 40 from the cell start: own inverse as data +5 or so, clock +55 (flipped) or +460 (upright), inverse out +90 (flipped) or +425 (upright). Next to each stage is a type 328 inverter that makes the true output: 16 16494 (b0), 21 16250 (a4), 22 15212 (a1), 23 14722 (a2), and one under 25 15220 (a3, in 15800, out 15728).

| Line bit | True wire | Inverse wire |
|---|---|---|
| b0 | 16501, V 5315, 16500, V 6075, 15942, V 6882, 17093, V 7524, 17722, V 8370 / 8342, 17407, V 9141, 17161, bend at x 10070, 17091 | 16081, V 4531, 16571, bend at x 5461, 16535, V 6021 / 6018, 15558, V 6657, 16744; also 16535, 16534, V 7351, 16464 and V 8368, 15661, V 10252 |
| b1 | 16186, V 6188, 15976, bend, 17128, bend, 17162, V 8493, 17441, bend at x 9355, 17406, V 10082, 16322 | 16605, V 5937, 16708, bend at x 6968, 16674, V 7536, 16498, V 8626, 17092, and by V 10219 to 16498, 16671, 17126 |
| b2 | 15559, V 5938, 15907, V 7591, 16533, V 8662, 17476, bend at x 9389, 17441, V 10411, 16357 | 15977, V 5885, 16255, V 6721, 17163, V 7371 / 7337, 16708, V 8238, 16602, bend at x 9407, 16671, V 10109, 16531, 16706, 17161 |
| b3 | 14930 ... 16044, 15935, 16391, V 11022, 16741, 17196 (address bit A7's route) | 15351, V 6240, 16639, V 6608, 17198, V 7588, 16568, V 8518, 17511, V 9307, 17091, V 9839, 16566 |
| a0 | 16185, V 6684, 15592, V 7432 / 7403, 15871, bend at x 7625, 15905, V 8566, 15870, V 9381, 15486; also 14578 | 16604, V 6631, 16150, V 8539, 15766, V 9167, 15903, V 9920, 15485 |
| a1 | 15975, V 8481, 15311, V 9393, 15451, V 10107, 15869; also V 8481, 16708 | 15241, V 9083 / 9066, 14543, 14963; and 15731, V 9080, 15904, 16253 |
| a2 | 14822, V 9125 / 9135, 14928, 15834, 15416 | 15241, V 9283 / 9266, 14508; V 9279 / 9276, 15939, 16288, 16672; V 10107, 15415 |
| a3 | 15728, V 11140, 13459, V 10266, **bend at y 14508**, V 10138, 15380, 15799 | 15800, V 8456 / 8511, 14473, 14892, 15975, 16327, 16638; V 11063, 15380 |
| a4 | 16045 / 16254, V 8600, 16358, 16009 | 15836, V 8316 / 8320, 16777 |

- **What was in the way.**
  - NOT b1 and NOT b2 look like one wire to the tracer: both use a row 16708. The NOT b1 row ends at x 6968 and turns up into row 16674 of column 20; row 16708 right of column 20 starts at a via at x 7340 and is NOT b2.
  - Decode 0's fourth input (24 16406, row 16566) goes DOWN V 9839 to 17091. Decode 8's output (row 16602) goes UP V 9868 to 15591. The two vias sit side by side and the tracer swaps them.
  - The true wire of a3 steps sideways at y 14508, one of three neighbours that do so together. The tracer ends it there.
- **By use:** the two vias of NOT a1 at x 9083 (rows 15241 and 15276) are 35 px apart; whether the lower metal joins them there is not visible. Both carry NOT a1 either way.

## THE PIN CIRCUITS, BOTH CHIPS; THE 1987 HAS PULL-UPS ON THE ADDRESS PINS (2026-12-24)

Read from the metal and the transistor photo. All pads of the 1987 were looked at side by side, turned so that the pad is on top.

**Output pad, 1987.** Two transistor blocks per pad, one on each side of it:
- Inner block (towards the core): eight gate loops, supplied from the strip next to the core. **Pull-up.**
- Outer block (towards the edge of the chip): four gate loops, half the size. **Pull-down.** Its gate wire goes past the pad: for CAS, V 6795 -> V 6830 -> via (6835, 1603) -> V 6975 -> 800 -> V 6565.
- **One wire feeds both blocks on every plain output:** RAS, CAS, E, Q, WE0, WE1, HSYNC, VSYNC, Z0-Z8, S0-S2. Two opposite transistors on one wire = an inverter, so **every output pad inverts once.** The Verilog had this right; for HSYNC / VSYNC and S0-S2 it was an inference from the board until now.
- **IRQ and FIRQ:** same cell, but the inner block's gate is tied to the wide rail (via (2255, 15890) for IRQ), so the pull-up is always off. Only the pull-down is driven: open drain, as the board needs. This also tells which block is which.
- **CPU data:** same cell with separate wires for the two gates, plus a third wire from the pad inwards (on plain outputs that third wire is a stub that ends at the cell).
- **Crystal pins:** the wire that comes in from pad 8358 drives both blocks of pad 9240. So 8358 is the oscillator's input and 9240 its output, as noted for the 1986.
- **Supply strips on the 1987** (top edge y): 2030-2110 is VSS (the VSS pads' metal joins it), 2120-2180 is VDD (joined to the supply plane beside the VDD pads).

**Output pad, 1986.** Another layout, blocks left and right of the pad, but again one wire that forks to both. HSYNC and VSYNC looked at; RAS, CAS, E, Q before. Inverts too.

**Input pad.** Protection ring only, on RAMD0-7, R/W, RESET, IL0-IL2, TEST and XTAL.

**ADDRESS INPUTS OF THE 1987 HAVE ONE MORE TRANSISTOR.** All sixteen, A0-A15, and no other input. It sits in a notch of the ring (A9: about (22110, 16520)), about as wide as long.
- One end is on the pad's signal, the other on the metal that comes from the VDD strip.
- It lies in the same block as the pull-up transistors of the output pads, so it is taken to be of the same kind.
- The VDD metal is cut back round the gate contact (average of the right-edge copies), so the gate is NOT tied to VDD. A transistor of this kind with its gate on its own supply would be off for good; this one is meant to conduct. **Read as a weak pull-up.**
- **The gate is on VSS (READ 2026-12-25, `tools/addrpad87.py`, median of A5-A15, coordinates of A9).** Transistor: upper contact (22175, 16522) on the finger from the VDD strip, lower contact (22175, 16587) on the pad's metal, gate contact (22131, 16563) on a small tongue of metal (22118-22165, 16543-16570). Round the tongue there is a gap to the VDD finger (bare poly shows bright in it) and one to the pad's metal. The only metal left for it is the sheet on its left, which is the VSS strip (x 21925-22020 and on to 22125).
  - How sure: the two gaps are plain to see. The joint on the left lies on top of the edge of the notch and of the poly, so it is dark in the picture; it is read by elimination.
  - So it is a P transistor with its gate on ground: **always on, a true weak pull-up to VDD,** channel about 43 wide and 33 long. How many ohms is not known from this.
- **The 1986 does not have it:** its address pads are the same as its RAMD and IL pads (metal photo, A0, A1 and the whole bottom edge).
- What it could be for (not from the die): the 6809E lets go of the address bus during HALT, which the disk controller uses for every sector. With pull-ups the chip then sees FFFF, not a floating address.
- The Verilog has no circuit for it: an input that nothing drives does not occur in the models.

## OS-9 GRAPHICS WINDOWS ON BOTH CHIPS (2026-12-24)

Video and the memory mapper working together: NitrOS-9 boots, `startup` opens two windows on one 320 x 192, 16 colour screen, and OS-9's own `grfdrv` draws.
- Tool: `tools/os9pics.py` (makes a disk from your own installer image; nothing of OS-9 is in this repo). Run it with `verilog/boot86.py`.
- **The Christmas tree** (`share/gime87_christmas.png`): 21,840 bytes of display codes in window 1, a live shell in window 2 below it. `echo` typed there answers. Same disk and same keys on both chips.
- **1986 against 1987, one frame at 28.3 s and the last at 30.8 s:** equal after the 1987's 8 dots of later sync, but for 32 border dots in two lines (the same as with the OS-9 text screen). Both processors had run the same number of instructions (8,002,395).
- **The portraits** (`share/gime_portraits.png`): each chip shows its own die photo, sent through `grfdrv` as GPLoad / PutBlk blocks. Both screens complete. They are different pictures, so not compared dot by dot. Die photos: Sean Riddle, Erik Gavriluk, Roger Taylor (NOT under the MIT licence).
- No change to the chip logic or the board. The one failure was in my disk: a leading `1b 24` (close window) on a window that was not open = error 196, which ends the startup file.
- Not covered: 640-dot and 4 colour window types, overlay windows (both DONE since, "OS-9 WINDOW TYPES 5, 6, 7"), mouse, floppy writes.

## THE CHIPS AS A C++ MODEL ANYONE CAN RUN (2026-12-25)

Craig asked for one. `cpp/`: `make_cpp.py` writes `model86/top.cc` and `model87/top.cc` from the Verilog (yosys, `tools/cxxfix.py`), adds the Verilog text to each statement and `GAP n` at every place not read from that die (16 for the 1986, 12 for the 1987, plus three things not modelled at all). `gime.h` = pins in, pins out. `gimerun` = script tool. `check_cpp.py`: 16 random pictures with palette and border writes in the frame equal the old bench in every dot, and the model files are what the Verilog gives.

**When a register write shows** (`cpp/examples/split.txt`, simulated, both chips): palette in the picture and FF9A in the border both change the RGB pins 9 or 10 dots (14.3 MHz) after the write cycle begins (E falls). Two writes in a row are 16 dots apart at 0.89 MHz and 8 at 1.79 MHz. So neither 16 nor 32 dots is a fine enough grid for an emulator: use the dot.

## 1986: THE OLD-MODE LINES PER ROW AND THE TEXT SHIFT REGISTER ARE READ (2026-12-25)

These were the last two circuits of the 1986 model that came from the 1987's die. Both are now read on the 1986, and both have the same logic as on the 1987. `verilog/gime_lines.v`, `gime_textshift.v`, `check_lines86.py` (proved; four broken copies fail). Metal coordinates of the 1986; columns 15, 16, 17 at x 8145, 7044, 5897.

**Lines per row in the CoCo 1/2 modes.**

- **Wires:** V0 = V 7860, NOT V0 = V 7460 (inverter 15 7086 -> 7051). V1 = V 8987 / 9097 / 9108, NOT V1 = V 7502 (15 6144 -> 6180). V2 = V 7336, NOT V2 = V 7534. A/G = V 7569, NOT A/G = V 7894 (inverter 15 5025 / 5060). CoCo 3 = V 6723, COCO = V 7312 = V 7311 (inverter 16 5618 -> 5582; one wire past the via at (7312, 6456), by eye).

| Term | Cell | Inputs | Output |
|---|---|---|---|
| V = 3 | 15 NAND5 | 7122 V0, 7157 V1, 7192 NOT V2, 7227 A/G, 7262 COCO | 7297 -> V 7528 -> 7470 |
| V = 4 | 16 NAND5 | 6597 NOT V0, 6632 NOT V1, 6666 V2, 6701 A/G, 6736 COCO | 6772 -> V 7633 -> 7435 |
| V = 0, 1 | 15 NAND4 | 6563 COCO, 6598 A/G, 6634 NOT V2, 6667 NOT V1 | 6529 -> V 7736 -> 6002 |
| V = 0, 2 | 16 NAND4 | 6456 COCO, 6492 A/G, 6529 NOT V2, 6562 NOT V0 | 6420 -> V 7252 -> 6037 |
| text | 16 NAND2 | 5794 COCO, 5864 NOT A/G | 5828 -> 5757 and V 7254 -> 5969 |
| FF98 D0 | 16 NAND2 | 7399 CoCo 3, 7330 D0 | 7365 -> V 7500 -> 7503 |
| FF98 D1 | 17 NAND2 | 4990 CoCo 3, 5060 <- inverter 5130 -> 5095 <- V 5533 <- latch 116 | 5025 -> V 6120 -> 5932 |
| FF98 D2 | 16 NAND2 | 5478 CoCo 3, 5548 <- V 7922 <- inverter 15 6074 -> 6038 <- latch 95 | 5513 -> V 7279 -> 5688 |
| code 0 | 16 NAND3 | 7435, 7470, 7503 | 7540 = V 7249 |
| code 1 | 16 NAND4 | 5932, 5969, 6002, 6037 | 5897 = V 6809 |
| code 2 | 16 NAND2 | 5688, 5757 | 5723 = V 6266 |

(This closes the open end "L1's driver and its link to latch 116 are not traced".)

**Text shift register,** seven flip-flops in a row, from the empty first cell to the dot shown:

| Cell | Mux: load, shift -> out | Flip-flop: data -> out |
|---|---|---|
| empty | none, data = ground | 8 9307 -> 9727 |
| p5 | 8 10041, 10146 -> 10181 | 8 10215 -> 10635 |
| p4 | 6 10220, 10325 -> 10361 | 7 10218 -> 9800 |
| p3 | 6 9832, 9730 -> 9696 | 7 9589 -> 9174 |
| p2 | 6 9972, 10078 -> 10113 | 7 11509 -> 11929 |
| p1 | 7 10671, 10777 -> 10812 | 8 10879 -> 11298 |
| last | 8 11752 = ground, 11646 -> 11612 | 7 11440 -> 11022 = the dot |

- **The ground is a tie cell:** V 16344 -> 9445, 9307, 11752 and row 9935 of column 8, which lies on a supply strip with ONE contact on its left side where its neighbour 9969 has two, and a via onto the left rail. Left = N side there: in the NOR2 8 11820 the left transistors are in parallel.
- So the letter is empty, five dots, empty, with zeros behind it, as on the 1987. High = load: the select V 17108 is the OR2 8 12134, which also takes the load signal.
- Tracks holding two wires, split by eye: x 18342 at 9696 / 9730, x 18167 at 10078 / 10113.
- The three FF91 test drivers in column 8 (enable E1) sit on the outputs of the empty cell, p5 and p1.

**The interrupt clear** counted as taken from the 1987 in `cpp/`. It had been read on the 1986 on 23 December ("THE 1986 CLEARS ITS INTERRUPT FLAGS THE SAME WAY"); the label is gone. So no circuit in the 1986 model comes from the 1987 any more. What stays open there is assumed or inferred, listed by `cpp/gimerun gaps`. The numbers of the gaps have shifted.

## WHAT RESET CLEARS (1986, 2026-12-25)
`verilog/gime_reset.v`, `check_reset86.py` (proved; three broken copies fail). The wires were followed with the tracer; the pin, the drivers, the gates, the flip-flops and the long runs named here were looked at in the photos.

**From the pin.** RESET pad (4375) -> V 25200 -> 8940 over column 0 -> pad buffer column 1 8940-9150 (the cell the R/W pin has) -> 9113 -> V 23487, straight down past the text clock gates near y 15750-15990 (two rows end on tracks beside it, no via on it; the tracer stops at the photo edge at y 16000) -> V 23471 -> 19825 = clear pin of latch 6.

**One wire over the chip, passed on from clear pin to clear pin:**

| Part | Vertical runs | Joined to the part before at |
|---|---|---|
| columns 2, 3 | V 22456-22477 | clear of latch 6, 19825 |
| columns 4, 5 | V 20567-20603 (also V 19754, blink) | clear of latch 14, 21010 |
| columns 6, 7 | V 18668 / 18689 | clear of latch 35, 12978 |
| columns 8, 9 | V 15627 / 15637 | clears of latches 42 and 48: 13677 -> V 17222 -> 13640 -> V 15747 -> 13603 |
| columns 10, 11 | V 13649 / 13653, then V 13658 / 13668 | 16879 -> V 14345 -> clear of latch 59, 16808 |
| columns 12 to 15 | V 11079-11104, V 9021-9044 | 6925 -> bend at x 12785 -> 6884 |
| columns 16, 17 | V 6386-6411 | 19648 over column 16 |
| columns 18, 19 | V 4405-4425 | 15353 (latch 124) -> V 5694 -> clear of latch 127, 15630 |

- **126 of the 134 latches and all six in column 16 hang on it: every register, FF90 to FF9F, and the FF22 copy.** The clear pin has its own via in all 126 (each one looked at, latch by latch).
- SAM bits: 10093, 10512, 11912 and 12364, the reset pins of the four pairs read before, are on it too.
- Active high, for the video address counters, the FF9F counter and the vertical latches (V 4430, V 7477, V 8485, V 10262, V 11300, V 13841, V 14442, V 15823, V 17550, V 18816: one wire): inverter column 8 11508, input 11541 on the reset wire.

**The eight colour phase latches (50, 51, 55, 56, 57, 64, 65, 66) are never cleared.** There the clear contact is joined sideways to the supply strip in metal 1, and the row of G (CoCo 3 mode) runs over it with no via. In the 126 others the via is there. The earlier note that G clears them was wrong. It would have meant no colour on composite in the CoCo 1/2 modes; Luc Dion's TV pictures show PMODE 4 in colour on both chips.
- Trap: latch 64 has a small ring on that row, a speck, half the size of a via.

**Not on the reset wire directly: two groups.**
- **The clock divider: reset OR TEST.** Column 4 9730-9850, NOR2 and inverter (N side two gates side by side, P side in series). Inputs 9799 = reset (V 20591) and 9765 = TEST: 9727 -> V 19856 -> 10253 over columns 6 and 7 -> V 17461 -> 10565 over column 8 -> bend -> 10633 / 10625 over column 9 -> V 13864 -> 11181 over columns 11 and 12 -> bend at x 11150 -> 11148, the TEST wire of column 13. Output 9836 = V 21914 = V 24443 (row 14495 over column 1).
  - It clears the ring latches 0 and 1, the start-up ring, the divider, and holds the CAS loop.
  - **TEST rests high on the board, so on a CoCo 3 the RESET pin never stops the clocks.** The 1987 has the same gate (OR2 9 11258). E and Q and RAM refresh go on through a reset.
- **The position in the line: reset through two flip-flops.** Column 2 9390-9840 (upside down): data 9769 = reset, clock 9804 = V 22522 = NOT CK/16, output 9426 -> V 23206 -> column 2 11130-11590: data 11203, clock 11169 = NOR2 column 2 10993 (CK/32, NOT CK/16), output 11549 -> V 22835 -> 14554 -> V 21730 -> 15247 -> V 19812 -> 15701 -> V 18797 -> 15733 -> V 17632 -> 15977 -> 15970 over column 8 -> V 15389 -> 16319 over column 9 -> V 14896 -> 16249 -> V 14381 -> 16387 -> 16420 over column 11 -> V 12117 -> 16480 -> V 10824 -> 16614 -> V 9562 -> 17031 -> V 8515; V 5599.
  - It holds the line counter (column 3 14560, input 14554), the sync latch, the burst window, the picture latch and its two start flip-flops. The blanking latch is the same circuit beside it; its clear pin was not followed separately (READ since, 2026-12-25: 17098, the same reset wire; see "SECOND BLOCK OF THE NETLIST").
  - **Why:** the divider runs on, but the picture must start on the right half of CK/32 (video and processor take turns). The second flip-flop steps only when CK/16 rises while CK/32 is low, once in 32 crystal clocks. Proved: the line logic is let go at one fixed point of the divider, whenever RESET is released.
  - The 1987 has no such circuit in its line logic as read: there the position in the line is made of the divider's own last stages.
  - INFERRED: the edge of the clock pin (rising, like column 3 14725 on the same wire).

**Reset does not touch** the palette, the mapper registers, or (TEST high) the divider. What they hold at power-on cannot be read from a die.

**Also closed:** the timer's slow clock was still marked as not followed in `cpp/`. It is followed (see "To the timer": V 9596 -> column 13 11685 -> V 10182 -> column 13 13999 -> V 7823). For the 1987 see "WHAT RESET CLEARS ON THE 1987".

## WHICH LEVEL OF THE SWITCHES PICKS WHICH SIDE (both chips, 2026-12-25)
`tools/muxsim86.py`: both selector cells of the 1986 as transistor lists, every input state simulated. Output right, no float, no short.

**Two-way switch (type 150), column 9 15745-15955, the mapper's A13 switch.** N strip from the select end: select inverter; series pair **select (15792) and pin +35 (15812)**; output node; series pair pin +140 (15846) and NOT select (15862); output inverter (15922). **Select 1 passes +35, the pin beside the select; select 0 passes +140.** The rule was used before from the notes on types 150 and 162; now it is on record for a named copy.

**Four-way selector (type 56), column 17 16201-16633, pin offsets from the S1 end.**
- First stage, two inverting switches: S1 = 1 passes +35 and +140, S1 = 0 passes +105 and +175.
- Second stage: P gates 16490, 16510, 16545, 16565, N gates 16477, 16493, 16530, 16568, then the S2 inverter (16597). S2's poly runs up to the P gate 16565, so its partner 16545 passes at **S2 = 0**: that is the second switch, +140 / +175. The first switch (+35 / +105) goes over row 16292 to a via at x 6017, down x 6022 in metal 1, to the contact beside P gate 16490, and passes at **S2 = 1**.
- The same metal in three more copies (17 15214 upside down, 15 21293, 14 19410). In 14 19410 the wire down x 9512 is in the open.

**What it settles**

| Switches | Select | Pin beside the select, passes at 1 | Was |
|---|---|---|---|
| 1986 RAM address, nine | S2 = NOT CK/16 | processor +35 / +105 | by use |
| 1986 mapper on / off, six | 1 = off (NAND2 15 20981) | "off" inputs | by use |
| 1986 mapper register number, four | 1 = FFA0-FFAF | A0-A3 | by use |
| 1986 start address A9-A15, seven | NOT COCO | FF9D / FF9E latches | by use |
| 1986 palette address (bit 0: 15383 beside 15418) | 1 = FFB0-FFBF | A0 | by use |
| 1987 mapper, ten (24 14348: 14403 beside 14368; 23 13534: 13704 / 13739; 24 14032: 14192 / 14228; 23 16570: 16741 / 16776; 23 13324: 13495 / 13529 ...) | 1 = FFA0-FFAF, 1 = off | A0-A3, "off" inputs | by use |
| 1987 palette address (4 9068: 9113 beside 9078; 0 9396, 0 9606, 0 9186) | 1 = processor | A0-A3 | by use |

**All were as assumed; no model changed.** Left by use: that the arrays give back a bit as it was written, and one inversion before the 1987's palette address. **(Both READ since, last sections.)**

## THE OLD RED DRIVER IS FOUND ON THE 1986 (2026-12-25)
`gime_oldborder` in `verilog/gime_border.v`. `check_border.py` proves all the border colours with no input left by use (four broken copies fail); `check_border87.py` now proves red equal on both chips too.

**Why it was missed.** The via at (12009, 13727) looked like the end of the wire. The row goes on. Its next via, (13228, 13730), lies at the edge of the band of w1s that was drawn sideways (y 13703-14003), where two photos are laid over each other. In the raw frame 7,202 (`tools/rawview50.py w1s 13230,13760`) it is plain. The far end stood in these notes as a trap: "13976 only passes over the buffer (it belongs to column 8 19426)".

**The wire, from the two red selectors back:** column 12 13483 = 13727 -> V 13228 -> 13976 over column 10 -> V 14316 -> 14083 over column 9 -> V 16300 -> 19426 = output of the inverter column 8 19462. Low = red.

| Gate | Inputs | Output |
|---|---|---|
| inverter column 8 | 19462 <- V 17093 (upper piece) <- 19743 | 19426 |
| NAND2 column 8 | 19706, 19775 | 19743 |
| NAND4 column 8 | 19496 = CSS, 19531 = NOT GM1 (V 15946), 19566 = GM2, 19600 = NOT A/G (V 17060) | 19635 -> V 17122 -> 19706 |
| NAND2 column 7 | 19812 = A/G (V 18413), 19882 = CSS (V 17741) | 19846 -> bend x 17093 -> 19775 |

- Red = CSS AND (A/G OR (GM2 AND NOT GM1)), as assumed, and the same four NAND gates as the 1987 (which has no inverter behind them).
- **GM2, followed to the wire of the green gates** (V 8421, column 14 5762): 5765 over column 13 -> 5802 over column 12 -> 5808 over column 11 -> bend x 13335 -> 5879 over column 10 -> bend x 14245 -> 5950 over column 9 -> via (16262, 5955) -> V 16262 -> bend at y 8475 -> bend at x 16548 -> jog at y 8680 -> V 16576 -> 19566. From x 15500 on by the whole-chip photo (coordinates there 10 to 30 px off), because the two stitches do not meet.
  - The tracer's "row 8676" is not a wire: it is the jog, cut by the edge of the stitch northW. The nearby via at (16548, 8708) is another wire (row 8500).
- CSS, NOT GM1, NOT A/G and A/G carry names from the letter and colour gates read earlier (see "CSS route", "NOT GM1", "P = NOT A/G").
- Trap: V 17093 is two wires in one track, 19450-19746 and the bend 19775-19846.
- The selectors' senses are read as well: select NOT COCO beside the FF9A input (13624 / 13589; column 11 5878 / 5843), see "WHICH LEVEL OF THE SWITCHES PICKS WHICH SIDE".

## WHAT RESET CLEARS ON THE 1987 (2026-12-25)
The wire itself was followed before ("ONE RESET WIRE, 1987", "THE CLEAR LINE IS THE CHIP'S RESET"). New: latch by latch, the source of the divider's clear, and the colour phase latches.

- **All 133 latches with a clear pin (types 85, 90, 149) have their own contact on the clear row.** Rows from the cell's top: type 85 +127 (flipped +194), type 90 +183 (flipped +134), type 149 +122. Each one looked at in the metal photo. Every one of these rows belongs to the reset wire's branches, but two. The branches were joined with the tracer's pieces and the joints listed in the earlier entries; two more joints seen in the photo: the staircase (12125, 7961) -> (12102, 8030) and the bend (10636, 3285) -> (10625, 3317).
  - So every register FF90 to FF9F, the FF22 copy, the timer bytes and the eight latches between RAM and processor (type 149) start at 0.
- **The other two are the start-up ring's latches, 13 9908 and 13 10222.** Their clear is the divider's clear:
  - OR2 9 11258 (reset, TEST), output 11275 -> V 16538 -> 10124 over column 9 -> V 17509 -> 9739 over column 10 -> V 18363 -> 10297 over column 11 (clear of 11 10072) -> V 19185 -> 10437 over column 12 (clear of 12 10212) -> V 20359. From there 11378 (13 11154), 10400 (13 10222), 10087 (13 9908), and up: V 20362 -> step left-right at y 9805 -> V 20388 -> 9703 (13 9478) -> **hidden step under row 9600** to V 20372 -> step at y 8165 -> V 20397: the divider stages, and 7331, the CAS loop.
  - **The model was wrong here:** it cleared the CAS loop with plain reset. As on the 1986, RESET on a CoCo 3 (TEST high) stops neither the clocks nor RAS and CAS. `cpp/resetcheck.cc` counts them with RESET held.
  - **FALSE JOIN: net n85725 is two wires.** At the staircase y 9730-9870 every track steps one place to the left, and the tracer went straight on. The clear is V 20359-20362 below it and V 20388 above; the crystal clock (output 9669 of inverter 12 9650) is V 20418 above and V 20388-20391 below: pins 9810 (13 9478), 10123, 10472, 11240.
- **The eight colour phase latches cannot be cleared: they have no clear transistor.** Column 8 8408 (type 328 + 434) beside latch 13 9908 in the acid photo: the core has four gates in a row (data, clock, clock, feedback) where the ordinary latch has a fifth, and only the pins data, two clocks and two outputs. The 1986 uses the ordinary latch there with the clear tied off. Same behaviour, smaller cell.
- **No counterpart of the 1986's two reset flip-flops** ahead of the line logic: on the 1987 the line logic hangs on the plain reset wire, and the first bits of the position in the line are the divider's own, h0 on the divider's clear, h1 and h2 on reset or line end.

## A BIT COMES OUT OF THE MEMORIES AS IT WAS WRITTEN (both chips, 2026-12-25)
- `tools/arraysim.py` (transistor list of one bit, both values). Closes "sense of the array's outputs" for the mapper and the palette. The models had it right.
- **The two arrays are the same block on both chips, turned by 90 degrees: 1986 y = 1987 x - 96, 1986 x = 1987 y + 7820** (upper array). So the 1987's transistors can be read against the 1986's 50x metal. In that overlay the metal sits 5 to 8 px lower than the acid contacts. 1987 positions below, second bit row (y 9380-9520, pitch 140), means of five bit rows and of 32 cell pairs.
- **Write:** processor data -> gate y 9433 of the upper three-state driver (x 4400-4625) -> output row 9398 -> via (4598,9407) -> row 9405 = upper bit line = NOT data.
- **Cell (six transistors, pitch 188 in x, mirrored in pairs):** access gate x 4912. Contact 9417 -> via (4903,9406) -> upper line. Contact 9471 -> via (4903,9457) -> row 9460 = lower line. The gate strip y 9396 of the top node goes to contact (4993,9464), the bottom node; the strip y 9493 of the bottom node goes to (5017,9424), the top node. So the two nodes are always opposite: top = NOT data, bottom = data.
- **Read:** lower line -> via (7906,9453) -> contact 7940 -> gates 9493-9497 -> contact 7992 -> gates 9396 -> row 9412 -> output (8398,9413). Two inversions, so output = lower line = data.
- **Not settled, and not needed for the sense:**
  - Row 9497 crosses all cells without a via in any, and ends after the last one. The lower write driver's row 9513 runs into it at x 4800. How that driver reaches the lower line (row 9460) is not seen; by its gate it carries the data upright, which agrees.
  - Whether the block at x 4780-4850 (gates y 9442, 9472) charges both lines or only the lower one.
  - The read-back driver: three-state, two inversions from contact (4170,9480), but that contact's way to a bit line is not followed. By use a PEEK returns what was written.

## THE INVERSION BEFORE THE 1987'S PALETTE ADDRESS IS THE FLIP-FLOP'S INVERSE OUTPUT (2026-12-25)
- **All four colour flip-flops send out the pin 489 px after their data pin:** 5 5218: 5308 -> 5797. 0 7940: 8032 -> 8520. 0 8568: 8659 -> 9148. 2 6718: 6809 -> 7299.
- **That pin is the inverse output**, shown without the transistors: seven flip-flops of the same cell (7 5166, 8 6004, 10 6212, 10 6718, 16 15986, 21 15744, 25 15220) have it tied to their own data pin, and they are toggling stages of dividers and counters. With the true output they would never move. The same +489 was in the pin list of the line counter.
- So inverted colour bits -> stored -> inverse output -> upright at the switch. The other input of each switch is the CPU address upright (rows 14403 and 14018 are A0 and A2 of the proved register decoders), and both inputs go through the same cell. `gime87_paladr.v` had the inversion in the right place.

## WHAT THE 1987's BORDER SELECT SWITCHES, AND ITS SENSES (2026-12-25)
Closes the inferred senses in `gime87_step.v` and `gime87_xcount.v`, and corrects one wire of the model.
- **"PH" was the name of two wires.** V 14112 = PH, the picture/border latch 24 16792. V 14113 = PH taken over by the flip-flop 36 15578 on crystal/16, one count later. Both end at x 14112, in two capped vias at y 15798 and 15833 with a clear gap (photo). The tracer joins them there.
  - **PH itself (V 14112):** the interrupt D3, OR2 8 11396 for the border colour, and the data of 36 15578.
  - **The late one:** 16075 of 36 15578 -> V 20153 -> 16179 -> V 19333 -> 16808 (switch 34 16660), 17473 -> V 19346 -> 17960 over 34 -> V 18915 -> 17890 over 33 -> V 17939 -> 15831 -> V 17184 -> 16529 -> V 16453 -> 15832 -> V 15652 -> 15343 -> 15274 -> V 14113 -> 15798. So the load select of all 16 address stages, as modelled, **and the inverter 30 14602 = the row counter's load, which the model had on PH itself.** Corrected in `gime87_top.v`. The crossings of columns 28 to 34 are passed at pins of the load selects, which have no other driver.
- **The output of 36 15578 is the true one.** Mean of eight copies of this cell end: two output inverters, rows +18 (pin +35) and +78 (pin +70). The gate of the first also feeds a small inverter (N gate +115, P gate +122), and that one's output is the gate of the second. So +35 = inverse, +70 = true. 34 16078 uses +35 behind an inverting switch, 36 15578 uses +70 with PH straight on the data gate. Select = PH, high in the border.
- **The clear drives +35 low, so +70 goes HIGH: reset sets the border select.** The model cleared it. The border latch itself goes to "border" on reset too, so the two agree now. No visible effect: PH is high then and is taken over within one count.
- **The switch 34 16660, read gate by gate** (acid photo of this copy). Pins 16703 = A, 16773 = B, 16808 = S.
  - N from the top: GND 16676, A 16693, x 16713, out 16729, S 16745, B 16762, GND 16779, S 16795, NOT S 16810. The gate at 16745 is the same piece of poly as S (it loops round on the left at x 19010). P: A, S, out, x, B, VDD, S, NOT S. x (contact (19077,16720)) is the gate in series with A on the N side.
  - So S = 1 passes B = vertical sync, S = 0 passes A = the end of row. Vertical sync is high from the last line to line 1 (its latch, "THE 1987 END OF FRAME").
- **The start of the offset counter's load:** 8 4818 is the core of the counters' flip-flop: from the data pin 5238 the clear lies at -210 (5028) and the output at -420 (4818), the place of the TRUE output (the inverse is at -489). NAND2 8 6824 is high for a start, the buffer 5 8918 has two stages, and select 1 = load is read in the cell. So high = start all the way.
- **SAM number 3:** mean of the four copies of the number decoder. Numbers 2 and 3 are two NAND3s back to back on one ground contact. They share one gate line. The outer gate of one has its contact on row +195, number 2's own row. So number 3 = NOT(enable AND A1 AND NOT number 2) is supported; with A0 in that place the function would be the same.
- **50 Hz gate 19 15742:** all seven inputs are followed since "THE 1987 END OF FRAME"; the label had stayed.
- **Left:** the metal joints inside the six border colour cells (`gime87_border.v`). **(READ since, next section.)**

## THE BORDER COLOUR CELL IS READ, TRANSISTOR BY TRANSISTOR (1987, 2026-12-25)
- `tools/bordercell87.py`: all 37 transistors, 64 input states, no float, no short. `gime87_border.v` rewritten to that form. Mean of the six copies (acid match 0.67 to 0.78). Rows from the select end.
- **Three inverting switches, then blanking:**
  - m1 = NOT(CoCo mode ? CoCo 1/2 colour : FF9A), rows 31-143. m2 = NOT palette, the same switch with the palette on both inputs, rows 143-250.
  - z = NOT(border ? m1 : m2), rows 250-360.
  - NOT blank = inverter, gate row 490 (N) and 485 (P). nn = NAND2(z, NOT blank), rows 420-472. Output = NOT nn, rows 530-581, on row +575.
- **What the old reading had wrong:** it took rows 415-515 as one AND-OR-INVERT gate with ground at 507 and the output at 498. A bar of metal at 507 joins those two contacts, so they are one node: the output of the blank inverter. Supply contacts of this cell sit on the outer side of each strip, signals on the inner side; that fits everywhere.
- **Metal joints:** m1 leaves by row 92 to a via at the right edge and comes down there to the gates 285 / 296. The first border gate (265, left) and the last (344, right) are joined by row 299. z goes from its contact 354 down the left edge to 432. The bar 387 joins the two halves of NOT border, which goes up to gate 350. Seen in the mean metal picture. Of the short links in the middle (NOT blank up to its NAND gate 458, nn down to the output gates 548 / 557) only the ends are clear.
  - No other way round works: with blank on 458 and nn on 490 the cell would show colour only while blanked.
- **So the cell's output is the colour UPRIGHT, 0 when blanked.** Agrees with the composite circuit, which takes the same six wires as D0-D5 and finds hue 0 when all four low ones are 0. The strong drivers (156, 154) invert once, so the pads get the inverted colour; the pads turn it round again ("THE ANALOG PADS ARE READ").

## THE PALETTE MARK ON THE RULER: THE TWO EXTRA DOTS ARE THE STRIPE BESIDE IT (2026-12-25)
- **Open point closed:** Daniel Spears (gime-data, GPALGAP5, 1987) saw the old colour for 5.8-6.7 dots on a slow palette write; the gates give 4. The write is not late.
- **Why:** his picture is a ruler, 2 dots white (palette 1), 2 dots black. The write goes to palette 1, still white. The mark starts right after a white stripe, so stripe and mark are one solid white piece: 2 + 4 = 6 dots. The mark moves in steps of 16 dots and the ruler repeats every 4, so it is the same on every line.
- **At 1.79 MHz it does not happen:** there the mark starts right after a black stripe. Q rises at clock 14 of the count when fast and at 18 when slow, 4 clocks = 2 dots apart = half a ruler period.
- **The model** (`cpp/examples/ruler.txt`), in dots:

| Access | Seen, left to right | Dark stripe to dark stripe, model | Same, photo |
|---|---|---|---|
| write, 0.89 MHz | white 2 + 4, yellow 8 | 16 | 15.8 (median) |
| read, 0.89 MHz | white stripe 2, green 12 | 16 | 15.8, white sliver on the left, none on the right |
| write, 1.79 MHz | white 2, yellow 4 | 8 | 8.0 |
| read, 1.79 MHz | green 6 | 8 | 8, dark on both sides |

- **Where the colour changes, from his photos** (`tools/palmark87.py`; blur fitted, counted from the middle of the last dark stripe):
  - Slow: fits best at 7 to 8, model 7. A write 2 dots late would be 9: clearly worse.
  - Fast: 3 to 5 fit about equally, model 3. The photo smears colour over about 5 dots, so this one is weak. A delay of up to a dot is not excluded at either speed.
- His figure for the whole slow write mark is 12-13; by this it is 14 with the stripe, 12 without.
- **Bonus:** the start and end of all four marks fall on the right side of the right stripe. That is a check of E and Q against the picture dots on a real chip, at both speeds.

## WHICH COMES FIRST AT THE FIRST PICTURE LINE (1986, 2026-12-25)
- **The question:** the strobe V 7307 = V 17501 does two things at once: it clocks the row step, and it ends the border and with it the load of the start address. If the load lets go first, the first row of a CoCo 1/2 text screen is skipped. The model had the right order by use only (`late`).
- **Answer from the die: the load lets go last,** by a factor of 1.6 to 3.4 in delay (`tools/racepath86.py`). An estimate from lengths and widths, not a measurement of time.
  - **The load's way is one gate on a huge wire.** The latch output (column 6 9328-9654) goes down to 21203, across the chip and back up to the counter: 41,227 px on the main route alone, about 10 mm on a 6 mm die, and 32 gates in the 16 stages. Branches not counted.
  - **Its driver is an ordinary gate,** no buffer: two N transistors in series, 70 px wide, as strong as one of 35. The inverter that drives the row step has 47 (acid photo).
  - **The step's way has more stages but short wires:** flip-flop, inverter 17 10303, clock gates, the stages' own clock inverters; 16,092 px in all.
  - **The unknown was swept:** how many px of wire one transistor gate counts for, 0 to 800. The order never changes.
- The wire out to the latch (21,123 px) is the same wire as the step's clock, so it slows both alike. Its resistance is neglected; it would only delay the load further.
- **Left:** by how many nanoseconds. In the model it is one crystal clock (35 ns); the real one is probably shorter. Nothing in the picture depends on it.

## THE 1987's PALETTE OUTPUTS, FROM THE MEMORY TO THE BORDER CELLS (2026-12-25)
- **All six wires followed at both ends.** Tracer, with every doubtful corner looked at in the metal photo. A border cell's palette pins are at start +160 and +195, joined by a short wire outside the cell.

| Memory output | Data pin of flip-flop | True output -> border cell | Colour bit |
|---|---|---|---|
| 9345 -> 9323 over 0 -> 9360 -> V 10090 -> 9604 over 1 -> V 10822 -> 9532 | 2 9110 | 9113 -> V 11506 -> 9288 over 3 -> V 11933 -> under row 9393 -> V 11960 -> 9533 over 4 -> 5 9237 | R high |
| 9485 -> 9533 over 0 -> V 10060 -> 9706 | 2 9616 | 10126 -> V 11537 -> 9916 over 3 -> V 11960 -> 9602 over 4 -> V 12868 -> 5 10004 | G high |
| 9625 -> 9705 over 0 -> V 9764 -> 9323 | 1 9232 | 9742 -> V 10758 -> 9812 over 2, 3, 4 -> V 12784 -> 9322 -> 9287 over 5 -> V 13560 -> 9951 over 6 -> V 14718 -> 7 9406 | B high |
| 9765 -> 9745 -> V 9294 -> 9498 over 0, 1 -> V 10788 -> 9777 over 2 -> V 11560 -> 9531 | 3 9530 | 9951 -> x 11985 (metal 2) -> 9847 over 4 -> V 13016 -> V 13000 -> 10160 over 5 -> V 14045 -> 6 10772 | R low |
| 9905 -> 9883 over 0 -> V 9791 -> 8380 over 1 -> 8450 | 2 8360 | 8867 -> 8904 over 3 -> 8869 over 4 -> V 12875 -> 8450 -> 5 8224 | G low |
| 10043 -> 9972 over 0 -> V 9825 -> 9043 -> V 10090 -> 9148 | 1 8726 | 8727 -> 8731 over 2 -> 8624 over 3 -> V 12296 -> 8450 over 4 -> 8414 over 5 -> V 13721 -> 6 8114 | B low |

- **The memory's rows from top to bottom are R1 G1 B1 R0 G0 B0, the documented order and the 1986's.** The cells were given their colours earlier from their other end, by FF9A's data bits and the pads. So the two ends check each other.
- **No inversion on the way:** the memory gives the bit as written, the flip-flops send their true outputs, the border cell passes the colour upright.
- **Reset of the sixth, 3 9530:** 9742 -> V 12102 -> 8554 over 3 -> V 11409 -> 8659 over 2 -> V 10613, the chip reset. All six have it.
- **False joins the tracer makes here:** 9846 over column 5 to V 13504, and 10160 over column 6 to V 14416. In both cases the wire already ends at a via before the cell, and the row on the far side is another wire.
- **Left:** the processor's side of the array, that is which data line enters which row. By the colour order it must be D5 at the top. **(READ since, it is D5, next sections.)**

## THE ANALOG PADS ARE READ: three equal switches, three unequal resistors (1987, 2026-12-25)
R, G, B and CVIDEO are one circuit, copied four times. Coordinates are for CVIDEO; R is -4674 in x, G -3081, B -1541. Read on the median of the four copies and checked on single ones.
- **The circuit:** each of the three inputs drives a pair of switches, one in the block on the die edge side of the bond pad (y 380-660), one in the block on the core side (y 1510-2000). The pair shares one output wire, so it is an inverter. From there one resistor goes to the bond pad. The three resistors meet at the pad metal.
- **So the level is a weighted mean:** each input pulls its resistor to one supply or the other, and counts by the resistor's conductance.
- **The switches are equal,** 4 gate stripes per input on the core side (three rings per half, the centre input has the top ring of both), 2 on the edge side. That is why the 1986 notes found equal transistors and no weights.
- **The resistors** are long devices with their gate plate tied to a supply by metal, so always on:

| input | resistor | plate | width / length | contacts to the pad |
|---|---|---|---|---|
| left = a | A | x 16355-16403, y 1370-1442 | 56.6 / 54.5 = 1.04 | right side |
| centre = b | B | x 17403-17450, y 1085-1222 | 56.3 / 145.6 = 0.39 | bottom |
| right = c | C | x 17438-17487, y 1305-1395 | 80.4 / 55.5 = 1.45 | left side |

- **Against Luc Dion's composite levels** (`tools/padlevels.py`), steps sync-black, black-1, 1-2, 2-3 in % of the whole: drawn sizes 36.1, 13.5, 14.3, 36.1 (measured again the same day, first 37.5, 11.1, 13.9, 37.5 from widths taken too narrow); measured 1987 34.1, 14.8, 17.0, 34.1; an even 4 : 2 : 1 would be 28.6, 14.3, 28.6, 28.6. **So the small step from colour 16 to 32 is in the chip,** not in the board: C is only 1.4 times A, not twice.
- **Not exact:** weights 3.7 : 2.7 : 1 drawn, 3.5 : 2.3 : 1 measured. Plate edges are good to about 10 %, a transistor is not a straight resistor, and the switches' own resistance and the board's load are not counted.
- **R, G and B:** the high bit drives centre and right together (B + C), the low bit the left (A). Expected levels 0, 36, 64, 100 % from the drawn sizes, or 0, 34, 66, 100 % with Luc's composite weights. **So nearly even steps, INFERRED;** nobody has measured these pins that we know of.
- **Polarity:** the strong drivers invert and the pad inverter turns it back, so colour 3 is the high level. Which of the two blocks is P is not read; the other way round would show a negative picture.
- **Routes, centre and right cross once:** B's lower metal comes down x 17558 to y 1430, passes left under C's upper metal at y 1402-1433, down x 17525, left at y 1470-1500 and down x 17460 to the top ring. C's upper metal comes down x 17530, takes C at the vias (17490, 1423 / 1450), and goes through the vias (17560, 1447 / 1475) to the lower metal, left at y 1505-1535 and down x 17492 to the lower two rings.
- **Trap:** in the metal photo this looks like two nested bends without a crossing, which gives C to the centre input and contradicts the edge side block. The second acid photo (a2) shows the print of the lower metal: the piece from x 17558 to x 17525 is one shape. The edge side block has no such crossing: row 557 (centre) -> V 17505 -> B, row 490 right (right) -> V 17540 -> C, row 490 left -> V 16340 -> A.
- **Not read:** which supply each gate plate and each block has. **The 1986:** next section.

## THE 1986's ANALOG PADS HAVE THE SAME THREE RESISTORS (2026-12-25)
The pads lie outside the cell stitches. `tools/padstitch86.py R|G|B|V` puts one together from the raw 50x frames (columns 0-6 of the raster); the plates and contact boxes were measured in the acid2 photo, median of the four pads. Same method on the 1987 (acid photo a5).

| resistor | 1986 width / length | 1987 width / length |
|---|---|---|
| A (input a) | 60.8 / 57.6 = 1.06 | 56.6 / 54.5 = 1.04 |
| B (input b) | 60.4 / 148.8 = 0.41 | 56.3 / 145.6 = 0.39 |
| C (input c) | 86.5 / 63.2 = 1.37 | 80.4 / 55.5 = 1.45 |

- **Same layout, turned by a quarter:** A alone on one side of the bond pad, B and C on the other, the same contacts (2, 2 and 3), the same gate bar across B, the same knot of wires beside C. So one drawing for both chips; the size differences are within what the edges allow. CVIDEO's A is at about (26520, 16825), B (26770, 17848), C (26575, 17880).
- **Inputs by the matching layout, not followed again** on the 1986. The measured order c > a > b agrees.
- **What it explains:** a small step from colour 16 to 32 on both chips: 11 to 14 % of the whole as drawn, against 29 % for an even 4 : 2 : 1.
- **What it does NOT explain:** why Luc's two chips differ in that step, 23 % on the 1986 and 17 % on the 1987. The drawing is the same, so that is manufacture, supply or board. This step is C minus A, a small difference of two large numbers: 10 % more or less on one resistor moves it by about 5 % of the whole.
- **Correction:** the page said for about an hour that slightly different resistors on the 1986 would explain the difference between the chips. They are not different.

## THE 1987's MEMORIES: WHICH DATA LINE IS WHICH ROW (2026-12-25)
All vias below seen in the metal photo.
- **The processor's data wires** pass left of the two arrays: D0 V 3843, D1 3815, D2 3788, D3 3759, D4 3730, D5 3702, D6 3674, D7 3646. The port's exits D2 to D6 (9605, 9984, 10364, 10744, 11124) are seen meeting them.
- **Palette (upper array), top to bottom:** 9277 = D5, 9417 = D4, 9557 = D3, 9697 = D2, 9836 = D1, 9977 = D0. With the output table above: D5 to D0 = R1 G1 B1 R0 G0 B0, the documented register. So a palette write is followed from the data pins to the R, G and B pins.
- **Mapper (lower array), the same thing mirrored:** 10329 = D0, 10469 = D1, 10608 = D2, 10748 = D3, 10888 = D4, 11027 = D5. That the lower array is the mapper is now read, no longer "by elimination".
- **The mapper's outputs** leave at the lower right corner as a staircase, the top row to the right:

| Row out | Way | Switch | Address bit |
|---|---|---|---|
| D0, 10362 | V 8678 -> 12359 -> V 10391 | 24 13626 | A13 |
| D1, 10500 | V 8328 -> 12747 -> V 9399 | 23 13324 | A14 |
| D2, 10640 | V 8293 -> 12878 -> V 9258 | 23 13882 | A15 |
| D3, 10780 | V 8258 -> 12844 -> V 8616 | 22 13324 | **A16** |
| D4, 10920 | V 8237 -> V 8224 -> 12258 -> V 10427 | 24 13334 | **A17** |
| D5, 11060 | V 8188 -> 12556 -> V 8651 | 22 13858 | **A18** |

- **Checks:** A13 to A15 were known from the processor's side of their switches, and D0 to D2 land on them in order. A17 is known from its other end: output 13355 of 24 13334 -> V 11435 -> 13669 -> V 11900 -> 19535 = pin +126 of the Z8 selector 26 19408, named A17 long before. The outputs of the A16 and A18 switches are not followed that far.
- Inside the crowded right edge (x 8250 to 8340) the staircase is read from the steps of its vias; that part is the least clear.

## THE ROW STEP SEES FIELD SYNC AS IT WAS: AN ASSUMPTION SETTLED BY A MEASUREMENT (1987, 2026-12-25)
- **The question** (`strobe_d` in `gime87_top.v`): one wire, signal E, opens the field sync latch (22 17522) and clocks the row step (34 16078), which takes vertical sync as its data in the border. Does the step see the old state of the latch or the new one?
- **Nothing else depends on it.** The border reaches the step and the load select through 36 15578, a count (16 crystal clocks) late.
- **What it changes:** the last step of field sync takes FF9D / FF9E for the next picture. Old state: that is the strobe that ends sync, 4 lines = 456 cycles after its start. New state: one line sooner.
- **Measured by Luc Dion on a 1987** (gime-measurements section 4): last FF9D write still taken 452 cycles after waking on field sync.
- **The model, by search over the write's time:** 453 with the old state, 339 with the new one. (Its zero is known to a few cycles only; a line is 114.) **So the step sees the old state.** Decided by what a real chip does, not read from the die.
- `check_chip87.py` has the other order as a broken copy; it fails the start address test.
- **Left:** by how much the latch is later. In the model it is one crystal clock.

## THE 1986's A18 TIE: FOUND, THE SAME CELL AS A16 AND A17 (2026-12-25)
- V 16111 does leave column 8. Its row 20403 runs on over the NAND8 to the right and ends in a via at (17029,20403) on V 17029. The tracer had stopped it inside the column.
- V 17029 goes to row 20229 of column 7, a tap strip with ONE contact on the right side where the strip beside it (20195) has two, and a via onto the supply rail in its place. Metal and transistor photo; the same picture as the A17 tie, column 14 row 11422, side by side. (That row was already on the list of supply ties, as the source of V 17029; the link to V 16111 was missing.)
- So with the mapper off, A16, A17 and A18 are all three tied to the supply, read. The same as on the 1987.
- The wire also holds spare inputs of the wide gates on: three in column 8 and row 21590 of column 7.

## THE 1986's TWO RESET FLIP-FLOPS TAKE THEIR DATA ON THE RISING EDGE (2026-12-25)
Column 2 9390-9840 and column 2 11130-11590, transistor and metal photo side by side (`tools/look86.py`). They are the same cell, one the mirror image of the other.
- The clock pin (9804, 11169) is the gate of an inverter at the end of the cell. Its two outer contacts are its output.
- The output runs in metal 1 down the left side (x 22888) to the gate contact at (22888,9728) / (22888,11250). That gate and the data gate beside it are the two N transistors in series that write the first latch.
- So the first latch follows while the clock pin is LOW: data taken on the rising edge. The same picture as column 9 9914. `gime_reset.v` had it right, by likeness only.

## THE FIRST LATCH OF THE COLOUR PHASE LINE OPENS WHILE THE CRYSTAL CLOCK IS HIGH, ON BOTH CHIPS (2026-12-25)
Until now the model assumed it (`gime86_phase`, `open(ck ^ i[0])`). It was right.
- **1986.** Two-phase buffer column 11 6250-6615: input 6473 = the crystal clock, on the gates of the lower five transistor pairs. Their output 6610 = V 13510 is therefore NOT the crystal clock, and it goes up in metal to the gates of the upper five, whose output 6262 = V 13375 is the crystal clock again.
  - First latch column 11 6025: data 6189. The N transistor in series with the data gate has its contact at (12940,6147), the CB pad, joined to row 6122 = V 13375 by its right-hand contact (13112,6148) and the via above it. Its P partner (contact (12830,6128)) is on row 6155.
- **1987.** First latch 8 8687: N enable on row 8900 (contact (15752,8922), via at row 8900), P enable on row 8867. Row 8900 = the upper output of the driver 9 8894-9250, which is the 1986's cell, stage for stage: input 9111 -> lower group -> upper group.
  - Input 9111 -> V 18124 -> 3560 = output of the crystal's input buffer 11 3378 -> V 19311 -> row 9704, where V 20307 arrives as well. So it is the wire that clocks the divider and the ring.
- **On both chips the divider moves when this wire falls** (read before). So a new value of crystal/8 stands for half a clock before the first latch passes it on.
- Burst and picture take the same line, so no colour depended on this.

## THE LAST STAGES OF THE DATA PINS, AND IRQ / FIRQ, READ TO THE PAD ON BOTH CHIPS (2026-12-25)
Closes two inferred items: which pad wire pulls a data pin high, and that IRQ and FIRQ are active low.

**Data pin, inside the slice (1987, median of all eight slices):**
- NAND2 of S and NOT D -> gate contact (3450,8717) of one two-finger inverter -> wire **A**, row 8664. A = S AND NOT D: high when the chip drives a 0.
- NAND2 of S and D -> (3465,8917), inverter -> (3460,8983), a second two-finger inverter -> wire **B**, row 9004. B = NOT (S AND D): low when the chip drives a 1.
- Row 8690 between them is the pin's way in.

**From there to the pad:**

| | A | in | B |
|---|---|---|---|
| 1987, first slice | 8664 -> via (2609,8661) -> (2610,8719) -> V 2548 -> 5646 -> V 2016 -> 5605, through the inner block -> via (1600,5607) -> past the pad -> outer block = **pull-down** | 8691 -> V 2571 -> 5577 | 9006 -> V 2522 -> 5845 -> gate loops of the inner block = **pull-up** |
| 1986, first slice (pad D7, x 13056) | V 16815 -> 2380 -> ... -> 2155 -> V 13500, right block = **pull-down** | V 16787 -> 2410 -> ... -> 2190 -> V 12580 | V 16470 -> 2435 -> ... -> 2230 -> V 12640, left block = **pull-up** |

- The 1986's three wires run side by side the whole way and never change places. Its slice is the 1987's, turned and mirrored; the wires leave it in the mirrored order.

**IRQ and FIRQ, 1986:**
- Driver column 14 3121 (type 158): five transistor pairs side by side, one gate plate, one contact (row 3282 = V 9594). **One stage, so it inverts once.** FIRQ's, 3330, is the same cell.
- IRQ pad (x 10240): V 10675 <- 2225 <- x 11190 <- driver works the right block. The left block's gate wire (x 9815) runs into the wide rail at y 2290.
- FIRQ pad (x 11584), the mirror image: V 11140 <- 2185 <- x 12430 <- driver works the left block; the right block's gate goes over x 12145 to the same rail.
- That rail (y 2290-2730) feeds the right, wide-transistor side of the cell columns: the positive supply. The narrow band below it (2750-2970) feeds the other side. So the tied block is a pull-up that never conducts.
- So: interrupt waiting and enabled -> NAND2 low -> driver high -> pull-down on -> pin low. Active low, open drain, as on the 1987.
- **On the 1986 neighbouring pads are mirror images,** so pull-ups stand next to pull-ups.

## THE START OF VERTICAL BLANKING, GATE BY GATE, AND THE LETTER LEVEL (1986, 2026-12-25)
Closes two inferred items of the model.

**Start of vertical blanking** (row 9033 of the latch column 6 8945-9270):
- V 19451 / 19462 -> 10637 = output of **NAND2 column 5** (rows 10601, 10635, 10671; N in series, P in parallel).
- 10671 -> V 20371 -> 10882 = output of **NAND3 column 5**: 10918 <- V 19823 <- 11057 = inverter of 11095 = **NOT 50 Hz**; 10953 = V 20850 = b2; 10988 = V 20783 = a4. So 60 Hz: **line 260 on** (261 is the last).
- 10603 -> V 20818 -> 11549 = output of **NAND8 column 4** (eight N gates in series, counted on the acid photo): 11585 = a4 (V 20783), 11620 = a0 (V 21860), 11655 = b2 (V 20850), 11690 = a1 (V 21593), 11727 = b1 (V 20718 -> 11582 -> V 19662), 11760 = b0 (V 20409), 11793 and 11828 both = **50 Hz** (V 20948). So 50 Hz: **line 311**. At line 312 the latch holds by itself.
- **Two pairs of vias, one row apart in one track, are each ONE wire here** (50x picture, metal between them): (20945, 11793 / 11828) and (20783, 11445 / 11480). The first is a spare input tied to its neighbour.
- `gime_vcount.v` now has the three gates; the model's result is unchanged (lines 260 and 311 were right).

**Letter level.** S = 1 picks the attribute's foreground bits (read before). The one doubt left was the cell between fg and S, column 4 20649-20850:
- P side, top to bottom: supply, gate A, **contact n1**, gate B, supply, gate n1, **contact n2**, gate B, no contact, gate A, supply, gate n2, output 20835. A = 20659 (fg), B = 20765 (invert).
- So n1 = NAND(A, B), n2 = NOT(n1 AND (A OR B)), S = NOT n2 = **A XOR B**. A NOR at the start would give XNOR; its two P gates would have no contact between them.
- With invert = 0, S = fg. A cleared pixel is background: rows 8-11 are blank and the underline shows, seen by Craig on a 1986.

## OS-9 WINDOW TYPES 5, 6, 7 AND AN OVERLAY WINDOW, BOTH CHIPS (2026-12-25)
`tools/os9win.py`: one disk opens a full screen of type 5 (640 dots, 2 colours), 6 (320, 4) and 7 (640, 4) in turn, then opens and closes an overlay window on the last. The shapes (stripes and chequers one dot wide, bars, frame, lines) can be computed without the chip.
- **All three are right in every dot on both chips** (12, 15 and 23 frames each; the line of text is left out of the comparison).
- One thing was learned from the first run and put into the expected picture: `grfdrv` draws 45 degree lines as stairs. The same rule then held for the other two types and on the 1986.
- **Overlay:** opens over the bars; after it closes the screen equals the one before it in every dot.
- **1986 against 1987:** same number of instructions at 33.8 s (9,410,754); pictures equal after the 8 dots of later sync but for the same 32 border dots as before.
- No change to the chip logic. Still not covered: mouse, floppy writes.

## THE CELLS OF THE 1986 NOBODY NAMED: THE START OF A CELL-BY-CELL NETLIST (2026-12-25)
"Nothing left to read" meant only that the list of known gaps was empty. It is not a netlist. First step towards one: which cells do the notes and the Verilog never name?
- **Tool and list:** `tools/unnamed86.py maps/cells86.csv`. Every logic cell of the 1986 (1631; memories, font ROM, pads and taps left out) with column, y range, type and `named`: 2 = named as a part, 1 = a row of it is mentioned, 0 = nothing found.
- **Counts, first run:** 1069 named (66%), 235 only mentioned, 327 not found at all (20%). (Since then: 1069 / 284 / 278, see the next entry.) 249 of the 327 are under 100 px tall: inverters, buffers and small gates. It is a text search: "named" does not mean proved, and cells known only by their job in a group, or whose top the notes put more than a few px away, are counted as not found.
- **No storage the model does not have was found among them.** The large cells of the storage and selector shapes that the strict count did not find named were matched by hand to parts already read:

| Cells in the map | What they are |
|---|---|
| 0 12104, 2 11817, 3 13216 | E, Q and the speed flip-flop (named from 90 px higher: 0 12012, 2 11728, 3 13125) |
| 2 15014 | divider stage CK/128 |
| 6 15319, 6 19335 | text colour register, bits 0 and 3 |
| 17 7542, 17 9490, 18 8849 | row counter flip-flops (y 8098, 9566, 9317 in the notes) |
| 9 4735 | end-of-line flip-flop 9 4696 |
| 17 15921 | end-of-frame flip-flop |
| 9 11751, 9 13043, 10 11817, 10 12273 | four of the eight 4-to-1 selectors that load the pixel register, by height and by the data wires that enter them (D4-D7: V 14735, 14321, 14607, 14702) |
| 8 10218, 7 11060 | text shifter stages, clocks V 17135 / V 17328 side as their neighbours |
| 11 18851 | a FIRQ flag (11 18670), clear row 19036 = V 13621 = V 13611 |
| 16 18784, 16 19553 | latches D0 and D1 of the 8-bit register in column 16 (18810, 19580) |
| 0 10691, 1 10907 | not storage: (CORRECTED: 0 10691 is the input buffer of the crystal, see the twenty-second block) the strong driver of the Q pin (input 10648, 11102) and a RAM strobe driver (input 11169) |
| 16 6116 | FF90 D5, the IRQ enable (16 6108) |
| 14 9493, 17 13266, 5 14865 | latches 102, 121 (HVEN), 23 |
| 6 19021, 7 19507 | latches 41 and 46, bits 5 and 1 of the character byte |
| 16 17248, 8 19817 | not storage: wide gates of the line counter and of the semigraphics |

- **What this does not show:** that each of those cells is wired as the Verilog says. That needs the connections of every cell, extracted without looking at the Verilog, and then an automatic comparison.
- **Next:** the 78 larger cells with `named` = 0 (done, next entry), then the inverters and small gates by type, then pins and nets per cell.

## THE 78 LARGER UNNAMED CELLS OF THE 1986, LOOKED AT ONE BY ONE (2026-12-25)
Transistor photo of each, and its wires with `tools/cellnets86.py`. No Verilog was changed.
- **24 were in the notes after all,** with a top edge about 10 px above the map's. `tools/unnamed86.py` now allows 16 px: 278 cells not found instead of 327, 54 of them 100 px or taller. (The script reads these notes, so the table below lowers its count to 258 by itself.)
- **Three are not cells:** 8 21759, 12 21814, 19 21806. The photo shows no transistors there. They come from the automatic cell map.
- **Matched, by the shape and by wires already named:**

| Cells | What they are |
|---|---|
| 0 10236, 0 10482 | pad drivers of E (input 10403) and Q (10648) |
| 0 15752 | the AND-OR-INVERT that clocks the screen byte register, p 15755, this 15790, strobe 15824, first 15895, output 15860 |
| 0 17895, 0 18301, 0 20395 | receivers of the pin type, three inverters in a row. 0 20395 is RAM data bit 1 (20425 = the known row 20423); the bits of the other two were not followed |
| 17 3597, 19 20978, 19 21221 | the same type for A2 (V 6825), A6 (V 4213), A4 (21248) |
| 4 18446, 4 18816, 5 15793, 5 17782, 5 19840, 6 18080 | the switchable output ends of the RAM data latches: D6, D5, D7, D2, D1, D4, by their bus rows in the read path table |
| 17 4452, 10 16410 | switchable drivers of the flag reads: FF92 D1 (select V 5201), FF93 (select V 13519) |
| 18 16300, 12 12163, 12 13070 | NAND of three NANDs with an inverter = NOT carry of the address adder: A3, A7 (output 12331), A6 (inputs 13170, 13204, 13240) |
| 12 12966, 12 13314 | two of A6's three NAND2: V 10904 and V 12565; V 11139 and V 12565 |
| 13 18933 | NAND3 in A4's full adder (y = V 11190, z = V 10038) |
| 6 17864 | latch 39, bit 2 of the character byte |
| 18 7993, 18 8237, 18 8482 | load gates of the row counter, shared input V 4664 |
| 17 11660, 17 12952, 17 13080, 18 15847, 13 21097, 13 21410 | clear gates of address counter stages: all of one shape, with the reset line and the load line. By their wires and shape, not pin by pin |

- **(Most of these are settled since, see "GLUED CELLS CUT APART" below.)** **Not matched yet:** 2 21475, 3 21506, 16 21472 (pin-receiver shape, pin not followed), 14 17499, 12 12618, 6 13834, 13 14463, 15 14842, 15 20272, 16 12489, 17 4854, 18 14697, 19 15321. All are gates or buffers by their transistors; none is storage.
- **(The first version of this entry said here that IL1's wire only passes over AND2 12 12479. WRONG, it is IL1's FIRQ gate. See the next entry.)**

## THE SIX FIRQ EVENT GATES OF THE 1986, ALL READ (2026-12-25)
Followed on the metal photo from the event and the enable latch to the clock pin of the flag. Nothing changes in the logic: `gime_irq.v` had it right.

| Bit | Event | Enable latch | AND2 | Output to the flag's clock |
|---|---|---|---|---|
| 0 cartridge | IL0: 5377 -> V 9800 -> 5485 -> V 11332 -> 5593 over column 12 -> V 12427 / V 12412 -> 15864 | 70, 15966 -> V 13167 -> 15931 | **11 15820** | 15827 -> V 13556 -> 15968, flag 10 15935 |
| 1 keyboard | IL1: V 7287 ... V 11377 -> 12508 | 53, 16179 -> V 14379 -> 15758 -> V 13196 -> 15232 -> V 12207 -> 12577 | **12 12479** | 12471 -> V 12235 -> 16908 over column 11 -> V 13379 -> 17608 -> V 13546 -> 17681 over column 10 -> V 14632 -> 17158, flag 9 17224 |
| 2 serial | V 4221 | 54 | 10 14794 | V 13790 -> 14675, flag 10 14064 |
| 3 vertical border | V 13674 (lower) -> 17644 | 61, 18029 -> V 13847 -> 17715 | **10 17608** | 17608 -> V 13718 -> 18098, flag 10 18162 |
| 4 horizontal border | 10552 -> V 12600 / V 12587 -> 18341 | 72, 17607 -> V 12759 (upper) -> 18270 | **11 18260** | 18375 -> V 12609 -> 20016, flag 11 19402 |
| 5 timer | V 12175 | 60, V 13785 | 11 17968 | 18060 -> V 12730 -> 19283, flag 11 18670 |

- **Pins of this AND2 (types 260, 266):** four rows 35 px apart: input, passing wire, input, output, or the mirror image. Checked on 14 19070, already known. The two input contacts are to be looked for beside the first and third rows.
- **Read by use, not seen:** row 16908 crosses the inverter 11 16877 with a gap in the upper metal, x 13012-13080. The same cell type at 9 17020 has the same gap in row 17055, which is one wire by its known users. So a wire crosses this cell type on a lower layer. Without that, flag 9 17224's clock would have no driver.
- **THE CELL MAP GLUES CELLS TOGETHER.** Both cells of map type 50 (10 17613 and 11 15519) are a latch and an AND2, and that hid two of these gates. The map has 81 cells of 300 px or more whose type occurs once or twice; some of them may be glued pairs too **(all looked at since, next entry)**. They must be split before the pins of every cell can be listed by a program.

## GLUED CELLS CUT APART, AND THE LAST UNMATCHED LARGER CELLS OF THE 1986 (2026-12-25)
**The map now has 1674 cells instead of 1631.** 32 entries were two or more cells in one.

- **Why:** the old splitter (`cellsplit86.py`) looked only inside types that occur once. Glued pairs that occur twice got through.
- **Tool:** `tools/glued86.py [out.csv] [min height]` looks for copies of the common small cells inside every tall one, both ways up, with bare field above and below. 109 types against 349 tall cells, 27 seconds. Test: it finds the latch and the AND2 in both cells of type 50.
- **Cuts:** `maps/cuts86.csv`, placed by eye on the transistor photo of the 84 cells of 290 px or more whose type occurs at most twice, and moved to the nearest bare rows. Column 6 16123 and column 17 18293 have no clean bare rows there; the cut is by eye. `parts` = the matching type, 2000 and up = no match, 434 = supply tie strip. `coverage.py` and `unnamed86.py` read the file.
- **Left whole:** flip-flops with their own clock inverter, latches with theirs, wide NANDs, and column 4 12986-13880, a decoder whose gates are joined in polysilicon.
- **What came out: nothing new.** Six of the 75 pieces have no mention the script can find: three supply tie strips or edge pieces, the data bus driver D0 (5 19612, row 19745), and the FIRQ gates 10 17608 and 11 15820 of the last entry. The three alike pieces in column 6 (16188, 16431, 16676) are the byte switches of bits 3, 7 and 6 in `gime_fetch.v`.
- **Not looked at:** glued cells under 290 px, and types that occur three times or more. The tool lists parts in some of those; they look like one standard cell each (latch + clock inverter, inverter + switch).

**The 13 larger cells that were not matched:**

| Cell | What it is | How sure |
|---|---|---|
| 2 21475 | RAMD6's receiver: pad -> V 22816 -> 21710, output 21536 -> V 22485 | wires; the step between the two cells by the pattern of R4 |
| 3 21506 | RAMD7's receiver: pad -> V 21900 -> 21706, output 21532 -> V 21721 -> 18008 | wires |
| 16 21472 | processor A8's receiver, 21499 | already named by row |
| 15 14842 | inverter of processor A3 (V 6858 -> V 8649 -> 14936) | wires |
| 15 20272 | A14's carry AND2 in the video address adder: carry in 20279 = V 7892, carry out 20385 = V 7859 -> V 6327 = A15's carry in. The Q input (20349) was not followed | wires |
| 12 12618 | NAND2 of the carry into A6 (12682 = V 11412) and 12611, output 12647 -> V 12535 -> 13592. By the shape of A7's adder, 12611 is A6's NOT carry; not followed | half by use |
| 17 4854 | inverter of counter bit A6: V 5319 -> 4921, output 4885 -> V 5715 | wires |
| 18 14697 | clock inverter of A4's flip-flop, input 14758 = V 5216 = its clock gate | wires |
| 6 13834 | clock inverter beside a flip-flop, input 13852 <- V 18706 | shape |
| 16 12489 | NAND5 of the register decoders: A5 (V 4157), NOT A6 (V 6765), NOT A7 (V 7292), two more | output not followed |
| 14 17499 | two inverters; one is on V 9056 (h1) -> 17523. V 8899 (17627, the IRQ read select) and the reset wire (17590) cross it | **READ since: input buffer of address pin A12**, see "ELEVENTH BLOCK" |
| 13 14463 | three-input gate beside the set and clear gates 13 14597, on V 10148 and V 9965 | not read |
| 19 15321 | NAND2 on V 3791 (the clock gate of A6's flip-flop), output 15383 -> x 4791 | not read |

- None of them is storage.

## THE CELL-BY-CELL NETLIST OF THE 1986 HAS ITS FIRST BLOCK: THE HORIZONTAL COUNTER (2026-12-25)
**21 cells listed pin by pin, wires from the photos, compared with the hand-read Verilog: equal.** Seven flip-flops and 14 gates. Nothing in the Verilog had to change.

- **Files:** `netlist/hcount86.cells` (kind and pin rows of each cell, and every joint made by eye with its place), `hcount86_wires.csv/.json` (all wires on all 135 cells of columns 13-19, y 16700-20500, made by script), `hcount86.v` (made by script), `check_hcount86.py`.
- **Method:** `tools/netlist86.py` finds the wires on every row of every cell. The kind of a cell and which row is its output come from the transistor photo. `tools/extract86.py` puts the two together and writes the Verilog. `tools/gaps86.py` lists places where the tracer may have lost a wire; each one used was then looked up on the photo.
- **What is proved:** yosys, all inputs: the eight outputs of `gime_hgates` / `gime_hline_gates` / `gime_burst_gates` that decode the counter (start, end, blanking start and end, end of line, count 8, burst open and close). By script: seven stages, D = own inverse, each clocked by the inverse of the one before, one clear (V 4160), clock V 7507. Three broken copies fail.
- **What is not independent:** the kinds and pin rows were entered by me, knowing the earlier reading; the wires are the independent part. 30 joints (listed) were made by eye where the tracer had stopped, looking first where the design needs one.
- **Still inferred:** h6 to column 16 row 18460. 30 px between the vias (6608,18392) and (6643,18463) are hidden under row 18425.
- **A useful check:** "no wire may have two drivers". It caught V 5628 (two wires on one track, cut at 18267) and an inverter entered upside down (17 18246: input 18286, output 18251).
- **No unnamed users in the block:** every other via the script sees on a counter wire in columns 13-19, y 16700-20500, is at a cell already in the notes (nine cells). Pins it misses (weak vias, flip-flop edges) could still hide one.
- **Not in this block's netlist:** the latches after the decoders (picture, outer window, sync, burst), the clear's source, x5's source.

## SECOND BLOCK OF THE NETLIST, 1986: THE LATCHES BEHIND THE COUNTER, ITS CLEAR AND x5'S DRIVER (2026-12-25)
**15 more cells, compared with the hand-read Verilog: equal.** No Verilog changed. With `hcount86` this is the whole horizontal timing, 36 cells.

- **Files:** `netlist/hline86.cells`, `hline86_wires.csv/.json/.cmd`, `hline86.v`, `check_hline86.py`.
- **In it:** the picture latch and its two start flip-flops, the blanking latch, the sync latch, the burst latch (each latch two cross-coupled gates), the end-of-line flip-flop (column 3 14725) with its inverter and the AND2 that makes the counter's clear, the clock buffer 3 15327, the x5 inverter 14 17359.
- **Proved:** each gate equal to its line in `gime_hlatch`, `gime_hsync`, `gime_burst` (yosys, all inputs, feedback wires cut open). The flip-flops' data, clock and reset pins by script. The 13 wires shared with `hcount86` are the same metal in both blocks. Three broken copies fail.
- **NEW, the reset pin of the blanking latch is read:** column 16 row 17098 = the line reset, as the model had assumed. The clock and the reset swap tracks just left of column 16: clock row 17100 -> via (6446,17100) -> via (6440,17171) -> row 17171 -> bend at x 6513 -> 17206 -> pin 17201. Reset row 17205 -> via (6481,17205) -> via (6481,17100) -> row 17100 -> pin 17098.
- **Corrects:** the step in x5's wire called hidden is in plain sight: 17274 -> (8678) -> 17312 -> (8768) -> 17347.
- **Trap:** V 8451 is two wires on one track: 17240 and up, and 17274 down (= V 8442, x5).
- **By eye:** 48 joints and one pin, all listed in the cells file with their places. Most are where one of the four long wires (clock, end of line, clear, reset) crosses a column; there the tracer shows a wire on the same row on both sides. The bends and jogs were looked at.
- **Fixed in `netlist86.py`:** wire names could change from run to run (equal lengths). They are stable now; a few names in `hcount86` changed with it.
- **Not in it:** the two reset flip-flops in column 2, the gates of HRES0 before 14 17359, and where the latches' outputs go.

## THIRD BLOCK OF THE NETLIST, 1986: THE VERTICAL COUNTER, ITS DECODES AND THE FRAME LATCHES (2026-12-25)
`netlist/vcount86.*`, 75 cells: nine counter stages, the end-of-frame flip-flop, all decodes, the lines-per-field decoder, first and last line, end of frame, and the vertical blanking, border and field sync latches. `check_vcount86.py` proves first line, end line, end of frame and the three latches equal to `gime_vcount.v` for every line, setting and state; four broken copies fail.
- **New, seen on `romsram86c`:** the clear of the high five stages is the same wire as the low four's (inferred before). V 19430 -> row 9245 (b2) -> jog at x 20920 -> row 9212 (b3) -> V 21361 -> row 9497 (a0) -> jog at x 24660 -> row 9431 (a2). The clocks of b2, b3, a0 and a2 are seen the same way: each is the inverse output of the stage before.
- **By eye:** 21 joints and 44 pins, listed in the cells file with their places. The untraced photo above y 9509 accounts for many of the pins; most of the rest are two wires ending end to end on one track or on both sides of a cell, which the tracer had made one.
- **Not followed inside:** the lines-per-field decoder (4 12984) is ONE cell here, `dec8`. Which setting drives which output is taken from the hand-read model, so the proof does not test it; the measured line counts do. Its inputs D6 (13506) and D5 (13995) are from the earlier trace of the FF99 latches.
- **Seen again:** the decoder's outputs for LPF = 10 (13297 and 13856) have no user, at 60 Hz and at 50 Hz.
- **Outside wires (joined since, see "FOURTH BLOCK"):** strobe V 17515, reset V 18674, latch reset V 18816, 50 Hz V 20948, the two size bits.
- **Tools:** `netlist86.py` also uses photos that show only part of a tall cell; `extract86.py` writes NOR, AOI21, AOI211 and `dec8`. `hline86_wires` was made again with it, the Verilog of the first two blocks comes out identical.

## FOURTH BLOCK OF THE NETLIST, 1986: THE CLOCK DIVIDER, AND ALL FOUR BLOCKS RUN AS ONE CIRCUIT (2026-12-25)
`netlist/clock86.*`, 39 cells: the divider from crystal/2 to crystal/128 with its gates, the start-up ring (four flip-flops, two latches, the set/reset pair), the load pulse, the reset gate with TEST, the two reset flip-flops, and the way of the picture start strobe to the vertical counter.
- **`check_joined86.py` joins the four blocks (150 cells) and runs them.** Outside there are only the crystal, RESET, TEST, 60/50 Hz, the two size bits and the picture width. Every wire has one driver. 20 wires are named in more than one block; each is checked to be the same metal in both, and no other metal is shared.
- **Run:** 64 cases at once, all 16 settings with 4 random power-on states and moments of RESET, TEST high as on the board, about four frames of half crystal clocks each. All 64 give:
  - 114 counts of 16 crystal clocks per line, sync 10 counts, 263 or 314 lines per frame, field sync 4 lines (these are the measured values);
  - picture heights 192, 199, 225 at 60 Hz and 192, 201, 225 at 50 Hz; with size 10 the border never changes;
  - one load pulse in 8 crystal clocks; CK/64 and CK/128 start again at the same place of every line;
  - the picture starts 28.5 counts after sync, 20.5 in the wide modes (sync begins at count 112.5, the picture at 27 or 19);
  - the picture start falls at one fixed place of crystal/32, whatever the power-on state and the moment of RESET. That is what the two reset flip-flops are for.
  - Four broken copies fail.
- **Not proved by it:** how each kind of cell behaves (which edge a flip-flop takes, which phase opens a ring latch) and the order inside the lines-per-field decoder are put in as read before. All gates have the same delay in the run, so it says nothing about speed.
- **Corrects: vertical blanking lasts 8 lines, not 7.** 260, 261, 0, 0, 1, 2, 3, 4; at 50 Hz from 311. The gates were right in the model, only the notes counted line 0 once.
- **Three places where two wires end face to face on one pin row, found by the shared-metal check:**
  - Row 9836: V 21914 (via (21917,9843)) is the divider's reset from 4 9836. The first-line decode of 3 9836 has its own via at (22415,9845) and goes to 9634. So the open question about V 21914 is gone.
  - Row 9426, column 2: via (22850,9426) = stage a0 of the vertical counter; the reset flip-flop's output leaves by (23225,9426).
  - Row 19923, column 18: via (4773,19923) = clock of h4; the start flip-flop's output runs right to V 5687.
- **By eye:** 30 joints and 10 pins, listed in the cells file. The strobe's way (columns 18 to 6) and the reset's (columns 2 to 9) are followed the whole way.
- **Tools:** `extract86.py` knows OR, a two-way switch, and flip-flops without data pin, without clear, and with outside clock phases.

## FIFTH BLOCK OF THE NETLIST, 1986: THE ROW COUNTER AND THE ROW STEP (2026-12-25)
`netlist/row86.*`, 60 cells: the four counter stages with their set and clear gates, NOT FF9C, the end-of-row decoder, the underline-row decoder, the lines-per-row code (FF98 and the CoCo 1/2 modes), the step flip-flop, load and clear, and sync through its two flip-flops, the TEST switch and the inverter to the counter's clock.
- **`check_row86.py`:** every gate equal to `gime_rowdecode.v`, `gime_rowcount.v` and `gime_lines.v` for all inputs; four broken copies fail. Nothing in the hand-read Verilog had to change.
- **`check_joined86.py` now runs five blocks, 210 cells.** Each of the 64 cases has another mode: all eight FF98 codes and CoCo 1/2 text and graphics (V0-V2 = 0 to 7), with different values in FF9C. On all 33193 picture lines looked at, the counter shows the line of the row it should: rows as high as documented (CoCo 3) and as Luc Dion measured (CoCo 1/2), first row from FF9C, later rows from 0 in CoCo 3 mode and from FF9C in the old modes. Two more broken copies (clear in the old modes too; counter on the wrong clock) fail.
- **So the order within a line, once inferred, comes out of the wiring:** sync's end counts, the picture start takes the row end, sync clears the step.
- **Links to the other blocks:** V 7307 (picture start), V 9596 (sync), reset (V 15637 -> 16878 -> V 14345 -> 16808 -> V 13649 -> 6924 -> V 9021 -> 19648 -> V 6404) by shared metal; border V 18177 -> 20438 by eye, one unbroken row over column 7.
- **Small readings:** the gate for code 010 (16 8102) has five inputs, two of them on counter bit 1 (8202 and 8238, a branch at (6233,8205)). The output of the gate for code 011 (16 7893) is 7922; 7887 is another wire that passes.
- **Where the tracer had joined two wires:** V 6812 at 8866/8900 (L1 above, bit 2 below), V 4764 at 9003/9037 (clear and set of bit 2), V 4730 at 9456/9490 (FF9C bit 2, NOT FF9C bit 0), V 5229 at 9843/9876 (set of bit 0, clear), and the border's V 7584 with the clock V 7507.
- **By eye:** 31 joints and 10 pins, listed in the cells file.
- **Put in, not proved:** when set and clear are both low, clear wins (as in `gime_rowcount.v`). The dot clock comes from outside, four plain rates; its gates are the next block. The register latches are outside too.

## SIXTH BLOCK OF THE NETLIST, 1986: THE MODE GATES AND THE DOT CLOCK (2026-12-25)
`netlist/dot86.*`, 51 cells: from the bits of FF90, FF98, FF99, the FF22 copy and SAM V0 through graphics/text, attributes (CRES0), HRES1 and CRES1 to the three rate selects, the buffered crystal/2, /4 and /8, and the gated dot clock (column 6 14131).
- **`check_dot86.py`:** equal to `gime_mode.v` and `gime_dotclock.v` for all inputs; four broken copies fail. Nothing in the hand-read Verilog had to change. (The A/G input of the NAND3 column 15 10929 makes no difference to HRES1: the gate column 14 11492 covers that case.)
- **`check_joined86.py`: six blocks, 261 cells, and the dot clock no longer comes from outside.** Dot pulses from one picture start to the next are as documented and the same on every line: 912, 456, 228 or 114, i.e. 14.3, 7.16, 3.58 or 1.79 MHz. Covered: CoCo 3 graphics for all HRES with 2, 4 and 16 colours, text with 32/40 and 64/80 columns with and without attributes, CoCo 1/2 text and the eight graphics modes (with FF99 bits 0, 1 and 3 at any value: they do not count there). 128 and 160 bytes per row with 2 colours (1024 and 1280 dots, not documented) get the slowest rate, 114. Two more broken copies fail.
- **CORRECTION in block 5:** the inverter column 15 5025/5060 was written the wrong way round in `row86.cells` (A/G -> NOT A/G). The register latch drives 5025 (V 7894 = V 8362), so 5060 (V 7569, A/G) is the output, as these notes said earlier. The logic is the same; `row86` now takes NOT A/G from outside.
- **The whole cell area is traced in one run now:** `netlist/chip86_wires.*` (about two minutes). Later blocks can use it; no more windows to choose.
- **Two wires on one track, by photo:** V 7950 at 9079/9114 (GM2 above, GM0 below); the 14 MHz select on V 24183 / V 24172 one track beside NOT HRES2 (V 24239); V 24144 ends in a bend at 19656, below 19691 it is RAM data; the wire gate -> dot clock (row 14905) crosses V 20845 and V 21883 without a via.
- **By eye:** 60 joints, 1 cut and 23 pins, listed in the cells file. The link FF99 bit 1 -> column 10 row 13906 -> column 9 and the long way of "CoCo 3 mode" (V 13156 = V 9206) rest on the photo reading in the sections above, the tracer has gaps there.
- **Outside still:** the register latches themselves. `narrow` (HRES0) is a separate input of the run, not tied to FF99's other bits.

## SEVENTH AND EIGHTH BLOCK OF THE NETLIST, 1986: THE VIDEO ADDRESS (2026-12-25)
`netlist/vlow86.*` (109 cells): the FF9F counter with its clock selector, the row start stages A3-A8, the row step and the row length code. `netlist/vhigh86.*` (137 cells): the stages A9-A18 with the switches between FF9D/FF9E and SAM F0-F6, the adder A3-A18, and the switches that put the scan line on A5-A8 in blanking.
- **`check_vlow86.py`, `check_vhigh86.py`:** equal to `gime_vaddr.v`, `gime_vrow.v`, `gime_vsel.v`, `gime_refresh.v`, `gime_vstart.v` and `gime_vsum.v` for all inputs; 6 and 7 broken copies fail. Nothing in the hand-read Verilog had to change.
- **`check_joined86.py`: eight blocks, 507 cells.** Each of the 64 cases gets its own random FF9D, FF9E, FF9F and SAM offset. On all 33,193 picture lines the row start is right: loaded in the border, one row length further at each row end. The FF9F counter steps every 16, 32, 64 or 128 crystal clocks as the row length needs, the address at the pins is row start + counter, and in blanking all 256 refresh rows come by in 16 lines.
- **The lost carry of the 40-byte rows comes out of the wires by itself** (60 times in the run; confirmed on hardware by Luc Dion). The test expects it, and a step of 16 for the undocumented 20-byte rows.
- **New readings:** each set gate of A9-A18 has its own small inverter next to it (the switch or latch gives the bit turned over): 11 20124, 14 17254, 10 19730, the lower end of 12 18958, 13 21550, 13 21235, 13 20179/20215, 12 19250, 10 19381, 10 19778/19809. A3's carry in has a second tie cell, column 18 row 16995 (bend at x 4710 to 17062). A7's NAND of row start and counter is 13 12718 (output 12738 -> V 11631).
- **Two wires on one track or row, by photo:** V 7400 at 8460/8468 (row counter above, counter bit 6 below); V 4669 near 9868 (load of the row counter above, clock of A7 below); V 4178 / V 4724 at the A8 step; V 4780 at 15386/15420 (set of A4 above, FF9E bit 3 below); V 4740 at 16922/16958; row 12751 at x 11645 (A7's gate, and NOT carry of A6).
- **By eye:** 18 of the wires between the blocks have no metal in common in the traces and rest on the routes given in the sections above (scan line b0-b3, counter bits 3, 5, 6, row start A4-A8, the reset, x5, blanking, the load of A3-A8, crystal/16). The run uses all of them, so a wrong one in the address path would show; the reset is the exception, it is low all the time once the chip has started.
- `chip86_wires` now begins at y 2300 (A5's adder is up there).
- **Outside still:** the register latches and the SAM pairs; the nine RAM address selectors behind these pins.

## NINTH AND TENTH BLOCK OF THE NETLIST, 1986: THE REGISTERS, WRITTEN OVER THE DATA BUS (2026-12-25)
`netlist/regsel86.*` (95 cells): the inverted address wires, the number and page decoders, the write gate and clock buffer of each register, the FF22 copy's gate with FF23 bit 2, and twelve SAM bits (V0-V2, F0-F6, R1, TY). `netlist/regs86.*` (105 cells): the 91 latches of FF90-FF9F and the FF22 copy, the TEST gates before FF91 D1 and D2, and the small gates between the latches and the blocks behind them.
- **`check_regsel86.py`:** 14 write clocks with both phases, FF23's clock, the MMU and palette selects and the twelve SAM bits equal to `gime_regsel.v` for all inputs; 8 broken copies fail. Nothing in the hand-read logic had to change.
- **`check_regs86.py`:** each latch hangs on the clock of its own register (both phases, same metal as the clock buffer's), on the one reset wire, and on its own data bit. The bit is known from the bus wire (`cells86/latchbits.json`) in 80 of the 91, the other 11 are by their place in the register. 5 broken copies fail.
- **`check_joined86.py`: ten blocks, 707 cells, and no register input from outside any more.** The run starts at power-on, releases RESET and programs the chip through address, data, E and R/W: 40 accesses, the 64 cases each with their own values. All 91 latches then hold what was written (FF91 D1 and D2 stay 0, TEST is high), and so do R1 and TY; the other SAM bits show in the video address and the old modes. Writes to FF32, FF33, FF96, FF97, FF9B, FFA0, FFB9, FF80 and 1F9C, a write to FF22 while FF23 bit 2 is 0, and a read of FF99 change nothing. Everything the earlier runs checked still holds. 15 broken copies fail.
- **NEW: FF95's clock is followed to its upper four bits** (open since "FF95 D4-D7 found"). Clock: V 8767 -> 5309 -> step x 9800 -> 5345 over 13 -> 5631 over 12 -> V 12142 -> 6054 over 11 -> V 13246 -> 6716 over 10 -> step x 14250 -> 6789 over 9 -> via (15953,6789) -> straight down x 15953 -> V 16128 = latches 47, 48, 42, 35. Other phase: V 9176 -> 5523 over 13 -> 5875 over 12 -> V 12054 -> 6225 over 11 -> V 13188 -> 6823 over 10 and 9 -> via (16135,6824) -> down x 16135 -> row 8570 -> V 16369. The strip x 15510-16300, y 2800-8680 is in no 50x stitch; it was read on the whole-chip photo (`gime86metal.tif`).
- **NEW: FF98 D3 (50 Hz) is followed to the vertical counter** (open since the counter was read): latch 96, row 6882 -> 7025 -> 7100 -> 7312 -> step x 16185 -> row 8555 -> x 16390 -> row 8632 -> via (16525,8632) -> V 16526 -> 9273 over 7 -> V 19248 -> 11093 -> V 20948. True output, so 1 = 50 Hz.
- **NEW: two page gates for FF20-FF2F.** Column 16 12489 (NAND5, "output not followed" before) has its output at 12659 -> V 7230 -> 12835 = the page input of FF22's write gate. The twin 16 12711 (output 12695, V 7873) serves only FF23. The logic is the same.
- **NEW: the cell 13 14463 is F1's set gate** (OAI21: page 14448, number 9 on 14483, output 14518, inverse 14553). It was in the list of cells not read; F1's set side was "by pattern".
- **NEW: the three FFC0 strobes are one wire:** V 8681 -> 13153 -> step x 9098 -> 13189 -> V 10083 -> 14730 over 11 -> 14741 through column 12 -> 14778 -> V 13387 -> V 17037. And FFD0: V 8958 -> x 9845 -> 12525 over 13 -> x 10672 -> 12704 -> V 12265.
- **F0's inverse output:** 18066 over 8, 18067 over 9, row 18516 -> step x 13135 -> 18551 at column 12.
- **CORRECTION: type 336 is a two-stage buffer, not an inverter** (13 15476 before FF9A's clock buffer, 15 13621 before FF9E's): two gates of different width with the supply between them. With an inverter these two registers would be open the wrong way round against the other twelve.
- **CORRECTION: the inverter 17 4854 makes V 5319 (FF9F D4, true) out of V 5715 (the latch's inverse output)**, as for the other bits, not the other way.
- **In the clock buffers** the output next to the input is the inverse phase (one inverter), the far one the true phase (two). All fourteen are used the same way: the latch is open while the write gate is high.
- **Wires the tracer had run together:** NOT E with number 0 (V 7244 / 11208) and with FF90's inverse phase (V 7664, V 8458); FF23's clock with A2 (V 9064 / 9063); number 4 with V2's inverse output (V 7947 at 9918/9951); number 8 with A7 (V 11374); FF9A's phase with FF95's (x 12054 at 6225/6260).
- **Put in, not proved:** FF23's latch (14 12789) has a shape of its own; its polarity is by use. It has no reset, so its first value is open (random in the run).
- **Outside still:** what is behind the other register bits: the memory mapper, interrupts and timer, palette, border and character fetch; the RAM address selectors.

## ELEVENTH BLOCK OF THE NETLIST, 1986: THE RAM ADDRESS PINS, RAS, CAS AND WRITE (2026-12-25)
`netlist/ram86.*`, 55 cells: the nine address selectors Z0-Z8 with their pin drivers, "row or column", who gets the RAM, RAS, CAS and the write enables with their drivers, and the input buffers of the address pins A0-A15.
- **`check_ram86.py`:** equal to `gime_zmux.v`, `gime_ramctl.v` and `gime_colsel` for all inputs; 9 broken copies fail. Nothing in the hand-read logic had to change.
- **`check_joined86.py`: eleven blocks, 762 cells.** While the picture runs, each of the 64 cases gets 243 random processor addresses (read or write, RAM or not). At the pins: the row at RAS and the column all through CAS are right, for the picture (row start + counter, blanking included) and for the processor. RAS is low for 5 crystal clocks, CAS falls 2 clocks after RAS and is low for 3.5: the table of "THE 1986'S RAM CYCLE" comes out of the wires. The picture takes one access every 16 clocks, the processor one every 32, or every 16 with SAM R1 set, and none if the address is not RAM. A write enable goes low only in a processor write, the odd or the even one by A0. 21 broken copies fail.
- **NEW: the cell 14 17499 is A12's input buffer.** It was the last larger cell without a job. With 14 17671 beside it: in 17698, out 17521 -> x 9056.
- **NEW: every address pin has the same buffer,** four inverters in a row (one, then three in the cell beside it), in and out 175-178 rows apart, no inversion:

| Pin | Column: in -> out | Pin | Column: in -> out | Pin | Column: in -> out | Pin | Column: in -> out |
|---|---|---|---|---|---|---|---|
| A0 | 18: 3835 -> 4012 | A4 | 19: 21423 -> 21248 | A8 | 16: 21674 -> 21499 | A12 | 14: 17698 -> 17521 |
| A1 | 19: 3553 -> 3728 | A5 | 19: 20935 -> 20760 | A9 | 15: 21260 -> 21084 | A13 | 9: 20893 -> 20718 |
| A2 | 17: 3523 -> 3698 | A6 | 19: 21181 -> 21004 | A10 | 14: 20038 -> 19861 | A14 | 9: 21452 -> 21277 |
| A3 | 19: 3308 -> 3484 | A7 | 19: 21669 -> 21493 | A11 | 14: 20283 -> 20107 | A15 | 9: 21697 -> 21521 |

- **NEW: A9 and A10 followed from pin to selector.** A9: x 8811 -> 21088 over column 15 -> x 7374 -> 15458 over 16 -> x 6218 -> Z0. A10: x 8840 -> 16437 over 15 -> x 7676 -> 16223 -> Z1. (Z0's and Z1's high processor inputs were "expected" before.)
- **Pin drivers:** one strong inverter each, and the output pad inverts again. For Z2 it is 17 12430 and for Z8 12 21517; their wires only pass column 19.
- **CAS's hold loop changes nothing in steady running.** With NAND 2 12917 cut off from CAS, every edge stays where it is: the ring tap that starts CAS (3.0) is still high when the first latch ends it (6.5).
- **Wires the tracer had run together:** x 20939 is three wires (output of NOR 4 15215 ends at x 20960; "RAM"; "NOT RAM" below 15800); Z3's wire (16364, 15628) and a piece of the reset (row 17098) with NOT crystal/16; Z2's driver output with NOT A4 (x 8746); Z0's with a row counter wire (x 5169).
- **By eye:** 17 joints and 11 pins in the cells file, and 14 wires to the other blocks, among them most of the video address (A2, A4, A6-A8, A10, A12-A14, A16-A18). The run uses all of these, so a wrong one would show.
- **Outside still:** the mapper. The run gives mapped A13-A18 and "not RAM" at random. Some branches of the processor's address to the register decoders are also still given from outside. The mapper block comes next.

## TWELFTH BLOCK OF THE NETLIST, 1986: THE MEMORY MAPPER AND "IS IT RAM" (2026-12-25)
`netlist/mmu86.*`, 37 cells: the four register-number selectors, the six address selectors, mapper on / off, the page FE and page FF gates, the RAM decoder, and the gates of the memory's read and write wires.
- **`check_mmu86.py`:** equal to `gime_mmu.v`, `gime_ramsel.v` and the MMU half of `gime_arrayrw.v` for all inputs; 9 broken copies fail. Nothing in the hand-read logic had to change.
- **`check_joined86.py`: twelve blocks, 799 cells.** The program now also writes the 16 mapper registers over the data bus, and a processor address goes from the pins A0-A15 through the mapper to the pins Z0-Z8. The expected address is worked out apart from the netlist, from the documented rules: FF91 D0 picks the task, FF90 D6 switches the mapper on, off = the top 64K, FF90 D3 holds page FE at 7FE00. Nine new broken copies each take one of these rules away, and all fail.
- **The memory itself is a model.** Its 16 x 6 bits are not library cells. The model has the number, read and write wires of the netlist and the data bus. Reading a mapper register back over the data bus is not in the run.
- **NEW: A16, A17, A18 at the "last 64K" gate (NAND4 17 21531) by metal,** before only by use:
  - 21567 = A16: row 21255 over 16 -> x 7835 -> 21157 over 15 -> x 8416.
  - 21602 = A17: 21220 over 16 -> 21225 over 15 -> x 8927.
  - 21636 = A18: x 6540 -> via (6535,21184), missed by the tracer -> 21186 over 16 -> 21190 over 15 and 14 -> 21192 over 13 -> 20844.
- **NEW: the driver of "page FF" for the register decoders** is the strong inverter 17 20738-20894 (two fingers): in 20797 (x 5260, the "not page FF" wire), out 20869 -> x 5508 -> x 7680. Row 20833 in the middle of the cell is Z8's wire and only passes.
- **Input 15951 of the register decoder NAND 13 15915 is A0,** on x 9838; the tracer had joined it to "not page FF" (14 15948), which ends on the next track.
- **Two wires in one track:** x 12106 (NOT R/W above, data bit D7 below 9330); x 12555 (A15 above, mapped A16 below 16873); x 14633 (break at 16597-16612); mapped A13 (9 15935) and data bit D0.
- **By eye:** 20 joints and the pins in the cells file, and 10 wires to the other blocks.
- **Outside now:** only the crystal, RESET, TEST and the processor. A few inverted address branches to the register decoders are still given from outside.

## THIRTEENTH BLOCK OF THE NETLIST, 1986: THE TIMER (2026-12-25)
`netlist/timer86.*`, 61 cells: the twelve stages, their set and clear gates, "reached zero", the carries, the event flip-flop, the load, and the clock choice (FF91 D5).
- **`check_timer86.py`:** the chain of the stages, and all gates equal to `gime_timer.v` for all inputs; 9 broken copies fail.
- **`check_joined86.py`: thirteen blocks, 860 cells.** The program writes a random N into FF94 / FF95. All 21578 periods in the run are N + 2 clocks: 35 cases on crystal/8, 27 on the line clock. The 2 cases with N = 0 give one interrupt and stop. Same as Luc Dion measured on 1986 chips. Three new broken copies fail (33 in all).
- **NEW: the chip reset clears the timer's event.** The event flip-flop 8 14043 has a clear, row 14233: over column 9 -> via (15628,14225) -> x 15631 = the chip reset. `gime_timer.v` has it now.
- **NEW: the event's polarity is read, not by sense.** The cell is the usual flip-flop with clear, same pin distances as in the horizontal counter: inverse 14510, true 14441, clear 14233, data 14023, clock 13988.
- **NEW: one inverter resets all twelve stages:** 8 13848 (in 13884 = chip reset) -> x 17281 and x 16100 (bits 4-7) -> bend 8760 -> x 15915 -> 5776 over 9 -> x 14306 -> 5670 over 10 -> x 13745 -> 5528 over 11 -> x 12143 -> 4723 over 12 -> x 11333 -> 5173 (bit 9) -> x 10292 -> bends -> 3772 over 14 -> bend x 9215 -> 3838 over 15 -> x 7892 (bits 0-3, 8, 10, 11).
- **Carry into bit 4:** output of OR 8 12664 is row 12658 -> x 17262 -> 12136 -> bend x 17325 -> 12100 -> x 17745 -> 12172 over 7. Row 12764 at the other end only passes.
- **OR2 types 254 / 255:** the type number does not give the direction. Output on the first row at 8 12664 and 7 12142, on the last row at 12 11813. Look at the transistors each time.
- **Two wires in one track or row, run together by the tracer:** x 8420 / 8437 (address carry A4 -> A5 above 3980, inverse of D3 from 4013 on); row 4367 (D2 up to x 10325, set of bit 9 from 10339 on); row 12904 (load up to x 17752, inverse of bit 4 from 17782 on); 8 13114 (set of bit 4) and the reset x 17281; 7 13150 (set of bit 5) and the load x 17752.
- **By eye:** 27 joints and the pins in the cells file; to the other blocks only crystal/8 (dot86 V 20319, way in the section on C and E).
- **Outside still:** the event wire is only watched; the interrupt gates come next.

## FOURTEENTH BLOCK OF THE NETLIST, 1986: THE INTERRUPTS (2026-12-25)
`netlist/irq86.*`, 52 cells: the three input pins (three inverters each), twelve event gates with their flags, both sums to the IRQ and FIRQ drivers, the read selects of FF92 and FF93, the clear after a read, and the two flip-flops that delay the horizontal border.
- **`check_irq86.py`:** the flip-flops (data tied high, one clear for each side of six), and all gates equal to `gime_irq.v`, `gime_irqsel` and the clear circuit of `gime87_irqclr.v` for all inputs; 10 broken copies fail.
- **`check_joined86.py`: fourteen blocks, 912 cells.** Random enable bits in FF92, FF93 and FF90 D4 / D5, random levels on IL0-IL2, the borders and the timer from the other blocks, and 243 reads of FF92, FF93 or a neighbour in each of the 64 cases. The IRQ and FIRQ pins agree with a separate model of the documented rules at all 1.9 million looks. Moments within 64 half clocks of an event or a read are not judged. Four new broken copies fail (37 in all).
- **NEW: the second stage of the side border delay is READ** (it was only "by fit"). Picture latch idle 17 17168 -> via (6213,17168) -> 17275 over 16 -> x 7581 -> 14934 -> bend x 7740 -> 14899 over 15 -> x 8337 -> 14411 over 14 and 13 -> x 10981 -> 12402 -> x 10994 -> 10063 -> bend x 11040 -> 10026 = data of the first flip-flop (12 9643-10061, output 9680) -> x 12104 -> 10202 = data of the second (12 10167-10586, output 10551) -> x 11469 = horizontal border. Both on the dot clock, x 11453. So two dot clocks, as `gime86_top.v` had it (HB = 2).
- **Data of the flags:** all twelve end on supply taps (seen on the photo): x 5625, x 10205, x 14790, x 13131, 17169 with 17274, 4219.
- **Clears:** a read of FF92 or FF93 and the chip reset both clear the flags. The clear pulse comes after the read has ended.
- **NOT E of the read selects** = the register decoder's (x 7644): 11208 over column 17 -> x 6531 -> 11416 and 11555.
- **NOT A5 of the page gates:** 16 13323 -> x 6460 -> 11134 and 11030 over 17. The tracer had joined it to "count 16 bytes" (x 4653 -> 11028 over 18), which ends at (5706,11028), a gap before the cell. The joined run found this: no flag was ever cleared.
- **Other wires run together by the tracer:** x 15017, read select of FF92 below (15015,16108), D3 of the mapper memory to the right of x 15038; x 13681, three wires (FIRQ sum 14673-15271, flag IL0 15304-16421, vertical border from 16443 on); x 9832, clear of the IRQ flags and data bit D3; x 10110; x 10979; x 10205; row 4639 / x 4700 (flag IL2 and D2).
- **By eye:** the joints and pins in the cells file; to the other blocks: idle (hline86), six enable bits, crystal/2, NOT E, NOT A5.
- **Outside still:** the gates that put the flags on the data bus for a read; NOT A0 and R/W of the read selects are given from outside.

## FIFTEENTH BLOCK OF THE NETLIST, 1986: PALETTE ADDRESS, BORDER AND THE WAY TO THE RGB PINS (2026-12-25)
`netlist/rgb86.*`, 53 cells: the four switches of the palette's address (colour number or processor A0-A3) with the write gate, six flip-flops behind the palette memory, the CoCo 1/2 border colours, the FF9A selectors, blanking, the picture / border switches, and the six inverters before the pads.
- **`check_rgb86.py`:** the flip-flops (phases, clear, data); all gates equal to `gime_border.v` and to the palette address and write gate, for all inputs; 12 broken copies fail.
- **`check_joined86.py`: fifteen blocks, 965 cells.** The palette memory is a model like the mapper's, written through FFB0-FFBF from the data bus. The colour number is random, a new one after every dot clock edge. The six drivers agree with a separate model at all 128 million looks: palette register in the picture, black in blanking, FF9A or the documented CoCo 1/2 colours in the border. The picture is 1024 or 1280 crystal clocks of a line, side blanking 336 (21 counts, 109 to 16). 7 new broken copies fail (44 in all).
- **Palette disturbed by the processor:** while FFB0-FFBF is on the address bus, for a read too, the picture shows the palette register addressed by the processor. The model has this and agrees.
- **Flip-flop type 54** (and 46, 47: six rows more than type 53's buffer): two phases from outside, both from the buffer column 10 7434. That cell was taken for a reset driver before; it is the dot clock's two-phase buffer. First half open while the dot clock is low, the output changes when it rises. Clears = chip reset (x 15637, x 13668). Comments in `gime_rgbout.v` corrected.
- **Processor side of the address switches:** A2 on column 7 18766 -> row 18768 -> bend x 17034 -> 18730 -> x 16235; A3 on column 7 18870 -> 19114 -> x 11339; A1 on 17300 -> x 16206; A0 on 15382. Colour bits: 15278, 17195, 18662, 18976, each the INVERSE output of its flip-flop (column 6), whose data is active low: so the true colour number.
- **Wires run together by the tracer:** x 12427, green high (12 5107 -> x 12053 -> 11 5737) and IL0 (row 5593, no via at x 12053); row 4538, a timer wire that ends at x 9205 and NOT A/G in column 14; x 15035, clear of the D0 flip-flop and output of D4; x 14507 (row 7336 = CSS).
- **Ways to the pads** and the other joints by eye are in the cells file.
- **Outside still:** the colour number (character fetch and colour gates), the read back of the palette.

## SIXTEENTH BLOCK OF THE NETLIST, 1986: THE COLOUR NUMBER OF A DOT (2026-12-25)
`netlist/colour86.*`, 77 cells: the ink of a dot (font pixel XOR inverse letter), attribute colours, CoCo 3 graphics, letters, semigraphics and graphics of the CoCo 1/2, the "lower half of a block" latch, four collecting gates, four NOR2s and the four flip-flops before the palette.
- **`check_colour86.py`:** flip-flops (phases, clear, data); the data of all four and the latch equal to `gime_textcolor.v`, `gime_oldtext.v`, `gime_oldsemi.v`, `gime_oldgfx.v`, `gime_gfxcolor` and `gime_semihalf.v` for all inputs; 18 broken copies fail.
- **`check_joined86.py`: sixteen blocks, 1042 cells.** Screen byte, attributes, font and graphics pixel are random, new after every dot clock edge (their registers are not in the netlist yet). The colour number is no longer given: it is worked out by documented rules (attributes 0-7 / 8-15, 2, 4, 16 colours, blocks 0-7 and 8 when not lit, letters 12-15 ...) and compared at the RGB drivers. Right at all 39 million looks in the picture. 7 new broken copies fail (51 in all). A broken copy now stops once it is wrong: 55 s instead of 92 with the same results.
- **One gate missing from the Verilog, added:** NAND5 column 7, output 15943, inputs 15769 (screen byte D7), 15804 (attributes on), 15838 (NOT A/G), 15872 (ink), 15908 (NOT CoCo 3) -> column 8 row 16080. It is the colour bit 3 partner of the four attribute terms on bits 1 and 2 that can never switch on. No picture changes.
- **Text wire on the semigraphics gates of bit 0** (rows 16602, 18379, 16639, 17613): called spare before. It is a real input that changes nothing, because CoCo 1/2 with A/G off is always text. The proof takes that as its one condition.
- **New cell kind in `tools/extract86.py`:** XOR (column 4 20836; XOR rather than XNOR by use, see `gime_textcolor.v`).
- **Two wires taken as one by the tracer** (each looked at, or told apart by the vias at the row ends): row 19114 at column 7 (A3 ends at a via left of the cell, "left half" comes from the right); row 9022 at column 9 (row counter bit 1 ends at x 15022, palette data begins at 15055); x 14507 (CSS, no via on row 12443; the FF99 strobe is at x 14607); x 16605 row 8853; x 17749 row 15906 / 15942; x 15877 and x 15621, each several wires. All are `pin` lines in the cells file.
- **Outside still:** the fetch registers, font, text and graphics shifters, half of the character: the next block.

## TWENTY-SECOND BLOCK OF THE NETLIST, 1986: THE LEFTOVER CELLS; EVERY MAPPED CELL IS ACCOUNTED FOR (2026-12-25)
137 of the 1,674 mapped cells were in no block. Each was looked at.

| How many | What |
|---|---|
| 68 | no transistors: supply taps, column ends, the power bus above and below the columns |
| 30 | clock inverters beside flip-flops (types 340, 337, 290, 341, 342, 330, 353, 300): the input row IS the clock pin of a flip-flop that is in the netlist |
| the rest | input buffers of the pins, the clocks of the test mode, three inverters, one flip-flop that nothing reads, one inverter of the lines decoder; a few turned out to be parts of cells already in a block |

`netlist/rest86.*`, 20 cells, and one more inverter in `vcount86`. `check_rest86.py`: proved, 4 broken copies fail.
- **`check_joined86.py`: twenty-two blocks, 1422 cells, 89 broken copies.** Crystal, RESET, TEST, R/W and the RAM data now enter at their pins. `boot86.py`: same 161,487-line 6809 trace and same picture as before.
- **0 10691 is the input buffer of the crystal** (EXTAL -> V 22383), not a driver of the Q pin as the table below said.
- **TEST MODE CLOCKS, READ, new:** column 16 10301, 10407, 10722, 10827. With TEST low the two clock switches take crystal/8 in place of the picture-start strobe (16 10264) and of the line clock (16 10683): the first gets it while data bus D3 is high, the second while D3 is low. So a tester picks with D3 which counter to run fast. Not tried on a chip.
- **CORRECTED, the lines decoder column 4 12986:** output 000 is row **13087**, low when picked like the other seven. Row 13052 only passes over: it is V 21892, the output of the inverter column 5 13155, which turns 000 over.
- **A FLIP-FLOP THAT NOTHING READS: column 4 21107-21684.** Data 21185 = the "inverse letters" gate 5 21391, clock 21150 = the graphics load strobe V 19498, clear 21394 = chip reset. Both outputs (21678, 21605) end beside the cell without a via.
- **Inverters:** NOT A7 (16 12397) for the FF2x gates, NOT A5 (17 12243), NOT attribute bit 7 (3 16688). The inverse output of attribute latch bit 7 (17484) has no wire.
- `tools/netpic86.py` looks two half clocks later in each group of four now: the divider comes out of reset on the other phase of that grid. The picture is then the published one again in every dot; only the cell count in its title changes (1,228).
- **ADDRESS WIRES OF THE REGISTER DECODERS, followed to their drivers.** Before, the joined run was given these levels from outside; now no register address comes from outside except at the pins:

| Wire | Way | Driver |
|---|---|---|
| NOT A0 | V 8363 -> 14480 over 14 -> V 10113 -> 15008 -> V 11164 -> 15823 -> V 12024 -> 16072 over 11 and 10 -> V 14444 -> 16844 over 9 -> V 16030 | inverter 8 19008 |
| NOT A1 | V 7320 -> 15734 -> bend x 7350 -> 15769 -> V 7610; also 14869 -> bend x 10076 -> V 10078 | inverter 15 15701 |
| NOT A2 | V 8585 -> 12083 over 15 -> V 7943 | inverter 16 12324 |
| NOT A3 | V 8785 -> 14761 over 14 -> V 10144 -> 15218 over 13 -> V 10861 -> 15264 over 12 -> x 11990 -> 15475 over 11 -> bend x 13150 -> 15548 over 10 -> V 14314 -> 17262 over 9 -> V 15559 | inverter 8 19147 |
| A0 at 16 10962 | x 7557 -> 11347 -> V 6495 | V 5381, buffer of the pin |
| A0 at 13 15951 | x 9873 -> metal hidden under row 15915 -> x 9838 -> 15883 -> V 9746 | the same |
| A2 for the palette | V 16235 -> 15621 over 9 -> x 14379 -> 15479 over 10 -> V 13289 -> 15130 over 11 -> x 11995 -> 14985 over 12 = V 11407 | the mapper's A2 |

## THE NETLIST BOOTS COLOR BASIC (2026-12-25)
`netlist/boot86.py coco3.rom out.png seconds [keys]` puts the joined cells in the place of the GIME on the board of `verilog/sim86_coco.cc` (6809, 512K, two PIAs, keyboard; your own ROM file).
- The cells get only what the chip's pins get: crystal, RESET, TEST, interrupt inputs, address, R/W, data, RAM data. E, Q, RAS, CAS, write enables, S0-S2, IRQ, FIRQ, the colours and what the processor reads come out of the cells.
- **Result at 0.83 s of machine time:** BASIC's start message with OK and the cursor. The 6809's trace, 161,487 lines, is **the same line for line** as on the hand-read Verilog chip, and the picture is equal in every dot.
- A broken copy (one mapper gate) goes wrong at the second line of the trace. A copy with FF90 D0 taken for D1 in one ROM select gate runs its first 14,891 lines unharmed: a boot does not test everything, the checks per block do.
- **In later screens the outer edge of the border can lie one dot apart from the hand-read chip's picture.** That is the sampling, not the chip: the divider comes out of power-on one crystal clock apart, and the pictures are sampled at half the crystal rate. Measured from line sync in half crystal clocks, all edges of border and letters are the same on both (border 562 to 3538; 570 to 3546 in 80 columns), in five modes.
- Not cells: the font ROM and the 16 x 6 bits each of the mapper and the palette (models). By eye, not by a wire followed to its end: E's way from its flip-flop to the registers.

## TWENTY-FIRST BLOCK OF THE NETLIST, 1986: ROM SELECT AND DEVICE SELECT, PINS S0-S2 (2026-12-25)
`netlist/select86.*`, 43 cells. `check_select86.py`: equal to `gime_romsel.v`, `gime_devsel.v` and `gime_spins` for all inputs, 29 broken copies fail.
- **`check_joined86.py`: twenty-one blocks, 1401 cells, 87 broken copies.** S0-S2 name the documented chip at every look: internal ROM, cartridge ROM, PIAs, nothing, FF40-47, FF48-4F, SCS, none.
- **SOLVED, gate i2 (column 16 20740), whose order was open:** row **20802 = page FE** (V 6117), row **20836 = NOT mc1**, by a side branch of x 6440 at y 20800 -> x 6605 -> via (6605, 20835).
- **mc0, mc1, mc3 are followed to their latches** FF90 D0 (16 19055), D1 (16 19825), D3 (16 19510). They were set by use before.
- **NOT D2 is not the wire of NOT A1.** Both lie end to end near (7610, 15683). Taking them as one made FF5E read as empty space; the joined run caught it.

## TWENTIETH BLOCK OF THE NETLIST, 1986: THE PROCESSOR'S SIDE: E, Q, READING (2026-12-25)
`netlist/bus86.*`, 65 cells: E, Q and the speed flip-flops, when the chip answers a read, the latches that hold the RAM byte for the processor, and 23 switchable drivers on the inner data bus. `check_bus86.py`: proved, 19 broken copies fail.
- **New cell kind `TRI`** in `tools/extract86.py`: a switchable driver, one of several on its wire. Every bus bit reaches exactly the drivers it should, on the same metal as the registers' data wires. That supports the bit labels of the latches independently.
- **Joined run:** when E falls the processor has the RAM byte, the flags of FF92/FF93, or the mapper and palette registers; empty registers keep the byte before. E and Q have the documented shape at both speeds. In this run the registers' E still comes from the test; `boot86.py` uses the chip's own.
- **READ, was open:** the clear of the RAM-byte latches is the chip's reset V 20591. E, Q and the speed flip-flop are cleared by the divider's reset V 21919 = V 24445 instead.
- **Tracks with two wires, told apart:** V 23576 / V 24250 at 14037; V 8927 / H 11148 at column 13 11145 (TEST); V 4700 / W 5720 at row 4639.

## NINETEENTH BLOCK OF THE NETLIST, 1986: COMPOSITE VIDEO AND THE SYNC PINS; WHICH BURST PHASE FF98 D5 GIVES IS READ (2026-12-25)
`netlist/video86.*`, 66 cells: the colour clock's delay line with its clock buffer, one gate per hue, the "no colour" gates, burst, composite sync, the three level wires a b c, the strong drivers of CVIDEO, HSYNC and VSYNC.
- **`check_video86.py`:** eight latches in a row, open on alternate halves of the crystal clock; all gates equal to `gime_composite.v` and `gime_syncout` for all inputs; 23 broken copies fail.
- **`check_joined86.py`: nineteen blocks, 1293 cells.** The level code at the drivers is the documented one at every look: greys, all hues with their phase, black, burst, sync, monochrome. 7 new broken copies fail (75 in all). This block settles by itself after the rest, since no other cell reads it; the run gives the same output either way.
- **SOLVED, the burst cell column 12 5776 (was: "inversions of that cell not read").** It is the same drawing as the composite sync gate 8 14968, an XOR, contact for contact. By that match its inputs are rows **5911 and 6014**; rows 5874 and 5944 only pass over.
  - 5911 -> x 12755 -> 5774 over column 11 -> x 13276 -> 5636 = the INVERSE output of latch 10 5564, the wire of hue 3 (6405). 6014 -> 6115 = the true output of FF98 D5's latch.
  - So **FF98 D5 = 0 puts the burst on hue 3, by the wires.** It was set by use before (Luc Dion's TV photo); both agree.
- **The burst also comes in the four lines of field sync.** Its gate takes only the window and the monochrome bit. There the code is 1 / 3 for ten colour cycles in place of sync's 0. Read, not measured: a scope on CVIDEO would show it.
- **The collecting gates:** NAND8 column 9 5010 takes hues 1-7 and 13, NAND8 column 11 4551 takes 8-12, 14, 15; its spare input 4586 doubles hue 8.
- **Tracks with two wires, by eye:** x 12695 / 12254 (blanking; chroma), x 11645 (chroma below 8199, colour term a7 above), x 17281 (timer reset ends at 15137, HSYNC starts at 15172), x 15284 at column 9 4729-5013 (metal of the cell itself, no wire).
- **Still outside:** reading registers back, the processor's RAM byte, the test gates of FF91 D1 and D2.

## EIGHTEENTH BLOCK OF THE NETLIST, 1986: LETTERS, TEXT AND GRAPHICS SHIFT REGISTERS; THE CELLS DRAW A PICTURE (2026-12-25)
`netlist/font86.*`, 98 cells: the letter for the font ROM, inverse letters, the text shift register, underline and blink, the graphics byte switch, the graphics shift register. 17 flip-flops.
- **`check_font86.py`:** clocks, clears and data of every flip-flop; all gates equal to `gime_oldfont.v`, `gime_textshift.v`, `gime_textpixel.v`, `gime_blink.v`, `gime_gfx.v` and `gime_bytesel` for all inputs; 21 broken copies fail.
- **`check_joined86.py`: eighteen blocks, 1227 cells. Nothing between the RAM and the RGB pin drivers is random any more.** The font ROM is a model like the RAM (a scrambled function of its address). 7.1 million dots looked at, all as documented: letters with underline, blink, small and inverse letters; graphics of 2, 4 and 16 colours. The blink phase changes at every second timer event. 10 new broken copies fail (68 in all). Not judged: 32, 40, 1024 and 1280 pixels per line, for which there is no dot clock.
- **`tools/netpic86.py`** draws the three screens of `demo86.py` with these cells: `share/gime86_netlist.png`. Programmed over the data bus from power-on. Not cells: RAM, font ROM, the mapper and palette memories.
- **Text and graphics start at the same moment,** 23 crystal clocks after the picture start strobe ends.
- **SOLVED, the clear of the graphics register (V 13639, was "source not traced"):** NOR2 column 8 12309 of NOT graphics (inverter 14929, V 16609) and reset -> 12307 -> V 15510 (missed by the tracer from 10945 to 12307) -> 10943 over column 9. So the register is held at 0 whenever no graphics mode is on. `gime86_top.v` corrected; no dot changes by it.
- **SOLVED, its clock:** the dot clock V 13804 on row 8602 of column 10. Row 8567 beside it is NOT R/W passing over.
- **The test bit FF91 D1 (E1) reaches all seven text flip-flops, not three:** V 17615 (9088-12174) is joined to V 16043 at row 12169 and enables four more drivers, column 7 9100, 9727, 10950, 11997. As on the 1987. Their data wires are not followed yet.
- **The race at the first picture line** ("A RACE at the first picture line") shows in this run too: without delays the first text row is skipped when FF9C = $0F. The check had taken that for right. Now the load of the start address holds half a crystal clock longer, the order estimated from the wires and seen on real machines, and the check asks for it.
- **Still outside:** composite video and sync pins, reading registers back, the processor's RAM byte.

## SEVENTEENTH BLOCK OF THE NETLIST, 1986: THE FETCH OF SCREEN MEMORY (2026-12-25)
`netlist/fetch86.*`, 87 cells: the gates that pick the 16-clock slots, the clocks of the two screen registers (first byte at the strobe, second at p), the load pulse, the second stage (character on the screen and its attribute) and the left / right half of a semigraphics block. 32 latches, one flip-flop.
- **`check_fetch86.py`:** clocks, clear and data of every latch; all gates equal to `gime_fetch.v`, `gime_load.v`, `gime_semiside.v` and the strobe and p of `gime86_top.v` for all inputs; 14 broken copies fail.
- **`check_joined86.py`: seventeen blocks, 1129 cells, now with RAM on the pins.** Every byte of the model RAM is a scrambled function of its address; it comes back as on the board, even byte while CAS is low, odd byte after. **The n-th character of a line is the n-th byte of the row; with attributes byte 2n, its attribute byte 2n + 1.** Right at 1.5 million looks, 32 to 80 columns, CoCo 1/2 and 3. 7 new broken copies fail (58 in all).
- **One number for all text modes:** character n is on the screen from 23 crystal clocks after the picture start strobe ends, plus n times 32 clocks (32/40 columns) or 16 (64/80). Found by looking, the same in every mode.
- **Which level opens the second stage (was open): it is open while LOAD and the dot clock are high and the ring's first latch is low.** The latch pin 104 rows from the data end is the opening phase, as in the registers FF90-FF9F.
- **The four "unlit" inputs of semigraphics bit 3** come from inverters of their own (column 8 17857, 18346, 15452, column 9 20613), not from the inverse outputs of the latches.
- **New cell kind in `tools/extract86.py`:** AOI22.
- **Wires run together by the tracer:** x 23413 (HRES2 and buffered crystal/128), x 25051 (two gate outputs), x 25081, row 15510 / 15580, x 20371 (text and D2 of the first register), x 23203, x 22606, x 17386. All are `pin` lines in the cells file.
- **Outside still:** the font address, the text and graphics shifters, the RAM byte for the processor.

## THE TEST BOARD'S 6809 NOTICES INTERRUPTS 2 CYCLES LATER (2026-12-25)
`sim86_coco.cc` only; nothing about the chip changes. Reported by Daniel Spears (Discord): his CoCo 3 test programs match the 1987 model dot for dot, but SYNC went on 2 cycles too early against photos of a real GIME87 (that machine has a 6309 in 6809 mode); one test is still one cycle off.
- **Fault:** the model looked at the interrupt pins at the end of each cycle and acted at once.
- **Now:** pins sampled when Q falls, then two registers clocked when E falls, so a pin low at the fall of Q in cycle n is noticed in cycle n + 2. SYNC then takes that cycle and one more; the next instruction starts in cycle n + 4. Source: the Motorola MC6809E data sheet, figure 16 (SYNC: pin sampled in cycle n, last cycle of SYNC n + 3, next fetch n + 4) and figure 8 (IRQ: sampled in cycle m - 2, the sequence starts in m). The same in Greg Miller's core github.com/cavnex/mc6809, which reports a logic analyzer check on a real 6809.
- **Measured in the model:** from HSYNC falling to the next fetch 1.36 cycles before, 3.36 now, on every line looked at. A pin that falls after Q did, in the last quarter of the cycle, waits one cycle more than that: this may be the test that is still one cycle off. Not confirmed.
- **Applies to all interrupts,** not only SYNC: an instruction starts an interrupt if the pin was low two cycles before (it was one).
- BASIC boots on both chips as before; NitrOS-9 Level 2 on the 1987.
- **Agrees with real chips (Luc Dion, Discord, 2026-12-25; the interrupt section of the gime-measurements README):** on real 6809s in a 1986 and a 1987 CoCo 3, SYNC wakes 4 cycles after the edge, and a normal instruction takes the interrupt if it ends at least 2 cycles after it. The same at both speeds.

## THE 1987 NETLIST, CELL BY CELL: BEGUN (2026-12-25)
- **Another way than for the 1986:** a script reads the whole chip at once. `netlist/chip87.csv` lists 1241 cells with their pins and the wire on each. WORK IN PROGRESS: about 5 of 6 wires in use have exactly one source; the others have a false or missing joint, or a cell not yet known. Not every entry is right.
- **What is proved is what the checks prove.** `netlist/blk87.py` walks back from the pins of a block to its named inputs, writes the gates it meets as Verilog and compares them with the hand-read module (yosys; copies with one gate broken must fail).
- **Timer** (`netlist/check_timer87.py`, 15 cells): twelve counter cells in the order read by hand, one clear, one clock driver, load, clock switch.
- **FF9F counter** (`netlist/check_xcount87.py`, 6 cells beside the seven counter cells).
- **Start address A3-A18** (`netlist/check_start87.py`, 41 cells beside the sixteen counter cells): the row step logic of columns 35-37 with the 40-byte fix (OAI21 36 18156) comes out as read by hand. All sixteen stages hang on one load select (36 15578) and one step clock (34 16078, through the buffers 31 15440 and 34 18686). So the gates behind the 32-byte fault are now read twice, by eye and by script.
- **Row length selects** (`netlist/check_vsel87.py`, 17 cells): from the sources of the mode wires (latch 36 13554 = FF99 D4, NAND3 27 13546 = HRES1, buffer 22 13650 = graphics, buffer 24 14242 = attributes on) to m16, m32, m64, m128. The four long wires come out where they were read by hand.
- **Picture address, from the counters to the RAM pins' selectors** (`netlist/check_vadd87.py`, 44 cells, 2026-12-26): start address A3-A18 (A3, A4 through their AND gates) + FF9F counter, the refresh switches of A5-A8, and the nine selectors Z0-Z8. Equal to `gime_vsum.v`, `gime_refresh.v` and `gime_zmux.v`. The processor's 18 inputs are only named there by their place in the selector.
  - **The adder cells' pins, complete, from the top of a cell:** a +25, b +96, sum +307, carry in +551, single cell carry out +656. In the double cells the second bit has carry out +656, sum +970, **b +1144, a +1214** (not a plain mirror image of the first bit, and that is why these two pins were missing), and its carry in is inside the cell. The full adder function itself stays as inferred in `verilog/gime87_adder.v`; that the whole chain fits it is new.
  - Carry chain as wires: A4 -> A5 row 20057 -> V 14727 -> under a strip -> via (14690,20232). A6 -> A7 V 14027. A7 -> A8 row 19568 -> V 15713. A8 on = half adders (AND2 + XOR), carries A8 30 18654, A9 30 19668, A10 31 20617, A11 31 20331, A12 30 19952, A13 27 19882, A14 26 19882, A15 26 18175, A16 27 18553, A17 26 18450. The carry out of A18 (26 19110) goes nowhere.
  - Sums A8 to A18 (XOR): 30 18352, 30 19874, 31 20965, 31 20410, 30 20584, 27 19739, 27 19531, 26 18693, 28 18065, 26 18769, 26 19350.
  - Selectors: Z0 26 20372, Z1 26 20577, Z2 30 19466, Z3 30 19008, Z4 27 20647, Z5 27 20484, Z6 31 19672, Z7 31 19217, Z8 26 19745. All nine share one pair of select wires (13 10744 and 13 11145).
  - **A trap that came up four times:** a row steps to the next track in the upper metal, and right under the step another wire comes up through a via beside it. (14690,20232), (12943,21003), (13743,18033), and the vias (15919,17962) / (15919,17997), which are two wires.
- **Line counter decodes and end of frame** (`netlist/check_vcount87.py`, 53 + 5 cells, 2026-12-26): first and last line of the picture (`gime87_vcount.v`), line 261 / 312, start and stop of field sync (`gime87_vstep.v`). Compared as wires: each of the nine stages is clocked by the inverse of the one before; one clear for all nine = AND(not end of frame, reset); counter and end-of-frame flip-flop hang on one strobe with an inverter each.
  - **The lines-per-field decoder 20 15676 is one cell there.** Which setting drives which output is taken from the hand-read model, so this check does not test it. Outputs 16642, 16568, 16290, 16116, 16046, 15837 = settings 0, 1, 3, 4, 5, 7; inputs 16744 = 50 Hz (latch 19 15559), 15732 = latch 20 14754, 16221 = latch 20 15177. Taken as D5 and D6 in this order from the 1986's row for D6; the data bits of the two latches are not followed.
  - **Closed:** the output of the decode 22 14452 (= 1) is row 14612 -> up in the upper metal at x 9088 -> 14578 -> V 9210 -> 15625, an input of the NOR2 23 15536, as the settings table wants. The hop of the 50 Hz / 192 wire: V 8233 -> 16463 -> via (8521,16463), under row 16533 to the right -> 16568 -> V 9085.
  - **The counter's clear, whole:** 16 15131 -> 15141, step to 15176 (V 4578 down to b0, 16292) -> 15139 (b3) -> V 5907 (b2, b1) -> 16395 (a0) -> step at x 6962 -> 16360 -> V 7401 -> 16045 (a4) -> V 8625 -> 15521 (a1) -> 15032 (a2) -> 15519 (a3).
  - **INFERRED, one place:** the vias (9088,15241) and (9088,15276), NOT a1, show only a thin dim link between them. Taken as one wire, since the second has no other source and feeds the flip-flop's own data input.
- **The line: divider, line position, sync, picture window, blanking, burst window** (`netlist/check_hcount87.py`, 40 cells, 2026-12-26), against `gime87_xstart`, `gime87_hblank`, `gime87_burst_gates`, `gime_hsync`, `gime_hlatch`, `gime_burst` and the end of line at 113. The four set/clear latches are cut at their loops: each gate's value is compared for every state of the latch.
  - **MISTAKE FOUND IN THE HAND-READ VERILOG:** the picture start gates 9 6546 (27) and 9 6856 (19) have **no NOT h5**. They are NAND8s and all eight inputs are read: not open, h3 / NOT h3, NOT h2, h4, h1, h0, narrow / wide, NOT h6. The 1986's gates are the same. They would fire at 59 and 51 as well, but the picture is open by then. It could show only if the width bit changes in the middle of a line between 19 and 27: from wide to narrow nothing, from narrow to wide after 19 the wide gate is met at 51 instead of not at all. NOT TESTED on hardware. `gime87_xcount.v` corrected.
  - **The seven divider stages are one cell,** seven pins at the same distances in all seven copies, called N87_DIV in the list. From the carry-out row: carry in +68, clocks +246 and +314, clear +456, inverse output +595, output +630. The one in column 12 at 3700 is upside down; its carry out (4295) goes nowhere. The first one's carry in (row 4328 from 12 4250) is taken as a constant 1. That a stage turns over when its carry in is high is inferred, as before.
  - Clear: reset alone (9 11271) for the four divider stages and h0; reset AND not end of line for h1, h2 (11 5336) and h3-h6 (10 5513, there with the reset that has been through the flip-flops 8 9739).
  - **The strobe's five gates stand in the middle channel** (y 12010-12612, columns 9, 10, 11) and are in the list now, pins joined by hand. Inputs tied together are listed as one pin. There are more such gates in the channel that the list does not have yet, for example the NOT T5 inverter (x 16630-16950, y 12285-12415).
  - Wires that were taken for one and are two: the f/4 output (V 17154) and a colour switch output (V 17152) at y 8790; V 20397 (reset) and V 20371 / 20345 at y 8130; NOT h0 (V 17932 / 17944) and V 17903 at y 7850; NOT h5 (V 16574, row 6003) and V 16601; h0 (V 18137) and row 8238 (burst window), where a smudge had looked like a joint; row 7610 turns into row 7645 by a strip at x 16505 and does not touch V 16510.
- **Fetch side and RAM timing** (`netlist/check_fetch87.py`, 90 + 21 cells, 2026-12-26). First part: load of the pixel register (`gime87_load`), clocks of the two fetched bytes and the byte switch (`gime87_fetch`), row length selects and step clock of the FF9F counter (`gime87_vsel`, `gime87_xclk`), dot rate and dot clock (`gime_dotrate`, `gime_dotclock`). Second part: RAS, CAS, the processor's slot (`gime87_ramctl`), WE0 and WE1 to the pad drivers (`gime87_we`), row or column address (`gime_colsel`). The start-up ring is compared wire by wire: 13 11657 -> latches 13 10219, 13 9918 -> 13 9390 -> 12 10716 -> 11 10573, one pair of clocks, one clear.
  - **The load gates right of column 13 (y 7366-7890), once open here, are read.** The acid photos show two layers at x 21053. Below: 7366 (g64) -> 7540, and 7784 (t64) -> 7575. Above, as strips: 7507 (g128) -> 7610, and 7645 (b) -> 7889. No wire has two sources, and the gates agree with `gime87_load.v`.
  - **A gate that feeds itself makes the solver prove anything.** A wrong joint had put the output of 11 7998 (512 and 640 pixels) on its own input, and yosys reported "proved". It was noticed because 5 of the 24 broken copies passed too. `blk87.py` now refuses such loops. The eight older checks have none, nor has any of the 22 blocks of 1986 (yosys `scc`).
  - a1 of the dot rate reaches 11 7893 by row 8028 -> V 18229 -> under row 7993 -> V 18260 -> 7888. NOT attributes reaches 11 8198 by V 18422 -> step right under row 8237 -> V 18450 -> 8202.
  - Wires taken for one and now apart: NOT HRES2 (row 8798 -> up in the upper metal at x 14655 -> 8658) and NOT HRES1 (V 14660); NOT HRES1 (V 14048) and the byte switch (7507 -> down at x 14048 -> 7577); text (10090 -> up at x 14775 -> 10020) and the gate output 10125 -> 10090; NOT HRES2 (V 19025) and g16 (7333 -> down one track at x 19045 -> 7365); processor A0 (upper strips at x 18395 and 17478) and attributes on; ring tap 3 (V 19340) and tap 4 (V 19310); ring latch 1 (V 19971 -> 19997 -> 19970 -> 10193) and V 20022.
  - A cell kind added: AOI22, 11 9983 and 12 9145, the clocks of the two byte latches.
- **Register addresses** (`netlist/check_regsel87.py`, 80 cells, 2026-12-26). Write gates of FF90-FF9F, FF22 and FF23, read gates of FF92 and FF93 (`gime87_regsel`), and the twelve set/clear pairs of FFC0-FFDF (`gime87_sam`). Each pair is started from its bit: the clear half is compared as a gate, the set half with the new bit.
  - New cells in the list: N87_GRP (26 14175, A2/A3 -> one of four groups) and N87_NUM (27 15049, 19 20495, 32 14387, 31 14630, A0/A1 and an enable -> one of four numbers).
  - A gate the script had missed: OAI21 31 14399 = set half of F4, under a speck of dust. Its rows 14399, 14364, 14434, 14469.
  - False joints taken out: reset with the FFCx strobe (16692, 16948) and again in the staircase at (18087, 15166); (17397, 18463-18531), where the lower wire steps over from x 17422 = NOT R/W, seen on the photo; A4 with NOT FExx at (17230, 18707), and pin E with A4 at (17203, 18647-18683), both decided by the earlier hand reading of those tracks and by use.
  - Not tested: which of A8-A15 is on which input of the page gate 28 16338 (it takes all eight, so any order gives the same function). R/W and A1 are named at the gates, not followed to their pads here.
- **The processor's side: mapper, palette address, RAM or ROM, device select** (`netlist/check_mmu87.py`, 102 cells, 2026-12-26). Number of the mapper register, mapped A13-A18, mapper off (`gime87_mmu`), page and strobes of both small memories (`gime87_palctl`), the four address switches of the palette (`gime87_paladr`; its flip-flops are not part of this check), when the chip answers a read (`gime87_cpurd`), internal and external ROM (`gime87_romsel`), S0-S2 up to the pad drivers (`gime87_devsel`).
  - **CORRECTED in `gime87_cpurd.v`: the third input of 26 17982 is NOT page FE, not the reset** (row 18068). Two contacts stand side by side at (13779, 16320) and (13815, 16320); V 13805 ends at the right one = output of 28 16289, the older note went on from the left one. Seen on the photo. The all-RAM terms are now a pair: page FE (26 17550) and not page FE (26 17982). For the user nothing changes: the reset is high in normal use, and with it high the two versions give the same answer for every address. The all-RAM case no longer needs the reset to be high (`check_cpurd87.v`).
  - Cells: 19 13826 / 13894 is one two-stage buffer (13846 in, 13950 out), its twin 19 13358 / 13461 added; NAND5 29 19218 was missing.
  - False joins taken out: the palette's register strobe with memory row 12389 at (8390, 12390); the mapper's page wire with the A5 switch 28 18137 at (14196, 19010); page FF with another address wire at (19310, 18475-18595) and at (19364, 20404); **pin Q with the chip's reset** at (11561, 9525-9782) and (11561, 10022-10309), where metal 2 turns down over a metal 1 wire. `check_hcount87.py` had named the reset by the driver of the Q pad because of the last one; now by a clear pin.
  - Three inputs are given as 1: the tie cells of A16-A18. Which bit of FF91 the two read bits x1, x2 are is not tested here.
- **The colour path: from the screen byte to the four colour bits** (`netlist/check_colour87.py`, 111 cells, 2026-12-26). The screen / attribute byte switch, the eight next-bit switches of the pixel register and its colour terms (`gime87_gfx`), the two changed font address bits and the inverse letters (`gime87_oldfont`), attributes, underline and blink (`gime87_textdot`), the half of a block (`gime_semihalf`), and the D pins of the four colour flip-flops in every mode (`gime87_color`). Proved equal to the hand-read Verilog, all 41 broken copies caught. No change to the Verilog was needed.
  - *Names that had been given by elimination are now followed pin to pin:* the four row counter bits and their inverses at the underline gates, and the three lines-per-row bits.
  - *Also checked:* the second registers of the screen and the attribute byte take their bits from the inputs of the byte switch, bit for bit, all sixteen. That found three false joints which the proof could not see, because the bits are free inputs there.
  - *Photo rule learned:* the lower metal can also sidestep under a row, or turn a corner under a strip, exactly where the upper wire turns the other way. At (10580, 6950) and (8819, 8370) two wires swap places like that; the picture looks like one wire with a branch. At the second place the font's address lines then come in plain order: row bits 0, 1, 2, letter bit 0.
  - The ten blocks before this were run again after the joints were corrected: all still proved.
- **The interrupts** (`netlist/check_irq87.py`, 34 gates and 16 flip-flops, 2026-12-26). The three input pins, twelve event gates, both sums down to the pull-downs of the pins IRQ and FIRQ, the read selects of FF92 and FF93 and the clear just after a read. Proved equal to `gime_irq.v` and `gime87_irqclr.v`, all 34 broken copies caught. No change to the Verilog was needed.
  - *Checked as wiring:* one clear wire for each group of six flags; each flag is read on the data wire that writes its enable bit, all twelve; both clear flip-flops on crystal / 8 and the chip reset; the blink divider = two toggles in a row behind the timer event.
  - *Now joined to the end, open until now:* FF92 D4 and FF93 D1 (enable wires), the IRQ read select to flag D5.
  - *Correction:* the data pins of the flags are not tied inside the cell. Four wires carry them to supply taps: V 5462 / 4671 (taps such as 18 18874) for six flags, V 6660, V 9110 and V 2892. That the level is 1 follows from use, and for V 2892 from the timer, whose first stage has its carry input on the same wire.
  - *False joins cut:* data bits D1 and D2 (corner at (10530, 19550)), D4 and the reset (hidden corner at (18140, 15150)), D5 and the FIRQ sum (4078, 18666), D0 and the IRQ select (4550, 18715).
  - The eleven blocks before this were run again: all still proved.
- **The plain registers** (`netlist/check_regs87.py`, 91 latches in 14 registers, 2026-12-26): FF90-FF9F and the FF22 copy, exactly the documented bits. Walked in the script-made list for every bit: the register's write gate -> buffers and inverters -> the small clock cell beside the latch -> both phases of the latch; clear on the one reset wire; data pin on its data wire. All 368 broken copies caught. No latch with a reset is left over in the lower field. The hand tables above were right in every bit.
  - *The eight CPU data wires are now each one wire* from the lower field through the bus to the upper field, and only latches, read gates and the text test drivers hang on them.
  - *Read now, was inferred:* FF9A D1 = latch 4 11282 (row 11382 steps down to 11417 at x 13780, the wire of column 6 dives under it) and FF9A D3 = latch 8 9864 (10021 -> V 12213 -> V 12184 -> 11103 -> 11277 -> 11452 -> 11627 -> V 9299 -> 12159).
  - *Read now, was one wire in the list:* the palette's read gates 9 3567 = D4 and 9 4121 = D5. At (16370, 6480) the lower metal wires all move one lane to the right.
  - *Swaps of two wires that look like one wire with a branch:* D0 over D5 at (10370, 17340); FF98's strobe under A14 at (13040, 13949); D7's row 12486 runs on over the reset's bend at x 9490, up to V 15706 and the palette read gate 8 11357.
  - *One reset wire in the list too:* the left edge of the upper field (V 9324) and the lower field are joined by the bend (9329, 12468) -> V 9490, clear in the acid photo.
  - *Corrected in the check of the processor's side:* A12 and A14 were swapped at the page gate 28 16594 (all of A8-A15 high). The proof cannot see that; the pads can: 28 16454 comes from buffer 37 17333 = A12, 28 16490 from 37 13527 = A14.
- **Modes, row end and the letters** (`netlist/check_mode87.py`, 72 + 73 cells; `netlist/check_text87.py`, 24 latches, 8 drivers, 7 dots, 5 gates, 2026-12-26). Equal to the hand-read Verilog:
  - from the register latches: graphics, attributes, colour depth, widths, x5, lines per row in every mode (SAM bits included), end of a text row, set and clear of each row counter stage from FF9C;
  - the three latches down the frame (border, vertical sync, vertical blanking) with their crossed gates, the row step's select, data and clear, the border flip-flop;
  - both stages of the sixteen screen latches with their strobes, the eight latches from RAM to the processor, and the letter shift register: seven cells in a chain, load, dot clock, clear, test drivers. All broken copies caught. The font ROM itself is not in the list.
  - *CORRECTED: the clear of the row step is NOT(sync OR RESET), not NOT(sync OR FF91 D1).* Row 14749 beside column 36 makes a U-turn at x 20460 and goes back as row 14714 to inverter 35 14713 = the reset. It is not the wire of FF91 D1. This is what the 1986 does and what the Verilog model had already; the older remarks that name FF91 D1 there are wrong.
  - *Corrected in the script's cell list:* the small clock driver (column 1 10830, column 12 9674) has its input at the middle one of its other two rows; input and true output were exchanged. Latch strobe helpers were missing at four screen latches.
  - *RAM data wires, now one wire each from the input buffer:* D0 10 3284, D1 13 3910, D2 13 5344, D3 13 3666, D4 12 3283, D5 10 3738, D6 12 3561, D7 13 4261. D7 turns down at (14886, 8379) to row 8413 over a wire that belongs to the border selector; D2 runs under the strip of OR 12 8274 (rows 8273 to 8586).
  - *LOAD and "the address is RAM" cross at (16513, 10090-10159):* LOAD is the strip on top, the RAM enable V 16510 runs on beneath it to 11310.
  - *The tied inputs of the letter register* (first cell, load input of the last): row 10893 ends on a supply tap in column 2 (x 10900-10925). That it is ground follows from use: the cells beside the letter are empty.
- **The memories and the data port** (`netlist/check_mem87.py`, 2026-12-26). Font ROM, palette, mapper and the eight data pin slices are in `chip87.csv` as entries in column -1, one pin per wire that crosses their edge (68 pins).
  - **Every one of the 68 wires is the documented one**, that is the wire of a cell another check has proved. 160 of 160 copies with one pin on a wrong wire are noticed, 80 of them with a wrong wire taken from the memories themselves. Each output is the only driver of its wire.
  - **CORRECTED, palette number bit 3 and palette read.** The tracer had these two exchanged at x 8390, y 8738-8816. Row 8738 goes down to metal 1 there and turns right to 8816; row 8773 turns down on metal 2 to 8973. The left ends agree: 8738 ends at the fourth number buffer, 8773 at the read control. The hand-read Verilog had it right.
  - **How the wires come in, alike in both arrays:** number bits 0 to 3 from left to right, x 4310 to 4650. Read at the left end, write at the right. Mapper: read V 4121 -> 11180, write V 7927 -> 11189.
  - **Data pin direction = R/W high AND (own read OR E1 OR E2), now followed as one wire** from 34 15712 to all eight slices, and proved. Two false joints on that wire removed: the reset passes under its end at (18139, 15587), and an address adder wire (V 12470) passes under its step from 18836 to 18800.
  - **Font ROM, seen from outside its cells:** 64 word lines in 16 groups of four, eight decoder rows through the middle (y 5930-6170), three dot columns above and two below. That fits the contents as transcribed (raw columns 0-47 and 48-79) and the five outputs: left, second and third dot at 3872, 4151, 5017; fourth and fifth at 7017, 7923.
  - **Not read:** the order of the number bits inside palette and mapper (cannot be seen from outside, reading and writing use the same wires) and of the character bits at the ROM's decoder (follows from use: another order would show wrong letters). The mapper output D1 at the crowded right edge is told by what is left over; the other five are seen turning.
- **The border, the colour pins, composite, E and Q** (`netlist/check_video87.py`, 2026-12-26). Three blocks proved equal to the hand-read Verilog; every broken copy fails.
  - **border87, 27 cells:** palette flip-flops, FF9A latches, the CoCo 1/2 border gates, border and blanking to the six border cells and through the six drivers to the R, G, B pads. The six flip-flops share one dot clock and one reset.
  - **eq87, 8 cells:** the gates in front of the speed bit, Q and E, and the buffers behind them. All three flip-flops share one clear (reset or TEST), E takes Q, the speed bit is clocked by crystal / 32.
  - **comp87, 37 cells:** hue selectors, burst gate and the three composite levels to the pad drivers. The eight latches of the colour phase line are in the list now, each on the other half of the crystal from the one before; the first takes crystal / 8.
  - **CORRECTED, wires the tracer had joined or cut:** the R low driver 8 4511 hangs on R low (V 16292, V 16231, V 16258), not on the write strobe V 16193; the red high wire V 13552 passes the corner of row 8936, which goes to its own gate 10 8758; R low's flip-flop output turns the corner at x 11985 over the wire of 3 10089; FF9A D4 goes under the strip at (13090, 10840); row 9635 (crystal / 32) ends in the via (17365, 9704).
  - An inverter was missing in the list: 9 12401 (input 12297), the second inversion between phase tap 5 and the burst gate.
- **Pins, buffers and the whole 1987 joined** (`netlist/joined87.py`, `netlist/check_joined87.py`, `netlist/boot87.py`, 2026-12-26). The list is one chip now: 1281 cells, every wire without a driver is a chip pin, a data wire or a supply tie. Models: font ROM, the bits of palette and mapper, the RAM on the board.
  - **BASIC boots on it.** With all storage zero at power-on, 770,191 lines of 6809 trace are the same as on the hand-read Verilog (3.6 machine seconds, before the last wire below was joined); after it, three screens (32 columns, 80 columns, HSCREEN 2) are the same files.
  - **The chip tests of `verilog/check_chip87.py`** (memory x 4, 16 pictures, interrupts and timer, palette mark, start address) and the composite video test pass from two random power-on states. With the output of one random cell inverted, 21 of 24 copies are noticed. The other three: 20 13427 (FF99 D7) and 23 19362 have outputs nothing reads; 4 11625 is noticed by nothing in these tests, not explained.
  - **CORRECTED in `verilog/gime87_top.v`, found by the joined run:** the first two bits of the position in the line (H1, H2) are cleared by the divider's reset, which TEST high holds off, not by the chip's reset. It shifts the start of the line by whole counts after a power-on.
  - **CORRECTED, wires:** the row counter's clock 33 14050 was joined to A11; 12 6456 is a NAND2 (slot, half), not an inverter; TEST's switches of S0-S2 take the composite levels (level c: 10 5268 -> row 12159 -> V 21685); inverter 10 10405 (input row 10367) was missing and drives V 18016.
  - **Pins:** Z0-Z8 = 20 20586, 22 20936, 30 20476, 30 20893, 30 20194, 27 20020, 35 20686, 37 19886, 37 20373; S0-S2 = 20 20302, 20 20823, 34 16922; IRQ 16 16810, FIRQ 14 15107; RAS 10 3456, CAS 10 4222, WE 11 4182 and 10 4014; HSYNC 11 4405, VSYNC 36 13427. The last stretch of Z5 to its pad was not followed.
  - **The simulation:** gate delays are 1 to 3 equal steps, only to keep order on a clock edge, not measured. Two cross-coupled NANDs (12 11304, 12 11200) let go in the same step would swing for ever with equal delays; after 1000 steps some gates are made one step slower. Pulses shorter than a cell's delay do not pass. VSYNC comes half a crystal clock earlier than in the Verilog, whose `strobe_d` waits for the next clock edge.
- **HORIZONTAL OVERSCAN, John Kowalski's (Sock Master's) trick, explained** (`verilog/overscan.py`, 2026-12-26). CONFIRMED on a real machine the same day by Luc Dion with a program of their own (photo of the screen): straight picture into both borders with the rows turned 28 bytes a line. FF99 goes 320 -> 256 -> 320 wide on every line.
  - **Why it opens:** the picture ends on an exact count, 93 (256 wide) or 101 (320 wide). Narrow at 101 but wide at 93: neither gate fires, the picture latch stays set. The switch has 8 counts = 8 processor cycles at the fast speed. The start gates ask for an idle latch, so on the next line there is no picture start.
  - **Why the addresses wander, both chips:** the picture start is what loads FF9F's counter. Without it the counter runs on: 94 counts in view and 20 refresh steps in blanking = 114 words of its 128, so each line begins 28 bytes earlier in a ring of 256 bytes (one word per count: 160-byte rows; 80-byte rows step half as often in view, not run).
  - **1987: usable.** Row step and line counter hang on the visible part of the line, not on the picture start, so rows and frame (263 lines) go on as normal. With 256-byte rows (FF9F D7) and line n stored rotated by 28 n bytes, 362 x 192 dots come out right, every one of 68,780 checked. The pattern repeats after 64 lines. About 10 dots at the far left show refresh addresses.
  - **Luc Dion's photo against the model:** the first line starts at the usual left edge, the last line ends at the usual right edge, junk is at the far left, all as in the model. Seen less than in the model: about 4 dots of junk, not 10, and about 20 dots past the usual right edge, not 30 (counted on the grid, +-1). OPEN: the monitor's own blanking, or the chip's. The photo does not say which GIME; that the rows step fits the 1987 only.
  - **`hwtest/overscan/OVERSCAN.DSK` has run on a real 1987 too** (photo from a tester on Discord, flat panel, 2026-12-26): straight, same corners. Seen: 6 dots of junk at the left, picture up to dot 352 or 353 of 362. Luc's monitor with this same disk: about 4 at the left, up to about dot 350. The displays differ by 2 or 3 dots on both sides, so at least part of it is the display (the flat panel's 6 + 353 is close to 360 dots = 720 samples, the usual window of a video converter).
  - **BLANKING CONFIRMED on both chips, composite, by Luc Dion's scope** (2026-12-26, all-white screen, +-0.2 us on the white, +-0.1 us on the rest). So the chip does not blank early, the dots are lost in the displays. The RGB pins of the real 1987, all three: on 52.0 +-0.2 us, blanked 11.7 us (Luc Dion, scope); model 51.96 and 11.73. VSYNC every 16.75 ms = 263 lines. The CM-8 hides about 4 dots at the left and 12 at the right.

| us | 1986 Luc | 1986 model | 1987 Luc | 1987 model |
|---|---|---|---|---|
| white | 52.0 | 51.96 | 52.0 | 51.96 |
| blanking | 11.7 | 11.73 | 11.75 | 11.73 |
| white end to sync | 1.9 | 1.92 | 2.5 | 2.48 |
| sync | 5.6 | 5.59 | 5.0 | 5.03 |

  - **1986, SHORTER FRAMES, found by Luc Dion on a real chip, explained by the gates:** the start gates are 19 (320 wide) and 27 (256 wide), h5 is not an input, so 51 and 59 fit too while the picture latch is idle; their OR clocks the line counter on its falling edge. If FF99 goes narrow DURING count 19, the start pulse is cut short: the line is counted, but two flip-flops later nothing is left to open the picture. With a pulse of 4 cycles the chip is wide again at 23, and count 51 is a second start: 2 lines counted in one, picture from 51 on (192 dots). With 8 cycles count 27 begins while still narrow: a third start, also cut short, then 51: 3 lines counted. Model: 30 pulses give 233 and 203 lines, only at that one phase, 39 cycles after the overscan window = Luc's 111 against 72. The 1987 counts lines with the visible part of the line and stays at 263.
    - **PREDICTED, then CONFIRMED on a real 1986 by Luc Dion** (2026-12-26, two photos taken before Luc read the corrected prediction; 16 lines, 4-cycle pulse at cycle 111): lines start 129 +-1 dots further right, right edge as usual, they show the first 192 dots of the row, rows go on one by one, picture 176 = 192 - 16 lines tall. At cycle 110, same machine: 32 and 16 lines moved the same way (129 +-1 dots, start of the row, right edge as usual, one row per line), but the picture keeps its 192 lines and the frame its 263. So one cycle decides whether the line is counted once or twice, as in the model. Not measured yet: the picture's height with the 8-cycle pulse. The prediction was: on such a line the picture is 192 dots wide, 128 dots further right than usual, right edge as usual. It shows the FIRST 192 dots of its row (the late start loads the byte counter), so it is moved, not cut at the left. Rows go on one by one. The picture gets shorter, as the line counter runs ahead: with 30 pulses 162 lines (4 cycles) or 132 (8 cycles) in place of 192. One cycle earlier: the same narrow lines, but 192 of them and 263 in the frame.
  - **1986: not usable this way.** Row step AND line counter are clocked by the picture start. Each extended line shows the same 256 bytes again, and is not counted: 191 of them make a frame of 454 lines (CONFIRMED by Luc Dion on a real 1986: 263 + N from 0 to 191 open lines). The picture is also not blanked at the RGB pins during sync there.
- **Carry A16 -> A17:** 28 15099 -> V 13836 -> 15344 -> V 12864, step right at y 15490 -> V 12891 -> step left under row 15660 -> V 12865 -> 26 16183.
- **Inverted step clock of A10, A11, A12:** 31 15447 -> via (17478,15447) -> V 17481, which passes under a strip -> 15238.
- **The usual mistake:** a row that turns a corner runs on as a vertical strip in the upper metal, right over a lower wire that has nothing to do with it. Taken as one wire it joins two signals. A4 and A6 were joined that way at x 20188.
- Two cell types added: the flip-flop of 36 15578, and the same with an inverting switch in front, 34 16078.
- **Corner strips are found by script now:** a strip is bright from one corner to the other, since no row crosses it; a lower wire is cut by dark lines wherever a row crosses. The strips it found were looked at one by one on contact sheets, and about 240 are used (rows joined, the wire beneath left alone).
- 12 8068 is an OR4 with output 8272; row 8098 (NOT attributes on, from inverter 6 9862) only passes over it.
