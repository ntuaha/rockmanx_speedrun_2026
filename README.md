# Rockman X (Super Famicom): the ending in 3:29

[繁體中文](README_zh.md) · [Website and videos](https://ntuaha.github.io/rockmanx_speedrun_2026/)

Two controllers write a program into the Japanese version of Rockman X and call the ending. Power-on to the last input is **12,567 frames (3:29.11)**. No patched game and no memory edits.

**Status: it works only in BizHawk's BSNESv115+ core.** The Snes9x core loses sync by stage select. No real console has been tried. The run has not been submitted or checked by anyone else.

## Replay it
1. Bring your own Japanese ROM (none is provided). Its SHA1 must be `86C18BA1FC762B6D0BCDEE7314A29B5C97CAC082`.
2. Open it in BizHawk 2.11 with the BSNESv115+ core, and allow opposing directions.
3. Play `runs/v2_first_lamp.bk2`.

## How it works
1. **Overflow.** The first lamp in Spark Mandrill's stage (object type `37`, x=`$05F6`). Three things must happen together:
   - Walk past the lamp and turn back, so it reappears from the left. In that case it does not work out its length first.
   - The slot it lands in still holds `A604` at `+$36`, left by a rail spark (type `45`).
   - A shot hits it within a few frames, which runs the switch-off code at `$87:A8DA`.

   That code uses `A604` as its length and writes `FF` from `$0000` to `$0DE1`, over the stack as well.
2. **The CPU walks into the pads.** The return address is now `FFFF`, so the CPU slides from `$0000` to `$A8`, where pad 1 is stored.
3. **The pads come back.** The game has hung, but the screen interrupt still arrives every frame and uses 17 more bytes of stack. After about ten frames it happens to zero the values that block it, and the pads update again.
4. **Typing code.** Button patterns build a 9-byte loader. It then writes one byte per frame, 98 in total.
5. **The ending.** The program cleans up memory, points the job list at the ending, `$80:9C78`, and hands control back.

Longer explanation: [One frame, one life](https://ntuaha.github.io/rockmanx_speedrun_2026/loop/).

## Beyond the ending
The same bug can run any code. `runs/` holds three more input files, all from power-on and replayed in BizHawk:

| Input file | What it does | Code |
|---|---|---|
| `demo_gear.bk2` | Full equipment and the Hadouken, then back to stage select for normal play | `demos/gear.py`, 150 bytes |
| `demo_mod.bk2` | The game carries on, but X can fly, takes no damage and keeps changing colour | `demos/mod.py`, 477 bytes |
| `demo_snake.bk2` | Runs our own Snake game on the console | `demos/snake.py`, 1,284 bytes |

The 9-byte loader first brings in `demos/loader2.py` (127 bytes), which then takes 3 bytes per frame from both pads.

## What is here
| Folder | Contents |
|---|---|
| `runs/` | Input files |
| `emu/` | Our own fast SNES core `snes.h` (only what this game needs), the route search `beam4.c`, and measuring tools |
| `demos/` | The three demo programs, the second loader, and the play scripts |
| `scripts/` | Computes the later inputs, checks them in BizHawk, builds the videos and the site |
| `hardware/` | An Arduino Uno acting as two controllers: firmware, PC tools, wiring, parts list (in Chinese). **Tested in simulation only** |

Code comments are in Chinese. `emu/` and most scripts need your own ROM, BizHawk, and a memory dump of the stage start made with `scripts/dumpat.lua`. The dump contains game data, so it is not included. The tools are mainly here to be read and have not been tried on another computer. `scripts/build_site.py` needs Python 3.12 or newer.

## Credits
- Inputs of the first 9,600 frames: [TASVideos #9806](https://tasvideos.org/9806S) by EZGames69 and warmCabin.
- In April 2025 Akiteru [published a different Rockman X overflow](https://tasvideos.org/Forum/Topics/558?CurrentPage=17), in the list at `$1928`. It told us that lists in this game can overflow.
- Runs used for comparison: [nrg_zam #5128](https://tasvideos.org/5128S), [FractalFusion #3620](https://tasvideos.org/3620S).
- We found no earlier public report of the lamp overflow. That does not mean there is none.
- Emulator: [BizHawk](https://github.com/TASEmulators/BizHawk).

Made with AI assistance: directed by ntuaha; Claude Code helped write the tools, analysis, videos and pages. Unofficial, not affiliated with Capcom or Nintendo. ROCKMAN X is a trademark of Capcom.
