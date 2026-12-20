# Phase 6 - Review the RENDERED video (hook, pacing, style, audio, captions, ending)

Sources: `engines/video-director/references/qa.md` (single review, 3 critics, restate test, anti-AI pass),
`engines/content-kit/skills/review` (decision-oriented performance review), `askitar-editing/agents/revisor-video`
(read-only final QA), `art-motion` (independent viewing review, subzone gate), `html-explainer` (qc_check, check_layout, frame_at).

## Step 1 - Automated pass (numbers an AI cannot judge)
```
vs compose --draft            # half-res, fast; review the draft, render the master after fixes
vs review out/draft.mp4 --platform shorts --hook-seconds 3 [--srt audio/captions.srt] [--strict]
```
Measures: spec (size/fps/pix_fmt/duration vs platform), loudness + peak, dead air/silent start/abrupt tail, black frames, frozen/static spans,
low-motion windows, hard cuts vs one-frame flashes/pops, **hook** (frame 0 content, first movement time, cuts and motion energy in first N s), ending motion,
caption timing/reading speed. Writes `qa/report.md|json`, `qa/sheets/` (contact, phone 360 px, hook strip, ending strip, around-events), `qa/CRITIC_PROMPTS.md`.
Hard fails: no video/audio (unless `--no-audio-ok`), vertical required but not vertical, over platform duration, black > 1 s mid-film, frozen picture >= 6 s,
**no movement in the first second**, clipping peak > -0.5 dBFS, loudness > 5 LU off target.

## Step 2 - Look (mandatory; the automatic pass cannot judge taste)
Open every `qa/sheets/*.png` with your image-viewing tool. Judge: hook strip (does the first 3 s SHOW the promise, readable muted?), phone sheet (text legible, safe zones),
contact sheet (style consistent scene to scene), ending strip (lands?), around-events (each flagged pop/flash: defect or intentional?).
AI video judges sample ~1 fps and invent details: confirm every specific defect on a frame strip before acting.

## Step 3 - Four critics, once, in fresh contexts (`qa/CRITIC_PROMPTS.md`; `agents/` for Claude Code)
- **Director**: restate test (muted contact sheet -> one-sentence message; failing = film fails), hook in 2 s, story/message, pacing, weakest 3 s, ending, promise kept.
- **Picture**: motion confirmed on strips, composition, readability on phone sheet, tokens, facts/labels.
- **Viewer** (psychology, `references/16`): promise kept, loops paid, progression vs stimulation, stakes, earned twists, payoff and closure, where viewers would leave, ten-principles score, packaging truth.
- **Taste**: anti-AI pass on every on-screen and spoken word and the picture; swap test; mute-each-line test.
Each lists issues with timestamp + concrete fix, most important first, drops anything unconfirmed. Write `qa/critic-notes.md` ending with `VERDICT: SHIP` or `VERDICT: FIX` + numbered fixes.

## Step 4 - Fix loop (max 2 rounds)
Map defects to owners: hook/promise -> phases 2-3; pacing/structure -> 3-4; motion/style -> 5 (engine); audio -> 5 (sfx/mix); captions -> 5 (compose). Re-render only the changed segments,
`vs compose`, `vs review` again. After round 2 ship the best version; list unfixed items in `handoff.md` (one line each).

## Step 5 - Gate
`vs gate review` = automated PASS + `VERDICT: SHIP`.

## Checklists
Frame defects (most frequent first): em-based gaps; text touching edges; elements visible before entrance/after exit; hero colour on >1 element; dim unreadable text; wrong layer order;
fallback font; text overlapping during swaps; blurry scaled text; linear motion; corner labels/frame borders.
Pacing: movement within 15 frames; something new every 2-4 s; hook works muted; nothing readable < 1.5 s; >= 3 deliberate holds; no frozen mid-film frame.
Sound: every sounded event has a visible cause on its frame; bed ducks; payoff loudest; tail fades. Truth: every number in research; illustrations labelled; no invented UI.
Delivery: storyboard reconciled with the build; poster works as a chat thumbnail; true caption; music licence recorded.
After publishing (optional learning loop, `content-kit/skills/review`): rank by watch time/retention, sends per reach, saves, comments content; never by views; < 5 videos per group = observation, not finding; one change for next time.
