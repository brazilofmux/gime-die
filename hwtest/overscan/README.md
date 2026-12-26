# Horizontal overscan test (OVERSCAN.DSK), for a CoCo 3 with a 1987 GIME

John Kowalski (Sock Master) found that switching FF99 from 320 to 256 wide and back on every line opens the picture into both side borders, but the addresses then wander.
The logic read from the dies says that the wandering is regular: 28 bytes back on every line. This program stores the rows turned the other way, so the picture should come out straight.
**Confirmed on 26 December 2026:** Luc Dion ran a program of their own on a real CoCo 3, and the picture came out straight. This disk has run on a real 1987 too, with the same result.

## Running it
1. Needs a CoCo 3 with a 1987 GIME, a disk drive or a CoCo SDC, 128K or more. An RGB monitor is best for the colours. Emulators do not show the effect.
2. `RUN"OVERSCAN"`. It says which GIME it found, then waits for a key. The picture takes two seconds or so to unpack.
3. If the picture is scrambled, press the left or right arrow, a step at a time. Four steps next to each other should work.
   - Scrambled and narrow (288 dots): press RIGHT.
   - Scrambled and as wide as a normal 320 picture: try LEFT first.
   - Wide, but still scrambled: the first line is wrong, press UP or DOWN.
4. BREAK restarts the CoCo.

On a 1986 GIME it warns first. There the line counter stops while the border is open: the frame gets 454 lines and the picture will roll.

## What to report
A photo of the whole screen, the date on the GIME (or what the program says), the monitor, and which arrow keys you needed.
Right: a straight grid, a round circle, eight colour boxes, text in both borders. About 10 dots of junk at the far left are expected.

## Files
`overscan.asm`, `overscan.bas`; `build.py` makes `OVERSCAN.DSK` from them (its small assembler knows only what this program needs).
