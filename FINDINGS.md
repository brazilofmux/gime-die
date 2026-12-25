# Tandy GIME (TCC1014) die analysis: 1986 die, first pass

**Credits.** These die scans are the work of **Sean Riddle, Erik Gavriluk and Roger Taylor**, and any distribution must credit them. The 1987 ROM transcription (`gimeraw.bin`, `gimecharset.cs`) is Sean Riddle's. The pinout comes from Ty Sopko's revised CoCo 3 schematic.

The images come from the "Tandy GIME Chip" collection (1986 and 1987 die photos, plus 50x metal frames of the 1986 die). This package holds only what was derived from them: maps, a ROM readout, a cell catalog and tools. Get the images from their source.

Detailed working notes (every method, number and dead end) are in `NOTES.md`.

---

## Results

### 1. Font ROM: read from the 1986 die, identical to 1987
- 64 × 80 bit ROM = 128 characters × 8 rows × 5 pixels.
- It was read by machine from three 1986 photos (acid1/2/3) and majority-voted. It agrees with Sean's 1987 `gimeraw.bin` on every bit: **the font didn't change between 1986 and 1987.**
- VCC's font now has two independent readings against it for chars 0x15, 0x1C and 0x1F. Its 0x0D/0x0E copies are stale (the 0x8D/0x8E copies are right). These fixes went to VCC.
- `Dropbox: 1987 GIME/ROM/gimeraw.bin` is an older, uncorrected copy: the top-level copy rotated 180° with 8 bits different. Use the top-level `gimeraw.bin`.
- Files: `rom/gime86raw.bin`, `rom/gime86raw_vote.bin`, `rom/gime86charset.bin`.

### 2. ROM addressing: the font only knows rows 0–7
- 6 bits (character bits 1–6) select one of 64 word lines.
- A 16-way column select (glyph row bits 0–2 plus character bit 0) picks 5 of the 80 bits.
- The interface block under the ROM is custom periphery, not standard cells:
  - 6 large drivers, which predecode the word lines;
  - 4 identical slices. **Corrected 2026-12-22:** these are word-line (character code) address bits, not column-select bits; see section 7.
- **Consequence:** with 9–12 lines per text row, scan lines 8+ are produced by logic outside the ROM: blank, a wrap of rows 0–3, or something else. `hwtest/` holds a CoCo 3 BASIC program that answers this on real hardware.

### 3. Die map and pinout (1986, VLSI VC2645QC, "TEQUILA")
- 69 pad sites for 68 pins (VDD is double-bonded).
- The pin order and each pad's function are in `maps/pads86.txt`, and the labelled map is `maps/die86_map.png`.
- Blocks:
  - the font ROM;
  - a 2 × (16 words × 6 bits) SRAM, i.e. the 16 MMU and 16 palette registers;
  - 20 standard-cell columns with routing channels between them;
  - the I/O ring.
- **MMU vs palette is settled: right array = MMU, left array = palette.** The earlier working guess was the other way round. Each of the right array's six outputs is traced to the selector for its address bit (A13–A18); the left array's address comes from the pixel colour.
- The 1987 die ("TORTILLA") is a complete re-layout (square, ROM at the top left, 14 + 26 columns). Comparing it to 1986 has to be done at netlist level.

### 4. Standard-cell catalog (1986)
- The logic is built from a VLSI Technology (VTI) 2 µm standard-cell library, almost certainly **VSC10**, whose cells share names with VTI's gate arrays (NA02, NOR02, AOI21, DFP…).
- The cells in all 20 columns were cut out of acid1 and clustered: 2,423 cell instances in 483 types, where 242 recurring types cover 90% of cells.
- The top 100 types reduce to **60 primitive cells**, each averaged into a clean template.
- Named from transistor structure:
  - TAP/FILL (543 instances);
  - INV;
  - NA02 (105);
  - NA03;
  - NA04;
  - probable high-drive INV/BUF and AOI21;
  - low-confidence NOR02/NOR03/OAI21.
- Latch- and flip-flop-sized cells are grouped by size only. Naming them needs their wiring.
- Assumption: the wider diffusion half is P-channel. If that's backwards, NAND↔NOR and AOI↔OAI swap.
- Browse `maps/cells86_catalog.html`. The data is in `cells86/library.json` and `cells86/templates/`.

### 5. 50x metal frames: stitching and tracing (second pass 2026-12-21, corrected 2026-12-22)
- The 15 archives × 285 raw frames form a 75 × 57 raster over the die (scan right to left, bottom to top).
- **The whole standard-cell area is now stitched and traced:** 13 regions, about 15k × 19k metal px. `tools/realign50.sh` registers frame to frame, ties to the metal image, then stitches; `tools/stitchall86.sh` ran the batch.
  - Every region was checked against `gime86metal.tif`: wire tilt within 0.03°, local offset within ±10 px after correction.
  - Origins are in `tiles86/stitch_origins.txt`.
  - Two regions needed a fixed scale (`anchor50 FIXSCALE=1.0139`) because their tie to the metal image anchored on noise.
- **Tracer** (`tools/trace86d.py`), two layers:
  - Vertical metal 1 is supply rails and vertical routing; horizontal metal 2 is tracks on a fixed grid over the cells.
  - Tracks are bridged across supply rails and narrow bright vertical bands.
  - Short verticals inside a cell column are the cells' own metal ("pins") and never join nets.
  - Vias join layers only where a wire ends.
  - A corner counts only if neither wire continues past it.
  - Cells span about ±190 px around the column centre; the rails (−93, +96) lie inside the cells.
- **Cross-stitch follower** (`tools/followx86.py x,y`) and a **net↔cell graph** (`tools/netgraph86.py`).
- **Via classifier** (`tools/viaclf86.py`): template match plus ring features. It was trained on about 180 crops labelled by eye; leave-one-out at p ≥ 0.7 gives precision 1.00 and recall about 0.92 on that set. It misses many pads inside cells.
- **Four of the ROM's character-code address wires are traced most of the way** (called "column-select wires" until 2026-12-22, wrongly; see section 7) (`maps/colsel4_routes.png`).
  - They run down the channels beside column 3 and west across columns 3–6.
  - **Green is driven by a latch:** its wire starts at the output strap of an inverter (type 328) in column 4, y ≈ 19,580–19,650, fed by the D latch just below it. Checked by eye at its junctions, in metal and transistors.
  - **Red and green also each feed the D input of another latch** (instances 638 and 297).
  - **Red is driven the same way,** by the latch in column 5 at y ≈ 17,120–17,310. Its other branch, in column 6 at y ≈ 16,223, is in a cell not read yet.
  - **Now read (2026-12-24):** red is character bit 3 and green bit 4 (not bit 1), both from the third RAM-data register. Blue and yellow are bits 5 and 6, and come from gates that translate the old CoCo 1/2 screen codes (`verilog/gime_oldfont.v`). Older reading: yellow turns a rounded corner at x 19,785 and runs west to a cell in column 6 at y ≈ 14,797. It meets only diffusion contacts there, no gate pad, so that cell is probably its driver; the cell has not been read. It is not a type-149 latch. Blue's end is still unread.
