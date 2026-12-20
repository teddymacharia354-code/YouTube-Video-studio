# Example — /cut output

> Produced by `/cut` from [`script.md`](script.md) against fictional raw
> footage (`IMG_2847.MOV`, 9:41 talking takes · `IMG_2851.MOV`, 2:12
> B-roll). Timecodes are invented; the format is what the skill enforces.

---

```
# CUT · Where forty-two dollars goes
SOURCE: SCRIPT · Where forty-two dollars goes · LENGTH: 37.9s · CUTS: 10

## 1 · HOOK · 00:00.0
Clip:     IMG_2847 B1, Take 3
In at:    "This"
Out at:   "…money goes."            ← hard cut
Overlay:  "$42"  in 00:01.0  out 00:03.4
Sound:    Room tone and wheel from frame 0, no music
Note:     Take 3 of 3 — takes 1–2 start with "Okay so", cut after the filler

## 2 · MATERIAL · 00:03.8
Clip:     IMG_2847 B2, Take 2
In at:    "Two"
Out at:   "…never the point."       ← hard cut
Overlay:  "CLAY: $2"  in 00:04.2  out 00:07.0
Sound:    -

## 3 · PRACTICE · 00:08.6
Clip:     IMG_2847 B3, Take 4
In at:    "But"
Out at:   "…Three hundred."         ← hard cut
Overlay:  "ATTEMPT #300"  in 00:10.6  out 00:13.5
Sound:    -
Note:     Take 4 of 5 — take 5 breaks into a laugh mid-sentence, so the
          earlier one wins; saying why, per the last-take rule

## 4 · PROCESS · 00:13.9
Clip:     IMG_2847 B4, Take 2 + three inserts from IMG_2851
In at:    "And"
Out at:   "…fired again."           ← hard cut
Overlay:  "2 WEEKS PER MUG"  in 00:15.6  out 00:18.4
Sound:    Kiln-door thunk at 00:18.9 — sits in the speech gap after "glazed"
Note:     Inserts (trimming 00:15.9, rack 00:17.0, kiln door 00:18.6) cut on
          the audio of Take 2, which runs through underneath

## 5 · TWIST · 00:19.7
Clip:     IMG_2847 B5, Take 1
In at:    "So"
Out at:   "…years before it."       ← hard cut
Overlay:  "10 YEARS"  in 00:22.9  out 00:24.8
Sound:    -

## 6 · PROOF · 00:25.0
Clip:     IMG_2851 shelf pan
In at:    (no speech — pan starts on the first shelf board)
Out at:   "…didn't make it."        ← hard cut
Overlay:  "THE REJECT SHELF"  in 00:25.4  out 00:28.0
Sound:    Wheel stops at 00:25.0 — the silence is the cue, don't fill it

## 7 · RESOLUTION · 00:28.3
Clip:     IMG_2847 B7, Take 2
In at:    "That's"
Out at:   "…look easy."             ← hard cut
Sound:    -

## 8 · CTA · 00:33.6
Clip:     IMG_2847 B8, Take 3, last frame held from 00:36.9
In at:    "What's"
Out at:   "…Tell me below."
Overlay:  "YOUR TURN ↓"  in 00:36.0  out 00:37.4
Sound:    Audio ends with the last word, freeze runs silent
```

## Overlay overview

| in | out | hold | content | position |
|---|---|---|---|---|
| 00:01.0 | 00:03.4 | 2.4 s | **$42** | upper third |
| 00:04.2 | 00:07.0 | 2.8 s | CLAY: $2 | upper third |
| 00:10.6 | 00:13.5 | 2.9 s | ATTEMPT #300 | upper third |
| 00:15.6 | 00:18.4 | 2.8 s | 2 WEEKS PER MUG | upper third |
| 00:22.9 | 00:24.8 | 1.9 s | **10 YEARS** | upper third |
| 00:25.4 | 00:28.0 | 2.6 s | THE REJECT SHELF | lower third, above subtitles |
| 00:36.0 | 00:37.4 | 1.4 s | *YOUR TURN ↓* | lower third |

Never two at once; every fade-in ≥ 0.3 s after its cut; the last one ends
0.5 s before the video does.

## Sound overview

```
00:00.0  Room tone + wheel from frame 0, no music (BRAND.md: no ASMR dressing)
         2-frame audio fade on every cut edge — the takes carry different
         room-tone levels
00:18.9  Kiln-door thunk, −14 dB under voice, in the speech gap
00:25.0  Wheel out — silence carries the shelf pan
00:36.9  Voice ends, freeze frame runs silent to 00:37.9
```

## Subtitles · Correction Template

```
Order as spoken, one line per subtitle.

1   This mug costs forty-two dollars.
2   Here's where that money goes.
3   Two dollars of clay. That's it.
4   The material was never the point.
5   But this shape took me
6   three hundred tries to get right.
7   Three hundred.
8   And every single mug
9   still takes two weeks.
10  Thrown, trimmed, dried,
11  fired, glazed, fired again.
12  So you're not paying for clay.
13  You're paying for
14  the ten years before it.
15  These are the ones
16  that didn't make it.
17  That's what handmade means.
18  Someone practiced long enough
19  to make it look easy.
20  What's the one handmade thing
21  you'd never replace?
22  Tell me below.

CAUTION with automatic recognition:
  forty-two · often becomes "42" — keep the words as spoken
  three hundred · often becomes "300"
  Thrown, trimmed, dried · the list rhythm loses its commas
  glazed · often becomes "grazed" or "glassed"
```

## Remotion timeline

FORMATS.md points to the `remotion/` template, so the cut is also
machine-actionable — frames at 30 fps:

```
CLIP        SOURCE-IN   SOURCE-OUT   DURATION   ZOOM        OVERLAY
01-hook     00:41.2     00:45.0      114f       1.00→1.02   $42
02-clay     01:58.6     02:03.4      144f       1.10→1.11   CLAY: $2
03-tries    03:12.9     03:18.2      159f       1.14→1.16   ATTEMPT #300
04-process  04:05.1     04:10.9      174f       1.06→1.07   2 WEEKS PER MUG
05-years    05:44.0     05:49.3      159f       1.00→1.01   10 YEARS
06-shelf    00:31.7*    00:35.0*     99f        1.00        THE REJECT SHELF
07-easy     07:02.5     07:07.8      159f       1.08→1.10   –
08-cta      08:51.3     08:55.6      129f       1.03→1.04   YOUR TURN ↓
                                     Σ 1137f = 37.9 s        * = IMG_2851
```

No two consecutive clips share a start zoom; end values checked against
the safe zone (June's face sits at 42 % height → offset ≈ 154 px).

## Wrap-up

The one spot where this cut can go wrong is beat 4: three inserts inside
5.8 seconds on a continuous voice take. If an insert slips off its word,
the whole beat reads as a montage instead of a list — set the three cuts
on "trimmed", "dried" and "fired" first, then fit the shot lengths around
them.
