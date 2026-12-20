# Engine: Remotion (video-director + content-kit remotion-cut)

Best for: launch/promo films, product demos, motion graphics over footage, logo stings, music-driven montages, brand-locked social cuts, "remake this reference".
Original skills: `engines/video-director/UPSTREAM_SKILL.md` + `references/{direction,design,motion,pipeline,footage,qa,delivery}.md` (Salomón Muriel, MIT),
`engines/content-kit/skills/remotion-cut` + `remotion/` template (Martin Bende, MIT), `engines/ai-video-marketing/skills/video-production/{storyboard,full-edit,mograph-*}`.
Needs Node + `pnpm/npm install` inside the copied template; official `remotion-best-practices` skill (if installed) wins on API facts.

## Start
Copy `engines/video-director/assets/project-template/` into the product repo as `video/` (own package). Fill `CREATIVE.md` from `assets/CREATIVE.template.md`.
Social batch (3-5 cuts in a locked project): reuse brand/motion library/voices; write each via scriptwriting short-form path; one review for the whole batch.

## Film track (9 steps, no approval gates)
1 Brief (one-sentence claim, audience, destination muted/sound-on, length, NAMED reference style, facts file) -> 2 Script/storyboard/beat map ->
3 Voice (voice-direction) -> 4 Style frames (real copy/fonts/colours; image-generation for assets) -> 5 Build (shared core first: timeline, tokens, motion lib,
format helper; placeholder scenes; probe-render; then fan out builders) -> 6 Sound (cinetic/earshot score workflow or `sound-design`) -> 7 Render (draft at low res)
-> 8 Review ONCE (3 critics) -> 9 Deliver (master, platform exports, poster, hand-off).

## Craft law (the parts that change results)
One message as a claim; story before polish; never front-load; declare rhythm; muted vs sound-on decided per destination; brand sacred/layout free (set the
brand font); real product only (never invent UI/numbers); motion has a cause and direction (entrances ease-out, exits ease-in ~75%, springs damping >= 0.7);
fill time with story not wobble; ONE timeline (seconds-based data) drives picture, captions, cues and mix; music has a drop - put the key visual on it (measure energy,
never trust an auto beat grid); frame 0 is the thumbnail; every format re-laid out, never cropped; no AI mannerisms (anti-AI pass).
Deviations from official Remotion defaults: render stills/strips/drafts freely; timeline data file is master for voice/music-locked films;
`TransitionSeries` only when a dissolve/push is intended; audio premixed offline and muxed after render; never use remotion.media meme sounds in brand films.

## Tools (all `--help`)
`engines/video-director/scripts/`: `stills.py`, `strip.sh`, `sheets.sh`, `qa_video.py`, `poster_check.py`, `render_masters.sh`, `export_platforms.sh`, `media_judge.py`.
The unified `scripts/review_video.py` covers the same ground for any engine; use video-director's scripts when inside a Remotion project.

## content-kit remotion-cut
Reel-style cuts with subtitles/overlays from a script/cut list: `engines/content-kit/remotion/` (Reel, SubtitleTrack, Overlays, Shot, theme/timeline, `scripts/transcribe.mjs`).
Pipeline skills: `ideas -> hook -> script -> shotlist -> cut -> caption -> review -> recycling` (all merged into phases 1-3, 6-7 here).

## storyboard skill (ai-video-marketing)
Script/video -> beat breakdown -> storyboard images (opaque 16:9) + manifest/preview HTML -> HTML+React scenes matched to storyboard via a feedback loop -> Remotion composition
synced to VO -> render to ~/Downloads. Explicit-only upstream (`/storyboard`); under video-studio it is simply an option for PROMO/HYBRID builds.