- **Withdrawn after checking** (details in NOTES.md):
  - a "10-latch register bank with a shared enable": it rested on unconfirmed wire ends;
  - several earlier driver attributions.
- **Correction (2026-12-22): the pins are visible.** An earlier version of this file said wire ends show no vias and that finding pins was the bottleneck. That was wrong.
  - Wires overshoot their vias: the pad sits about 25 px *inside* the rounded cap, and the earlier search looked only within 10 px of the tip.
  - The cells' own metal and contacts are visible in the 50x stitches too.
- **Pins from vias** (`tools/viascan86.py`, `tools/viapins86.py`, output `cells86/viapins.json`):
  - In nearly every cell column, vias pile up in two port columns, about −140 and +145 px from the centre. Their midpoint positions the column in x from the metal alone.
  - The track pitch is 34.90 px in all 16 columns measured, which gives a ruler in y.
  - 19 of 55 cell types have pins above chance (99%, windows started at real cell edges). Type 180 has vias at the same five places in 6 of 6 copies (`maps/page/cell_copies.jpg`).

### 6. Cells read at metal and transistor level (2026-12-22)
- **77 cell types** have an averaged metal picture and a matching transistor-level picture in the same frame (`maps/page/metal_cells86.jpg`, `maps/page/metal_transistors.jpg`). 892 of 923 copies were used. Tools: `metalcells86.py`, `acidcells86.py`, `metalsheet86.py`; `look86.py` shows both levels at any spot.
- The old ±20 px limit between the photo sets was largely a constant 20 px vertical error, plus columns drifting 8–17 px sideways. Both are corrected.
- **Type 149 is a transparent D latch with an asynchronous clear or set.** Its 12 transistors were read from the pictures, and a switch-level simulation (`tools/latch149.py`) behaves as a latch for every input, with no shorts or conflicts. Whether the forced value is 0 or 1 depends on which diffusion is N-channel, which is not confirmed.
- **Type 85 is that latch plus a strong output inverter** (type 328). With type 149 alone (56 copies) and type 85 (33), it is one of the most common functions on the die.

### 7. Registers and a data bus (2026-12-22)
- **134 type-149 latches** found by matching the averaged cell along every scanned column (`tools/latches86.py`). Fits are 0.80 or better for all of them and below 0.60 for everything else. Columns 0, 1 and 16 are not covered.
- **Nets on their pins** (`tools/latchnets86.py`): about 90 of the 134 have a traced wire on each input pin.
- **Registers:** 298 latch pairs share a C wire and 300 a CB wire; 276 share both (chance: 10). The largest groups have 8 latches (`tools/registers86.py` lists them). Earlier counts (114 pairs, 21 groups) were low because half the latches were read on the wrong row. The picture `maps/page/latches.jpg` still shows the earlier groups.
- **Shared data buses:** 49 latch pairs share a D wire, all in different registers (5.4 same-register pairs expected by shuffling, P = 0.001). There are two buses: one for the lower-right cluster, one for the upper-left.
- **The lower-right bus is the RAM data bus.** Each RAMD pad feeds an input buffer of the same type (input row at one end, output row about 175 px away), and the buffer outputs reach these latch D inputs:

| Pad | Buffer (column, input y → output y) | Latches (ids in `cells86/latches.json`) |
|---|---|---|
| RAMD0 | 0, 18,505 → 18,330 | 3 |
| RAMD1 | 0, 20,598 → 20,423 | 20, 32, 33 |
| RAMD2 | 0, 21,157 → 20,983 | 19, 27, 29 |
| RAMD3 | 0, 18,085 → 17,910 | 2, 15, 26 |
| RAMD4 | 0, 21,681 → 21,507 | 4, 28, 40 |
| RAMD5 | 0, 21,438 → 21,262 | 12, 18, 34 (by elimination) |
| RAMD6 | 2, 21,712 → 21,536 | 11, 17, 21 |
| RAMD7 | 3, 21,710 → 21,536 | 10, 24, 25 |

  - RAMD6 and RAMD7 connect by tracer alone. The others were followed partly by eye where wires cross cell columns. The crossing of column 1 at y ≈ 20,775–20,845 (bits 1, 2 and 4) runs through a dense cell and is the least certain link.
  - Check: latches 2, 3, 4, 10, 11, 19 and 20 share a clock wire and receive seven different bits. Random assignment would do that about 2% of the time.
- **Correction: the "column-select" wires are character-code bits.** Red carries registered RAMD3 and green registered RAMD4 (first read as RAMD1), so neither can be a glyph row bit. The layout agrees: the four slices drive eight lines that run the full height of the ROM between its two arrays, beside the row decoders. With two more inputs at x ≈ 21,265 and 21,370, that makes six word-line address bits (character bits 1–6). The 16-way column select, which includes the glyph row, must enter at the top of the ROM.
  - All six come from one register, the screen byte's. (Until 2026-12-24 this said two: two wires in one track had been read as one.)
  - The two extra inputs and green land on adjacent rows of one unread cell in column 4 (y ≈ 18,040–18,230). Red's far end is another copy of that cell.
- **The upper-left bus is not traced to pads.** One of its registers has six latches on six different wires; MMU and palette registers are 6 bits wide, but nothing links them yet.
- **A common clear:** one CLR net reaches 27 latches and another 25, probably the chip reset.
- **The ROM's top inputs are found.** Four wires enter there, as a 16-way column select needs, and the five pixel outputs leave beside them.
  - Three of the four meet at one 4-input NAND gate in column 11. Two of those three, plus that gate's output, feed a second 4-input NAND in column 8. Being decoded together fits a row counter, so they are probably glyph row bits 0–2.
  - The fourth feeds the data input of a latch, so it is probably character bit 0.
  - **Crossing flip-flops is safe.** Across 32 copies of the main flip-flop, five wire rows have a wire on both sides 79 times, on neither 79 times and on one side twice. Those rows pass straight through. The same test on 23 copies of column 1's cell confirms the RAMD1, 2 and 4 links.
- **The row counter is found.** The three row wires come from three copies of one flip-flop, in columns 17 (y ≈ 9,566 and 8,098) and 18 (y ≈ 9,317). A fourth copy, in column 19 (y ≈ 8,687), drives a wire that is decoded together with them, so it is almost certainly the fourth counter bit.
  - Correction: an earlier version said wire 2 came from a 3-input gate, and that two NANDs pick out rows 7 and 15. Both were wrong. They rested on a smudge mistaken for a via.
  - One NAND goes low when all four bits are 1. Nearby gates form a set/reset latch that is cleared by that count. What the latch does isn't known yet.
  - **The bit order is known.** Each flip-flop's second output feeds the same input on the next one, so this is a ripple counter: wire 1 is bit 0, wire 2 is bit 1, wire 3 is bit 2 and the column 19 wire is bit 3.
  - **The counter can be preloaded.** Each bit has its own pair of load gates, fed by one of four latches in column 19 (y ≈ 4,300–5,900). They take CPU data bits D0, D1, D2 and D3 for counter bits 0–3, as predicted before tracing, so this is very probably the vertical-scroll register (FF9C).
  - Correction: an earlier version had D4 in place of D2. Two overlapping wires below the palette memory had been swapped.
