# TRS-80 Talking Eliza: the COLOSSUS easter egg, and a disk version

#### Project Page: [www.michael-wessel.info/software.html](https://www.michael-wessel.info/software.html#trs-80-talking-eliza-and-the-colossus-easter-egg)

*Talking Eliza* (Radio Shack 26-1908, 1979) speaks through the TRS-80 Voice Synthesizer. It hides
two lines from the 1970 film *Colossus: The Forbin Project*. This repository confirms the easter
egg from the disassembled tape, documents everything the program can say, and makes it loadable
from floppy, including HxC/Gotek, on a real Model I.

[![Video: In the Early 1980s, Radio Shack's Talking Computer Threatened Humanity — And Nobody Noticed](images/video-thumbnail.jpg)](https://www.youtube.com/watch?v=eE6RxCQcfxI)

**Video:** [In the Early 1980s, Radio Shack's Talking Computer Threatened Humanity — And Nobody Noticed](https://www.youtube.com/watch?v=eE6RxCQcfxI)

## The story

Talking Eliza was written by **Robert Arnstein**, whose company Device Oriented Games licensed
it to Radio Shack. Like all their work it was written in assembly language to fit
the memory. According to his brother **Irwin Arnstein**, also an assembly-language programmer at
the time and the author of the adventure *Death Dreadnaught*, Radio Shack came to Robert with
the new Votrax-based Voice Synthesizer and wanted software that used it. So Robert's Eliza was
converted to speak. Every reply now had to be stored as phonemes, so the variety of responses
had to be cut down.

Irwin suggested slipping in a couple of favourite lines from *Colossus*, the film about a defence
computer that takes control of the world, and Robert did. At the time it was a joke. Tandy
found the easter egg, and once the brothers explained where the lines came from, let it stay in
the commercial release.

In 2026 Irwin told the story to Michael Wessel, who builds the
[Talker/80](https://github.com/lambdamikel/Talker-80) replacement for the Voice Synthesizer: type
COLOSSUS, and Talking Eliza speaks with the voice of Colossus. This repository checks his account
against the program itself. It holds up. Two details differ from his memory, and they matter if
you try it: see [Hearing it on a real machine](#hearing-it-on-a-real-machine).

## The easter egg

`COLOSSUS` is a keyword: the last entry of the keyword table at 51A7H, with its reply list at 77D1H.
The talking version prints none of its replies. Everything goes to the Voice Synthesizer: routine
484CH writes `3F 20 <phonemes> 20 3F 20` to 3FFFH, waiting about 60 ms per byte with no busy check.

| # | address | phonemes (TRS-80 VS code) | spoken |
|---|---------|---------------------------|--------|
| 1 | 77D1H | `<ISIZ<.VOES7VKOL;S6S` | THIS IS THE VOICE OF COLOSSUS |
| 2 | 77E6H | `AAAA*BR.NGY(UU<.P.S6VPL3NT.O/0<.P.S6V6NB3/R.D0DD345DD` | I BRING YOU THE PEACE OF PLENTY OR THE PEACE OF UNBURIED DEAD |

In the film, Colossus's closing broadcast runs "This is the voice of World Control. I bring you
peace. It may be the peace of plenty and content or the peace of unburied death…". The last word
of line 2 is coded D-EH-D, so Eliza says "dead".

### Hearing it on a real machine

1. Type `COLOSSUS` and press ENTER.
2. Then type `COLOSSUS!` (or `COLOSSUS.`). **Don't type exactly the same line twice in a row**: the
   program checks for a repeated line before it looks for keywords and answers
   "PLEASE DON'T REPEAT YOURSELF".
3. From then on the two lines alternate. Right after loading, the Level II version says line 2 first;
   the Level I version says line 1 first. The starting point comes from a fixed-seed LFSR
   (seed 04B6H at 4996H) that runs over the keyword table at start-up.

Irwin remembered typing COLOSSUS and then typing it again, with the voice-of-Colossus line first.
That order is what the Level I version does. Typing the identical line again hits the repeat
check above.

COLOSSUS is the lowest-priority keyword, so any other keyword in the same line wins:
`THE COMPUTER COLOSSUS` gets "DO COMPUTERS WORRY YOU".

The same lines are in the Level I talking version. Each reply list's count byte is one more than
the number of replies the selector actually uses (4826H cycles 1..count-1), so a list's last entry
is never spoken. That is why the third COLOSSUS entry ("WHAT MAKES YOU SAY THAT") is never heard,
and neither is the copy of "THIS IS THE VOICE OF COLOSSUS" stored as the 5th entry of the
`ARE@ YOU@` list (reached by typing "AM I").

All of this was checked against the code and by running the program in trs80gp with every byte
written to 3FFFH logged (`analysis/trace-colossus-session.txt`).

**Everything Talking Eliza can say**, keyword by keyword in priority order with the pronoun
substitutions it applies first, is in [`analysis/responses-english.md`](analysis/responses-english.md).

## Disk version

The tape program sits on top of DOS memory and reads the keyboard through ROM 002BH, whose device
control block DOS redirects. That is why it was "cassette only". `ELIZA/CMD`
(`src/elizacmd.asm`, zmac) loads the unmodified tape image at 5200H–8800H. A 33-byte stub at
8810H then does `DI`, moves the image down to 4600H, restores 4000H–4035H from the ROM's own
cold-start table (06D2H) and clears 4036H–405CH like the ROM does, then jumps to 4600H.
**Needs a Model I with 32K or more** and a Voice Synthesizer, original or
[Talker/80](https://github.com/lambdamikel/Talker-80).

| file | format | contents |
|------|--------|----------|
| `disk/ELIZA-LDOS.hfe` | HxC / Gotek | LDOS 5.3.1 (Model I), boots straight into Talking Eliza |
| `disk/ELIZA-LDOS.dsk` | JV3 | same |
| `disk/ELIZA-LDOS.dmk` | DMK | same |
| `disk/ELIZA-LDOS-NOAUTO.*` | | same disk without AUTO; type `ELIZA` at `LDOS Ready` |
| `disk/ELIZA.CMD` | /CMD | the loader by itself, for copying onto any Model I DOS disk |

The disks start from the bootable LDOS template `blank-boot-trs80-m1-ldos.dmk` from
[MIDI-80](https://github.com/lambdamikel/MIDI-80) (`midibatchconv/`). `ELIZA/CMD` was added with
trs80gp's `IMPORT2` (checked with an `EXPORT2` round trip), AUTO was set, and the DMK was converted
with `hxcfe`. Boot-tested in trs80gp (Model I, 32K and 48K): from the DMK, from the JV3, and from
DMKs converted back out of the HFEs. `ELIZA.CMD` also runs under TRSDOS 2.3. On 16K, LDOS
refuses to load it and returns to `LDOS Ready`.

### Building

`./build.sh` regenerates `disk/ELIZA.CMD` from `tape/elizat2.cas` and reproduces the committed
file byte for byte. It needs python3 and [zmac](http://48k.ca/zmac.html), or `ZMAC=/path/to/zmac`.
To make a disk, put `ELIZA.CMD` on a Model I DOS disk with `IMPORT2` (trs80gp with `-frehd`),
trstools, or a FreHD. Set `AUTO ELIZA` if you want it to start at boot.

## Repository

| path | contents |
|------|----------|
| `tape/` | the original tape images (Level II `elizat2.cas`, Level I `elizal1t.cas`), dumped by Ira Goldklang, with their info files |
| `disk/` | disk images and `ELIZA.CMD` |
| `src/elizacmd.asm` | the loader; `zmac -DTRACE` builds a test variant that logs every synthesizer byte |
| `analysis/responses-english.md` | every spoken reply in English |
| `analysis/responses-phonemes.txt` | the keyword table and all reply lists as phoneme strings, with SC-01 phoneme names |
| `analysis/disassembly-4600.txt` | disassembly of the program code (4600H–4996H; data follows) |
| `analysis/trace-colossus-session.txt` | trs80gp trace of a session typing COLOSSUS (decode with `tools/vstrace.py`) |
| `tools/` | the Python scripts used for the analysis (below) |
| `images/` | the video thumbnail |

* `cas.py`: CAS (Level I and Level II SYSTEM) to memory image
* `eliza_dump.py`: walk the keyword table and decode every reply list to phonemes
* `initsim.py`: replay the start-up RNG; shows which reply each keyword gives first
* `cmdcheck.py`: check /CMD records, and that a payload loaded byte for byte
* `vstrace.py`: rebuild the synthesizer byte stream from a trs80gp trace of the `-DTRACE` build,
  run with `-tr 9000:90ff`
* `scr.py`: show a trs80gp `-it` text-screen dump

The phoneme names follow the TRS-80 VS → Votrax SC-01 table in Talker/80's firmware
(`src/atmega644/talker.c`).

### Notes

* Thanks to Irwin Arnstein for the story and for permission to tell it. He is on YouTube as
  *steamboat75043* and on Daily Kos as *iarnstein*.
* The other Level II dump that circulates with `elizat2.cas`, `elizat1.cas`, is incomplete.
  It is identical up to 6E00H and stops there, so it is missing the top 3.5K of speech data,
  COLOSSUS included. Use `elizat2.cas`.
* Tools used: [trs80gp](http://48k.ca/trs80gp.html), [zmac](http://48k.ca/zmac.html),
  [HxC Floppy Emulator](https://github.com/jfdelnero/HxCFloppyEmulator) `hxcfe`.
  Background: [trs-80.org on Talking Eliza](https://www.trs-80.org/talking-eliza.html).
