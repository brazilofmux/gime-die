# Tandy GIME (TCC1014) die analysis

Reverse-engineering the CoCo 3 GIME chip, 1986 (VLSI VC2645QC) and 1987, from die photos.

- **Results:** `FINDINGS.md`
- **Working notes** (every method, number and dead end): `NOTES.md`
- **Write-up page:** https://claude.ai/artifact/FWXp99JqrxmxNtzGMLoWLP (`share/` is a snapshot of the first-pass version)
- **Verilog of the logic read so far:** `verilog/` (row decoders, mode and attribute wires, text pixel path, the 4-bit text colour, the dot clock)
- **C++ model of both chips:** `cpp/`. Needs only a C++ compiler. Runs small test scripts, or a whole CoCo 3 with your own ROM; places not read from the die are marked `GAP` in the source
- **Hardware test for text rows 8–11:** `hwtest/`
- **Cell-by-cell netlist of the 1986 (started):** `netlist/`, one block at a time, wires traced by script from the photos and proved equal to the hand-read Verilog. So far the horizontal timing: the line counter with its decoding gates (`netlist/check_hcount86.py`), and the latches, end of line, clear and x5 driver behind them (`netlist/check_hline86.py`); and the vertical counter with its line decodes and frame latches (`netlist/check_vcount86.py`); and the clock divider with the resets; and the row counter with the row step (`netlist/check_row86.py`); and the mode gates with the dot clock (`netlist/check_dot86.py`); and the whole video address, A1-A18: screen start, row step, FF9F counter, adder and memory refresh (`netlist/check_vlow86.py`, `netlist/check_vhigh86.py`). and all the registers FF90-FF9F, the FF22 copy and the SAM bits with their address decoders (`netlist/check_regsel86.py`, `netlist/check_regs86.py`); and the RAM address pins with RAS, CAS and the write enables (`netlist/check_ram86.py`); and the memory mapper with the gates that decide whether an address is RAM (`netlist/check_mmu86.py`); and the interval timer (`netlist/check_timer86.py`); and the interrupts, from the six sources to the IRQ and FIRQ pins (`netlist/check_irq86.py`); and the palette address, border colours and blanking up to the RGB pin drivers (`netlist/check_rgb86.py`); and the colour number of a dot in every text and graphics mode (`netlist/check_colour86.py`); the fetch of screen memory (`netlist/check_fetch86.py`); and letters, text and graphics shift registers (`netlist/check_font86.py`). `netlist/check_joined86.py` joins all eighteen (1227 cells; the 16 x 6 bits of the mapper and of the palette, the font ROM and the RAM on the board are models; `tools/netpic86.py` lets these cells draw `share/gime86_netlist.png`), runs them from power-on and programs them over the data bus like the processor does: line, sync, frame, the height of the text rows, the dot rate and the bytes per row of every mode come out as measured on real chips or documented
- **The joined chip:** `verilog/gime86_top.v` puts the separately read modules of the 1986 together (video half), `verilog/gime86_chip.v` adds the processor half. `verilog/check_frame86.py` runs whole frames and compares every dot, `verilog/check_chip86.py` drives the chip with 6809 bus cycles, `verilog/boot86.py` boots BASIC on it (bring your own CoCo 3 ROM image), `verilog/check_video86.py` decodes its composite video; `verilog/gime87_chip.v` is the 1987 chip (`CHIP=87` for `boot86.py`), `tools/twochips.py` shows both side by side; `tools/demo86.py` makes `share/gime86_draws.png`

**Credits.** The die scans are the work of **Sean Riddle, Erik Gavriluk and Roger Taylor**, and any distribution must credit them. The 1987 ROM transcription (`rom/gimeraw.bin`, `rom/gimecharset.*`) is Sean Riddle's. The pinout comes from Ty Sopko's revised CoCo 3 schematic.

**Measurements of working chips** used to check the readings: Luc Dion's [gime-measurements](https://github.com/Frozenbeefpie/gime-measurements) (1986 and 1987, CC BY 4.0) and Daniel Spears' [gime-data](https://github.com/coco-workshop/gime-data) (1987, CC BY-SA 4.0). Craig tested the text rows on a 1986 machine.

This repository holds only code, notes and small derived data. The die images, 50x raw frames and stitches (about 250 GB) are not included; get the images from their source. The tools expect them under `1986 GIME/` and `tiles86/`.

Tools need Python 3 with numpy, scipy and Pillow, plus macOS `sips` and `7zz` for the raw frames.

## License
The code and notes are MIT-licensed (`LICENSE`). The license covers neither the die photos nor anything that reproduces them: the ROM contents, and the stitch and map images. Those remain the work of the photographers credited above.