- **The CPU data bus is found, all eight bits.** It runs from the pads through an interface block; bits 0–5 then pass through the palette memory to the registers. This names the data bit of the register latches.
- **FF98 is found.** Seven latches share one clock pair and take D0-D5 and D7, with D6 missing: FF98's documented layout. Its lines-per-row bits are the column 16 latch at row 6945 (D0), latch 116 (D1) and latch 95 (D2). D0 and D2 feed the logic beside the row counter, through selectors steered by bit 7 of an 8-bit register that is probably FF90 (COCO). 
- **The text/graphics decode is read.** Graphics mode = (COCO = 0 AND FF98 bit 7) OR (COCO = 1 AND bit 7 of a register that takes D2-D7). That is the documented BP bit in CoCo 3 mode and the old video chip's A/G bit (FF22 bit 7) in CoCo 1/2 mode, so that register is the chip's copy of FF22 (since confirmed by its address decoder). Its inverse, "text mode", enables the colour gates. This also backs up the FF98 and FF90 names from a second direction.
- **The "CoCo 3 mode" wire is traced.** The inverse of COCO runs from its latch in column 15 to the colour gates and to ten or so selectors across the chip. It also drives the clear pins of eight latches that run at the crystal rate.
- **Plain hi-res text colours match the documentation.** In CoCo 3 text mode, one gate gives foreground = palette 1 and background = palette 0 when wire C is 0; when C is 1 the colours come from the attribute byte.
  - **C is the attribute enable, FF99 bit 0.** In CoCo 3 mode it comes from a latch on CPU data bit 0, through a gate enabled by the CoCo 3 mode wire. That latch's register takes D0–D4, which fits FF99.
  - **Correction:** earlier versions said C came from a flip-flop running at a quarter of the crystal clock. That was a misread cell. The clock wire only passes over it, which two copies of the cell with no wire there show.
- **The lines-per-row decoder is read** (`tools/lprdecode86.py`). Codes 001, 010, 011, 100 and 101 first fire when the row counter reaches 1, 2, 8, 9 and 10, exactly the documented lines per row; 111 never fires. Code 110 (11 lines) has its own path, not fully traced. The FF98 bits are used when bit 7 of the FF90-like register is 0, which matches COCO = 0.
- **The underline-row decoder is read.** It marks row 7, 8, 8 or 9 for 8, 9, 10 or 11 lines per row, the same rows VCC underlines. It uses both the fourth counter bit and its inverse.
  - **Confirmed on hardware (Craig, 1986 GIME) for all eight settings of FF98 bits 2-0:** none for 0-2, then rows 7, 8, 8, 9, 9 for 3-7. The die predicted row 9 for setting 7, where VCC draws no underline.
- **The Verilog covers the text path from the row counter's decoders to the 4-bit colour.** `verilog/gime_rowdecode.v` (row end and underline), `gime_mode.v` (CoCo 3 mode, text mode, attribute enable), `gime_textpixel.v` (shift-register clear, underline, blink, foreground/background) and `gime_textcolor.v` (all four colour bits). Every gate gives its place on the die, and anything not read is an input marked as such.
  - `verilog/check_text.py` proves with yosys that, in CoCo 3 text mode, these gates together give the documented behaviour for every input: attributes on and off, blink, and underline on the rows seen on hardware. The unread inputs are held inactive for that, and the sense of the invert input is assumed.
  - **Colour bit 3 has no attribute latch.** Its text gate takes only CoCo 3 mode, text mode, attributes on and "foreground pixel". That is why attribute foregrounds use palettes 8–15 and backgrounds 0–7, as documented.
  - Bits 1 and 2 have a second pair of attribute gates with three other enables, not named yet.
  - Left out because they aren't fully read: the graphics and CoCo 1/2 colour terms, the row counter and the 11-line row end.
