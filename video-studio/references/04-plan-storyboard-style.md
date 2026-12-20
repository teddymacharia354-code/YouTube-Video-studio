# Phase 4 - Plan: route, style lock, storyboard, timeline

Sources: `video-director/references/direction.md,design.md`, `ai-video-marketing/.../storyboard`, `content-kit/skills/shotlist`,
`html-explainer/references/style-director.md,style-catalog.md`, `art-motion/references/08,style-recipes/INDEX.md`, `cartoon-motion`.

## 4.1 Route
`vs route "<brief>"` -> mode + engines + format + 3 style candidates. Override only for a reason; write it in CREATIVE.md.
Vague asks: run the **five-concept pitch round** yourself (five genuinely different directions, one line each, pick one and log why)
instead of asking the user.

## 4.2 Name a reference look (never "premium modern")
"Kurzgesagt flat science", "Linear launch film", "Ghibli watercolour", "Vox collage", "whiteboard RSA", "rubberhose 1930s".
Catalogues: html-explainer 23 templates (`engines/html-explainer/references/style-catalog.md`), art-motion 35 recipes + 9 grammars
(`engines/art-motion/references/style-recipes/INDEX.md`, `animation-grammars/`), stickman rig (ink-outline flat), cartoon-motion (flat vector/code-drawn SVG).
Use 2-4 styles in a long video only when the engine boundary demands it, and bridge them with the style lock (see 11).
Three directions of the same key frame before committing when the character/style is new (art-motion rule).

## 4.3 Style lock (mandatory; makes engines consistent)
`vs style --preset neon-night` (or `--accent "#hex" --bg "#hex" --mood bold|calm|precise|warm`) writes `style/style-lock.json`,
`theme.css`, `tokens.js`, `tokens.ts`, `palette.png`. Then:
- html-explainer: `make_theme.py --project . --seed <accent>` and keep `--vs-*` tokens in frames' CSS.
- canvas engines (stickman/art-motion/cartoon code-drawn): `<script src="style/tokens.js">` and read `STYLE.palette/line/motion`.
- Remotion: import `style/tokens.ts`.
Hero colour = accent only on the current focus. Always set the brand font (default font is a fingerprint).

## 4.4 Storyboard (`storyboard.md`)
One row per beat: time range, engine, what is on screen, motion/camera, on-screen text, sfx/music cue. Rules:
- Durations add up to the script; every animated event that should SOUND is marked.
- One focal point per beat; text inside safe zones (9:16: ~11% top, ~22% bottom, ~5.5% sides - platform UI covers the rest).
- Mark which beats are real footage/real product vs generated/illustrative.
- Storyboard images (optional but useful for promo/hybrid): generate or sketch key frames, assemble a contact sheet, keep beat IDs stable.
- Shoot plan (footage mode): group shots by location > outfit > setup > light (`content-kit/skills/shotlist`), 20% buffer.

## 4.5 Timeline (`timeline.json`)
Declare planned segments now (`id`, `engine`, planned `src` path, duration) - `compose.py` reads the same file at build time.
With narration the voice is the clock (durations from audio); without, the music/beat map.

## 4.6 CREATIVE.md (the project's memory)
Mode/engines, style lock, format, voice/music + licences, honesty notes, decision log (one line per decision: what + why).
Gate: `vs gate plan` (storyboard, mode, style-lock.json, timeline segments).