- **The dot clock is read: FF99 picks one of four pixel rates.** The 28.6 MHz crystal drives a plain synchronous divider (14.3, 7.16, 3.58, 1.79 MHz), and a selector passes one of them: 512/640 pixels and 80 columns at 14.3 MHz, 256/320 and 40 columns at 7.16, 128/160 at 3.58, fewer at 1.79.
  - The selector's gates use HRES bits 2-1 and both CRES bits. HRES bit 0 plays no part.
  - The line names come from fitting the gates to the documented modes. The fit predicted one gate that hadn't been read (the 16-colour modes), and reading it confirmed the prediction. HRES bit 2 is also traced to its latch.
  - All six inputs of these gates are traced back to register bits, including the CoCo 1/2 path: the graphics and GM bits of the chip's FF22 copy, plus a set/clear bit that behaves like the old SAM's V0 (its address decode isn't read).
  - `verilog/gime_mode.v` and `gime_dotclock.v`; `verilog/check_dotclock.py` proves the pixel rate from register bits for every documented CoCo 3 mode and all the VDG modes.
  - This corrects the divider rates given earlier in the notes, which were twice too fast from the second stage on.
- **The CoCo 3 graphics pixels are read, from screen byte to palette number.** An 8-bit register loads the byte in one of three bit orders and shifts by 1, 2 or 4, for 2, 4 or 16 colours. `verilog/check_gfx.py` proves the result against the documented pixel layout for every byte.
  - The bit names of the eight data wires come from the pattern of their 24 connections; they aren't followed back to the memory latches yet.
  - With both colour-depth bits of FF99 on (not documented), the register never loads and the gates give palette 0 for every pixel. **Confirmed on hardware (Luc Dion).** The 1987 does the same: its own gates, a different build, are now read and proved equal to the 1986's.
  - **CoCo 1/2 text colours are read for all four bits and proved** (`verilog/gime_oldtext.v`, `gime_oldsemi.v`). Letters use palettes 12/13, or 14/15 with CSS on. A semigraphics block has one gate per quarter: lit quarters use palettes 0-7 from bits 6-4 of the byte, unlit ones palette 8. VCC does the same. The left/right half is a clock from the divider (crystal / 32, resampled, one cycle per character), let through in text mode when HRES2 is off.
  - **CoCo 1/2 graphics colours are read and proved too** (`verilog/gime_oldgfx.v`, `check_oldgfx.py`): two colours = palettes 8/9 (10/11 with CSS), four colours = 0-3 (4-7 with CSS), for all eight modes.
  - **Old text letters are read from the screen byte to the colour** (`verilog/gime_oldfont.v`, `check_oldfont.py`, proved): codes 0-127 pick the documented characters, inverse where they should be. FF22 bit 4 turns codes 0-31 into small letters and bit 5 swaps ink and paper, as on the 6847T1. Ink is palette 12 or 14, paper 13 or 15.
  - **Correction (2026-12-24):** the old graphics modes get their colour depth from FF22 bit 4 alone, as on a 6847. The earlier reading made it depend on SAM V0 too, from two wires in one track read as one.
  - **The 1987 has the same gates** (`verilog/gime87_oldfont.v`, `check_oldfont87.py`, proved equal): same characters, small letters and inverse letters on both chips.
  - **The 1987's four colour bits are read for every mode** (`verilog/gime87_color.v`, `check_color87.py`): letters, attributes, blocks, old and new graphics. Proved equal to the 1986 for every setting, though built with fewer gates. The attribute gates for semigraphics that can never act on the 1986 are in the 1987 too, and just as dead.
  - **The 1987 underlines and blinks with the 1986 circuit, gate for gate** (`verilog/gime87_textdot.v`, `check_textdot87.py`). Its blink clock is followed to the timer: the phase changes at every second timer expiry, as measured. Three inputs of the underline decoder are placed by elimination.
  - **The latch that splits a semigraphics block into halves is read on both chips** (`verilog/gime_semihalf.v`). It switches to the lower half at line count 5, and only count 15 switches it back. BASIC keeps FF9C at 15, so rows pass through 15 and blocks split 6 + 6. **Prediction, not measured:** with FF9C = 0 to 10, every line of every block shows the lower half (`hwtest/SG4HALF.BAS`).
  - **Semigraphics are read from the screen byte to the colour on both chips.** The signal that picks the left or right half of a block (`verilog/gime_semiside.v`) was followed to its source: crystal/32, taken by the same pulse that loads the character. Run clock by clock, it gives 16 clocks of left, then 16 of right. With `$FF99` bit 4 on, only the left half can show; Luc Dion saw exactly that on both chips.
  - **1987: the four colour bits are followed to the palette address** (`verilog/gime87_paladr.v`). Each shares a two-way switch with the processor address bit of the same number, A0 to A3; both sides were followed separately and all four match. The registers' clear is the chip's reset, and so is the clear line of the line logic, whose source had been open.
  - **1987: RAM data reaches the processor through eight latches, one per bit, each with its own bus driver** (`verilog/gime87_ramread.v`). All eight drivers are switched on by one signal, "the address is RAM". All eight bits are followed to the data bus.
  - **1987: the processor's byte is taken from RAM in one crystal clock out of 16** (`verilog/gime87_ramtake.v`, proved): clock 5 or 7. A select decides, very likely address bit A0 (even or odd byte). The picture's two bytes come at clocks 13 and 1. So three RAM bytes per 0.56 us, two for the picture and one for the processor.
  - **1986: RAS, CAS and the write enables are made by the same gates as on the 1987** (`verilog/gime_ramctl.v`, proved equal). So both chips have the same RAM cycle. On the 1986 all four signals are followed to their pads, and the speed setting's wire back to the SAM bit that a write to FFD9 sets. The bank is chosen by the processor's address bit A0.
  - **Both chips: the processor clocks E and Q are read back to the crystal** (`verilog/gime87_eq.v`, `check_eq87.py`; the 1986 has the same circuit, `gime_eq.v`, `check_eq86.py`). At both speeds E falls 3 to 5 crystal clocks after the GIME has taken the processor's byte from RAM, and before the leftover byte of the next slot arrives at 0.89 MHz. Proved also for speed changes with FFD8/FFD9: no cycle loses its byte and no E pulse is cut short.
  - **How one memory access gives two bytes** (`verilog/board_ram.v`, `check_ramboard.py`). Two chips on the CoCo 3 board sit between RAM and GIME: while CAS is low a 74LS244 shows the even byte, and when CAS rises a 74LS374 catches the odd byte and holds it. The GIME's gates take the bytes in that order. On the 1986 the RAM data pins have no output transistors: they are inputs only, and the processor's writes go around the GIME. No byte depends on an assumed delay (corrected 2026-12-24: an earlier version said the processor's even byte needed about 35 ns).
  - **The processor data pin circuit, both chips** (`verilog/gime_cpuport.v`, `check_cpuport.py`). One wire decides the direction: when the chip does not drive a data pin, the pin drives the chip's inner bus. Two results. On a write to RAM, the RAM read latches and the processor's byte drive the inner bus at the same time; no register listens then, so no data is harmed. And when an empty register is read, nothing drives the inner bus, so it keeps the byte of the cycle before. That likely explains the `$1B` Luc Dion measured on 1987 machines: it is the last byte of the ROM, which the 6809 reads in the dead cycle just before. `PRINT PEEK(&HFF80)` was predicted to give 126, the byte before the read in BASIC's PEEK; **a real 1986 gives 126** (tested by Leep, 24 December 2026). Luc Dion has since run `hwtest/LEFTOVER.BAS` on both chips: PEEK gives 126 on both, and an `LDA` with a full address gives 27 (`$1B`) on the 1987, as predicted, but 0 on the 1986 (8 with a cartridge straight in the slot), where we had predicted 27 too. Likely reason: in PEEK the byte before comes through the GIME itself, while in the LDA case it comes from the ROM outside, and on the 1986 it fades from the wires before the chip closes its inputs.
  - **1986: when the processor reads and writes the palette and the MMU registers** (`verilog/gime_arrayrw.v`, `check_arrayrw.py`). The page (FFB0-FFBF or FFA0-FFAF) AND the clock E AND the read/write pin, two gates each. Neither memory drives the data bus for any other address, so they do not affect empty registers. (No pull-down was found on the die, and none is needed: see the item above.)
  - **1986: when the chip answers a read, and when it takes a byte from RAM, are read** (`verilog/gime_cpurd.v`), proved the same as the 1987. It drives the processor's data pins for every read of RAM and of FF80-FFDF. RAM bytes go through eight latches, one per data bit, which open at crystal clock 5 of 16 for even addresses and 7 for odd ones.
  - **Correction:** with FF90 bit 3 on, the MMU is bypassed for FE00-FEFF only, not FE00-FFFF as first written. One input of the gate (NOT A8) had been missed. Page FF is never RAM, so programs see no difference.
  - **1986: the gates that decide whether an address is RAM are read** (`verilog/gime_ramsel.v`). Seven terms, like the 1987, and proved to give the same answer for every address and mode. The answer is the documented one: RAM everywhere except the last 32K of the 512K map and page FF, unless the all-RAM bit is set, or FF90 bit 3 asks for RAM at FE00-FEFF.
  - **The start-up ring's timing is settled on both chips** (`tools/clkring86.py`, `verilog/check_ring.py`). Its two latches add a whole crystal clock, which an earlier reading had missed. Every load of the pixel register then holds exactly one dot clock edge, in every documented CoCo 3 mode, and the ring starts correctly from every power-up state.
  - **When the RAM address pins switch from row to column is read on both chips** (`gime_colsel` in `verilog/gime_ramctl.v`). The row half (A1-A8, A17) comes first; the switch comes one crystal clock after RAS falls and one before CAS falls.
  - **1987: the whole RAM cycle is read back from the RAS, CAS and write enable pads** (`verilog/gime87_ramctl.v`, proved clock by clock). Each 16 crystal clocks hold one RAM access for the processor and one for the picture. RAS is low for 5 clocks; CAS falls 2 clocks after it and rises half a clock after it (corrected 2026-12-24). The picture's access always happens. The processor's happens only when its address is RAM, and at 0.89 MHz only every second time.
  - **1987: the write enables WE0 and WE1 are read back from their pads** (`verilog/gime87_we.v`, rules proved): one bank at a time, never during a read. The signal that picks the bank is the same one that moves the read slot, so very likely address bit A0.
  - **1987: the text dot register has seven cells, D0 to D6,** each with a driver to the CPU data bus. D0 comes first in the chain and has no load input.
  - **1987: the four colour registers run on the dot clock,** the same wire as the text dots, sync and side border.
  - **Text bytes are run clock by clock on both chips** (`check_fetchseq.py`): each character meets its own attribute byte, at 32 to 80 columns.
  - **The chip has a set of attribute colour gates for CoCo 1/2 semigraphics that can never switch on.** They need attributes on with A/G off in CoCo 1/2 mode, and no gate gives that. Proved for every register setting; why they're there is not known.
  - **A known hardware oddity explained:** Robert Gault found that on a 1986 GIME, FF99 with HRES = 1xx spoils PMODE 4 so that only bit 7 of each byte counts ([Nick Marentes' page](https://nickmarentes.com/ProjectArchive/256mode.html)). On the die that bit isn't masked in CoCo 1/2 mode, and it makes the dots four times too slow. `verilog/check_ff99old.py` proves the rates. The 1987 has the same rate gates and the same unmasked wire from FF99 bit 4, and Luc Dion measured the effect on both chips.
  - **No sign of a 256-colour bypass at the graphics shift register:** its upper four bits go only to its own shift gates. The palette and DAC side isn't read.
  - **When it loads is read:** one byte per 64, 32, 16 or 8 crystal clocks, picked by the top two HRES bits and text/graphics. `verilog/gime_load.v`; `check_load.py` proves it is one load per byte in every documented mode. The clock divider has a sixth stage, crystal / 64, for the slowest rate. The 1987 has the same gates (`verilog/gime87_load.v`, proved equal), at the same place in the count along the line. The pulse falls in the same one of the 8 crystal clocks on both chips, so both load a byte at the same moment. The gates that pick the memory slots are also the same eight on both chips (`verilog/gime87_fetch.v`, proved equal); each slot brings two bytes, and on the 1987 the way both are held until they are needed is read as well. Run clock by clock, the gates give the pixel register every byte once and in order in all four graphics widths (`check_fetchseq.py`). The 1986's gates for both bytes are the same, term for term, and so is the pulse that takes the second byte (`check_fetch87.py`). The switch that hands the held bytes to the pixel register is read on both chips too, with the same select gate, and the same run now covers both.
  - **FF99 is placed in full.** Bits 5 and 6 (lines per field) are latches 23 and 22 in column 5. Both go to a single one-of-a-kind cell in column 4 and nowhere else. Bit 7 is stored but its outputs are not connected. 
  - **The modules are joined, and the 1986 chip draws whole pictures** (`verilog/gime86_top.v`, `check_frame86.py`; picture: `share/gime86_draws.png`). 63 video settings, every dot right: all CoCo 3 text and graphics widths, line heights, 60 and 50 Hz, scrolling, and the CoCo 1/2 modes. Where real chips differ from the documentation (40- and 20-byte rows, 16 colours in narrow rows) the joined chip does what Luc Dion measured. A few pieces are taken from the 1987 (listed in the file).
    - **The processor half is joined too** (`verilog/gime86_chip.v`, `check_chip86.py`): the chip now runs from the 6809's pins. Thousands of random reads and writes through the mapper, ROM map, all-RAM mode and both speeds give the documented byte every time; 16 pictures set up by register writes alone come out right in every dot while the processor keeps the bus busy; timer, border and input interrupts have the measured periods.     - **BASIC boots on it** (`verilog/boot86.py`, picture `share/gime86_boots.png`): the CoCo 3 ROM starts, shows its banner and takes typed commands. `PRINT PEEK(&HFF80)` gives 126, as on real chips. The 6809, the PIAs and the board are models; the ROM is not in this repository.
    - **Composite video is joined, and it gives the colours of a real machine** (`check_video86.py`, picture `share/gime86_tv.png`). Decoded like a TV does, all hues follow Luc Dion's photo of a real 1986, with FF98 bit 5 off and on; so do the colours that fine black and white patterns make. The time from picture to sync (6.15 us) and the sync width (5.59 us) equal his scope readings. The one double hue step read in the gates, between hues 11 and 12, is visible in the photo.
    - **The 1987 chip is joined too** (`gime87_chip.v`; `check_frame87.py`, `check_chip87.py`, `check_video87.py`; picture `share/gime_both.png`). It draws 66 video settings right in every dot, boots BASIC, and shows the 1987's own behaviour as measured on real chips: the 32-byte row fault in place of the 40-byte one, timer period N + 1, palette marks of 3/4 of a cycle, a start address taken during field sync, a later and shorter line sync. Some small parts are taken from the 1986; the file heads list them.
    - Joining showed what no single module could: the slow clock stages start again at every line end, rows count when horizontal sync ends, and the line number steps on the picture start, not on sync. All three wires were then found on the die.
  - **The vertical line counter is read.** Nine ripple stages; the frame ends at line 261 (60 Hz) or 312 (50 Hz), and line 0 lasts two lines, so a frame is 263 or 314 lines, as measured. (Earlier versions said 262 or 313. Wrong; Luc Dion's measurements showed it.) First and end lines: 192 = 41 to 233, 199 = 39 to 238, 225 = 24 to 249 at 60 Hz; 192 = 68 to 260, 201 = 64 to 265, 225 = 51 to 276 at 50 Hz. `verilog/gime_vcount.v`, `check_vcount.py`.
  - **The 1987 starts and ends the picture on the same lines as the 1986**, in every setting. The gates are the same, in other places on the chip. `verilog/gime87_vcount.v`, `check_vcount87.py`. The wiring between the gates is followed; which line number each decoder stands for is partly taken from the 1986.
  - **The bytes-per-row adder is read.** Address bits A3-A8 step together once per row, by 16, 32, 64, 80, 128, 160 or (HVEN) 256 bytes, all exact. Two lengths are not: 40-byte rows lack one carry gate into A8, so one row in 32 should lead 256 bytes too low, and 20-byte rows step by 16. **Both confirmed on a real 1986 chip by Luc Dion**, and the 40-byte one again by Craig with `hwtest/ROW40.BAS`; the 1987 has no 40-byte fault. `verilog/gime_vrow.v`, `check_vrow.py`.
  - **How the 1987 fixed it (read on the 1987 die).** The same gates, plus one: the 32-byte term of A8 takes a5 OR (a3 AND a4) instead of a5. The new gate ignores the 40-column bit, so 32-byte rows on a 1987 jump 256 bytes too far once in 8 rows when the screen starts 24 bytes past a multiple of 32. **Predicted from the die, then CONFIRMED on real chips by Luc Dion** with `hwtest/ROW32.BAS`: the 1987 jumps at rows 8, 16 and 24, the 1986 never, and all 24 rows match the gates on both. `verilog/gime87_vrow.v`, `check_vrow87.py`.
  - **Its row-length selects are traced back to FF99.** A 2-to-4 decoder picks 16, 32, 64 or 128 bytes from HRES1, HRES2, text/graphics and the attribute bit, and matches the documented table in every mode. It also agrees with the fetch gates, which were read separately. The extra "times 5/4" wire for 40/80/160-byte rows is HRES0 by its use (next item), but its driver has not been found. `verilog/gime_vsel.v`, `check_vsel.py`.
  - **The scan-line position counter is read.** Seven bits, one count per 4 pixels of a 320-pixel line. The picture window runs from 19 to 101 in 320/640-pixel modes and from 27 to 93 in 256/512-pixel modes: 80 + 2 and 64 + 2 counts, both centred on 60. A wider window runs from 16 to 109: the visible line with its borders (corrected 2026-12-23, was 10; the count-10 gate opens only the colour burst). The 1987 has the same numbers, 16 to 109 included (an earlier 110 was a misread bit). The FF9F horizontal offset counter loads once per line, at the picture start. Its clock is the crystal divided by 16, traced to the divider. Not read: its clear, so the full line length is not proved. `verilog/gime_hcount.v`, `check_hcount.py`.
  - **The RAM address selectors are found.** Nine 4-to-1 selectors, as many as there are RAM address pins (Z0-Z8). All nine share two select wires, both traced to the clock divider. One changes every 8 crystal clocks and also clocks the scan-line counter. All nine are matched to their pins. Z0-Z7 carry A1-A8 in one half and A9-A16 in the other; Z8 carries A17 and A18. A5 and A11 are followed from pad to selector, several others in part, the rest by pattern. (An earlier version said A1-A9 / A10-A18 with A9 on Z8. Wrong.)
  - **The video address is a sum.** The gates before the video inputs add the FF9F counter to the row start: full adders for A3 and A4, half adders with a rippling carry for A9-A11, A13, A14. `verilog/gime_vsum.v` proves the sum, with the bits not yet read filled in by the same cells. A5-A8 are read since (next item), and so is the whole carry chain from A3 to A8: it starts from a hard 0 (a tie cell at A3), and each link is followed to its inverter. A12 and A15-A18 are read too, so the adder is complete, A3 to A18.
  - **The memory refresh is found, on both chips.** Outside the visible part of each line, four switches take address bits A5-A8 away from the picture and give them the low four bits of the scan-line counter instead (A5 = bit 1, A6 = bit 2, A7 = bit 3, A8 = bit 0). A1-A4 keep coming from the horizontal counter. That reaches all 256 rows of the RAM chips in 16 lines, about one millisecond. The switches are driven by the horizontal blanking signal itself. The 1987 is the same, with the same four bits on the same address lines, all followed from switch to flip-flop. The horizontal counter's clock is read too, on both chips, and it is the same circuit. In the visible part it follows the row length, one step per two bytes. In the blanked part two gates force it to the fastest rate, crystal/16, in every mode. That gives 20 steps where 16 are needed. `verilog/gime_refresh.v`, `check_refresh.py`, `check_xclk.py`.
  - **The ROM select and the S0-S2 device codes are read on both chips and are equal** (`verilog/gime_romsel.v`, `gime_devsel.v`). On the 1986 the codes are followed to the pins.
  - **FF91 bits 1 and 2 cannot be set on a CoCo 3 (both chips).** They are stored only while the TEST pin is low, and the board ties it high (4.7K to +5 V). With TEST low the S pins carry the composite video level as a 3-bit number.
  - **The memory mapper is read on both chips, address side and outputs** (1987: `verilog/gime87_mmu.v`, proved to do the same; every switch, both select wires and the enable gate are traced on that die). 1986: Four selectors pick one of 16 registers: normally from A13, A14, A15 and FF91 bit 0 (the task bit), and from A0-A3 when the processor addresses the registers themselves. Each of the right-hand array's six outputs then runs to its own two-way selector and on to A13-A18. One wire switches all six: mapper on = FF90 D6, except when FF90 D3 is 1 and the address is FE00-FEFF. Both match the documentation (MMU enable, constant RAM at FExx). With the mapper off, A13-A15 come from the pins and A16-A18 are 1: A16 and A17 are tied to the supply rail, A18 is inferred. (An earlier version said three gates supply A16-A18. Wrong.) A0-A3 and A13-A15 are all traced from their pads. (The A0/A1 conflict reported earlier was a wrong starting pad.) Not read: the senses of the selects and the array outputs. `verilog/gime_mmu.v`, `check_mmu.py`.
  - **The register address decoders are read, so register names no longer rest on use alone.** The gate that recognises the address is followed to the latches it clocks for FF90, FF91 (so the task bit's register is confirmed), FF92, FF93, FF94, FF95, FF98, FF99, FF9A (border), FF9C, FF9D, FF9E and FF9F. The MMU's register select is on for FFA0-FFAF (first given as FFA0-FFBF, corrected 2026-12-24). A write clock is on only while E is high and R/W is low, so a register closes when E falls; all three control wires are followed to the pins. The chip's FF22 copy is confirmed, and it takes a write only while FF23 bit 2 is 1, as the CoCo's PIA does. `verilog/gime_regsel.v`, `check_regsel.py`.
  - **The interrupt logic is read, from the sources to the IRQ and FIRQ pins.** There are two copies. Each source is ANDed with its enable bit (FF92 for IRQ, FF93 for FIRQ), and the result clocks a flag. The flags are collected and gated by FF90 bit 5 (IRQ) or bit 4 (FIRQ). The bit order is the documented one: timer, horizontal border, vertical border, serial, keyboard, cartridge. The three pins (IL0-IL2) are inverted inside, so a falling edge counts, on both chips. The two border interrupts are the same signals that switch the border colour. The horizontal one comes 19 counts before horizontal sync on the 1986 and 20 on the 1987 (32-column widths), and Luc Dion's measurements give exactly these numbers. The vertical one, and the step to the next text row with it, comes at the left edge of the picture on the 1986, so 8 counts earlier in the 40-column widths. On the 1987 it always comes at count 16 of the line. Luc's measurements show the same pattern. Horizontal sync and the horizontal border leave the chip two dot clocks after the line counter calls for them, so they shift a little with the video mode. The shifts worked out from the gates (`tools/syncphase.py`) equal the ones Daniel Spears measured, in all four dot rates. Reading FF92 clears the IRQ flags. Reading FF93 clears the FIRQ flags. The clear is a short pulse just after the read, on both chips, so the flags hold still during the read (`verilog/gime87_irqclr.v`). The pulse lasts at most 0.07 us on the 1986 and 0.28 us on the 1987; an event inside it is lost. Not measured. Four of the six FIRQ event gates are by pattern. Setting an enable bit while its event is already active sets the flag at once: predicted here, **and measured on both chips by Luc Dion**. `verilog/gime_irq.v`, `check_irq.py`.
  - **The scan line's end is read.** The line counter clears itself: a decode of 112 goes through a flip-flop back to the clear, and count 0 lasts twice, so a line is 114 counts, 63.70 us (measured 63.71). The horizontal sync latch is set at 112 and cleared at 8, and it is the timer's slow clock. That makes sync 10 counts (5.59 us) on the 1986 chip; 1987 chips measure 9. **Confirmed on a 1986 by Luc Dion: 5.6 us +-0.1; the same setup gives 5.03 on a 1987, where sync starts one count later (113) and ends at the same place** (`verilog/gime_hline.v`). **Read on the 1987 die too:** its line ends at 113 and count 0 comes once, sync is set at 113 and cleared at 8 = 9 counts, and all other line decodes equal the 1986's (`tools/hline87.py`).
  - **HSYNC and VSYNC are followed to their pins.** The HSYNC pin and the timer's slow clock are the same wire. Both sync signals go through the same kind of strong driver to their pads. One more cell combines them into a composite sync, HSYNC XOR VSYNC, which goes on to a group of gates in columns 11 and 12. The inversion in the pad cells is inferred from the measured pins.
  - **The palette is followed to the R, G and B pins, all six bits.** The order is the documented one, R1 G1 B1 R0 G0 B0. Each bit passes a flip-flop, an inverter, a two-way selector (palette or border) and a strong driver. `verilog/gime_rgbout.v`.
  - **The border colour is followed from FF9A to the RGB switches, with both blanking signals.** All six bits land on the documented colour. The border is forced to black outside counts 16-109 of the line and for 7 lines around field sync. In CoCo 1/2 mode the colour comes from FF22 instead; the gates give green or buff round graphics, black round text, and a coloured text border when FF22 bit 6 is on and bit 5 off. The old red wire's driver is not found. `verilog/gime_border.v`. **Confirmed on a 1986 and a 1987 by Luc Dion:** in 32-column text FF22 = 40/50 hex gives a green border, 48/58 orange, 60 to 78 black.
  - **One "outside the picture" wire does three jobs:** it switches the RGB outputs to the border, it is the vertical border interrupt, and it holds the start address (FF9D and FF9E together) loaded for the whole vertical border. So a start address written during the picture waits for the next border. (1986. The 1987 takes the start address only during vertical sync: its address flip-flops load on the row step, and in the border a switch feeds vertical sync to it. Luc Dion measured this difference on real chips before it was read here: gime-measurements, section 4, CC BY 4.0.)
  - **The composite video logic is read and followed to the pin.** The 3.58 MHz colour clock runs through eight latches in half-crystal-clock steps, giving 16 phases. Colour bits 0-3 pick the hue; neighbouring hues are one step apart, and one of the 16 steps is skipped between hues 11 and 12. Hue 0 and colour 63 have no colour. FF98 bit 4 turns off colour and burst; FF98 bit 5 goes to the burst gate, on hue 3 / hue 11. **Confirmed by Luc Dion on a 1986 and a 1987:** bit 5 turns every hue by half a circle and leaves greys alone; bit 4 leaves 4 grey levels. The top intensity swings less than the others. Three result wires each go through one strong inverter to the pin's cell. Weights of 4, 2 and 1 would give exactly the NTSC levels for sync, white and burst, but the pin's cell does not visibly have those weights. **Measured by Luc Dion** at the composite jack: 3.9 : 2.2 : 1 on a 1986 and 3.5 : 2.3 : 1 on a 1987. So the weights are unequal and near 4 : 2 : 1; the step from colour 16 to 32 is smaller than that gives, not explained. The colour burst lasts from count 10 to 15 of each line: ten cycles of the colour clock, two counts after sync. `verilog/gime_composite.v`, `check_composite.py`.
  - **The timer is read.** Twelve ripple stages in three groups of four, loaded with the inverse of FF94/FF95 and counting up, so it counts down from outside. Reaching zero is registered one clock late, and the reload is then held for a full clock. So the period is N + 2 clocks, the 1986 chip's known figure, now with its cause. Value 0 gives one event and stops it. FF95 bits 4-7 were found on the way. FF91 bit 5 picks its clock through three NAND gates: 1 = the crystal divided by 8 (279.4 ns), 0 = a line-rate clock, not yet followed back to the sync generator. `verilog/gime_timer.v`, `check_timer.py`.
  - **The 1987 timer is read too, and it is a different circuit** (`verilog/gime87_timer.v`). All 12 bits count together on one clock, and a load needs a clock edge. Reaching zero sets the interrupt on the same edge that reloads, so the period is N + 1. The 1986 takes one clock more, N + 2. To make a write to FF94 take effect at once even on the slow line clock, the chip switches the timer to the fast clock for as long as FF94 is being written. That explains two oddities Luc Dion measured on a 1987: writing 0 to a running timer raises the flag at once at 0.89 MHz, and at 1.79 MHz only if the write falls within the 9 cycles of horizontal sync. Ten of Luc's 1987 cases come out right.
  - **The 1987's horizontal offset counter (FF9F) is complete** (`verilog/gime87_xcount.v`): seven of the same counter cells, all data and carry links and the load followed. It takes FF9F once per line at the picture start, like the 1986. A load needs a step of the counter's own clock, and a proof shows exactly one step falls in the load pulse in every mode.
  - **The die agrees with published measurements.** Luc Dion ([gime-measurements](https://github.com/Frozenbeefpie/gime-measurements)) and Daniel Spears ([gime-data](https://github.com/coco-workshop/gime-data)) measured working chips. Five predictions made here are confirmed, all the 1986 timer cases match, and one error of ours (the frame length) was found and explained. Table in NOTES.md.
  - **The old SAM's bits are confirmed by address.** V0-V2 and F0-F6 are set/clear pairs on FFC0-FFD3, even address clears, odd sets. They were named from use before, and the addresses agree for every pair whose inputs are read (F0's are not, F1's half). The processor speed bit (FFD8/FFD9) and the map bit (FFDE/FFDF) are found too, less certainly. (An earlier version said there is a decoder for FF9B. Wrong: that gate serves FFCB.)
  - **The whole screen start address is mapped, A3-A18.** FF9D and FF9E load sixteen counter stages. In CoCo 1/2 mode seven switches replace bits A9-A15 with the SAM's display offset; FF9D bits 5-7 and FF9E bits 0-5 still count, FF9D bits 0-4 and FF9E bits 6-7 are ignored. `verilog/gime_vstart.v`, `check_vstart.py`. The switch direction and the names F0-F6 are inferred. The FF9E bits 6-7 result differs from VCC and is **confirmed by Luc Dion on a 1986 and a 1987**.
  - **FF9F and FF9E are found with their counters.** FF9F's bits 0-6 (horizontal offset) load a seven-stage counter. Its bit 7 (HVEN) stops exactly the five stages for address bits A3-A7 of the FF9E counter, while A8 can still step once per row: that is the documented 256-byte virtual row. (An earlier version of this line took the FF9F counter for FF9D/FF9E.) Not read: what starts the loads, and the path to the address pins. `verilog/gime_vaddr.v`, `check_vaddr.py`.
  - **FF99 lines-per-field = 10 (the "210" question) is decoded but not connected.** The cell is a full 3-to-8 decoder and its two outputs for 10 end at the cell edge. So no first line and no end line are ever chosen. The first line and the end line flip a latch that says "picture" or "border". With 10 the latch never flips again, so it stays as it was: endless picture if FF99 was changed inside the picture, endless border if not (**confirmed on hardware by Luc Dion**). The vertical border interrupt never comes either, because it is the same signal. Luc sees the same on a 1987 chip.
    - **The same on the 1987 die:** the decoder is there (column 20) beside the line counter, and its two outputs for 10 are capped at both ends. Its other gates are only partly read.
  - **Fetch slots, partly read:** once per 16 crystal clocks the chip may take a word of screen memory; gates pick every slot, or one in 2, 4 or 8. That is half the byte rate in every mode, so two bytes per slot (inferred). Text with attributes gets twice as many. `verilog/gime_fetch.v`, `check_fetch.py`. A seventh divider stage, crystal / 128, serves the slowest mode.
  - Not read: the second half of the hand-off between the memory registers, the address counter, and the line shifted in behind the byte.
- **Six more latches in column 16** (`tools/latches16_86.py`): 140 in total, 116 with a data bit. The counts below are for the original 134.
- **110 of the 134 latches now have a data bit:** 74 on the CPU bus and 36 on the RAM data side. No register has the same bit twice. Seven of the CPU labels depend on wires passing straight through cell columns.
  - On the RAM side, three 8-bit registers share the same eight wires, which matches the character, attribute and CPU-read latches on Craig's block diagram.
  - On the CPU side, one register has all eight bits. Apart from the scroll register, none is matched to a documented address yet.
- **Rows 8 and up are blank: read from the die, now confirmed on a real CoCo 3 with a 1986 GIME (Craig).** The five ROM pixels load straight into a shift register, and the register's clear is NOR(counter bit 3, reset). So from row 8 up the glyph is cleared, even though the ROM is still addressed with rows 0–3. The underline joins after the shift register, so it still shows on row 8 or 9.
  - **Hardware check (Craig):** the C with cedilla shows one dot under it in every lines-per-row mode. That dot is font row 7; nothing repeats below it.
  - The underline gates also take attribute bit 6 from latch 16, the documented underline enable. That confirms the decoder's name.
  - The same gates take attribute bit 7 (blink) from latch 7, a blink phase from a flip-flop (it changes at every second timer expiry: read on the 1986, measured by Luc Dion on both chips), and the attribute enable, C (FF99 bit 0), with its inverse. The clock divider described here in earlier versions is real, but it does not drive C.
  - Earlier versions said no link from bit 3 to the pixels had been found. The tracer had stopped at a gate the wire passes through.
  - For VCC: its font is already blank on rows 9–11. Only code 0x00 (Ç, and its copy 0x80) has a pixel on row 8, which the chip can't draw.

## Remaining jobs (to resume)
1. **Read the other common cell types** the way type 149 was read, and check each with a switch-level simulation.
2. **Fix the tracer's known misses:** some rounded corners, and wires lost where they cross supply rails.
3. **Improve via detection inside cells,** and cover column 16, which straddles two stitches.
4. **Connect wires to pins,** starting with where counter bit 3 goes, the unknown inputs of the column 16 gates, and where the row latch goes. Then:
   - (done: the fourth bit clears the pixels on rows 8 and up; `hwtest/` can confirm it on hardware)
   - name latches and flip-flops from their wiring;
   - explain how the CVIDEO pad cell weighs its three inputs; find the driver of the old red border wire (column 12 13483 and 13727);
   - build a netlist, then Verilog.
5. **Smaller items:**
   - map the 1987 pinout;
   - extend the cell catalog past the top 100 types;
   - confirm the P/N assumption from one power-rail connection.

---

## Contents
| Path | What |
|---|---|
| `NOTES.md` | full working notes |
| `rom/` | ROM readouts (1986 machine-read, 1987 Sean Riddle) |
| `maps/` | die map, pad list, cell catalog, tracing-test images |
| `cells86/` | per-column cell strips, clusters, templates, `library.json` |
| `tiles86/` | 50x thumbnails, quarter-scale frames, stitches, `reg50.json` (large: ~68 GB) |
| `tools/` | all scripts (Python 3 + numpy/scipy/Pillow; macOS `sips` and `7zz` for the raw frames) |
| `docs/vti/` | VTI gate-array, cell-based design and ASIC manuals (from bitsavers) |
| `verilog/` | Verilog of the logic read so far, with a check script (needs yosys) |
| `hwtest/` | CoCo 3 test for lines-per-row / rows 8–11 |

Main tools:
- **Font ROM:** `rom86_extract.py`, `rom86_vote.py`, `rom86_decode.py`.
- **Die map and pads:** `diemap86.py`, `pads86.py`.
- **50x frames:**
  - `procq50.sh N x0 y0 x1 y1` extracts quarter-scale frames for a box;
  - `reg50.py` registers each archive;
  - `stitch50.py x0 y0 x1 y1 out.png` stitches a box.
- **Cells:** `cellpieces86.py` cuts out cell pieces, then `cellsplit86.py`, `cellcluster86c.py` and `cellmerge86b.py` (in that order) split, cluster and merge them. `celltemplates86.py` makes the averaged templates, `cellcomposite86.py` flags composites, and `tview86.py` renders templates for viewing.
- **Tracing:**
  - `realign50.sh` and `stitchall86.sh` stitch regions;
  - `trace86d.py` traces nets;
  - `followx86.py` follows a net across stitches;
  - `netgraph86.py` builds the net↔cell graph;
  - `whichcell86.py` names the cell at a metal point;
  - `viaclf86.py` scores vias;
  - `rawview50.py` shows a point in every raw frame;
  - `latchnets86.py`, `busbits86.py` and `registers86.py` give each latch's wires, its data bit, and the registers;
  - `viascan86.py` finds every via pad, and `viapins86.py` builds pin maps from them.
  - `metalcells86.py`, `acidcells86.py`, `metalsheet86.py` and `look86.py` make the matched cell pictures; `latch149.py` simulates type 149.
  - Superseded: `pinmapsall86.py` and `edgepins86.py` (pins from wire ends).
  - Older: `trace86b/c.py`, `follow86.py`, `overlay86.py`.

Coordinates: unless stated otherwise they're gime86metal.tif pixels (28708 × 24298). acid1 is the same image turned 180°.
