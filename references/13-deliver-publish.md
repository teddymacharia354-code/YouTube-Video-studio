# Phase 7 - Deliver (and prepare publishing)

`vs deliver [--platforms shorts,youtube,x] [--poster-t 0.0]` (runs only after the review gate; `--force` exports anyway and you must say so in `handoff.md`).
Produces in `out/final/`: master mp4, platform export (vertical 1080x1920 or YouTube 1920x1080 or X 720p), poster png (frame 0 by default), captions `.srt` copies, and `handoff.md`.
Encoding: libx264, yuv420p, AAC 192k, `+faststart`; master at crf 14-16 slow if the machine allows.

## Hand-off (what the user receives; no preamble, no self-praise)
File paths; duration/formats; one-paragraph TRUE caption (never "made in 10 minutes"/"one shot" unless true); what is real vs generated; music/asset licences and sources;
open issues (what you knowingly did not fix); where decisions live (`CREATIVE.md`). Tell the user to watch it once before posting - they are the director.

## Packaging text (write while delivering; sources: `ai-video-marketing/.../yt-description`, `yt-planning`, `content-kit/skills/caption`, `askitar publicador-redes`)
- **YouTube**: 3 title options (promise + curiosity, <= ~60 chars, front-load the keyword), description (first 2 lines = hook + keyword; chapters from the script beats with real timestamps
  via `yt-description/scripts/find_times.py` when a transcript exists; links; no fake claims), tags sparingly, thumbnail brief (high contrast, readable small, minimal text, understandable without the title; 3 variants),
  caption file (.srt) uploaded as real subtitles.
- **Instagram/TikTok/Shorts**: separate captions per platform. IG: first line is the work (a second way in, not a repeat of the hook), 60-150 words, ONE CTA, <= 5 topical hashtags, alt text (what is visible), first comment that opens conversation.
  TikTok: <= 150 chars, direct, question end, 3-5 hashtags. Shorts: title + one line.
- Hard-burned captions: tell the user to turn off platform auto-captions; AI voice/generated visuals: tick the platform's AI-content label.
- Thumbnail/cover: frame 0 doubles as poster; for html-explainer projects use its cover builder (16:9, 3:4, 9:16) and run `check_cover.mjs`.
- Repurposing (`content-kit/skills/recycling`): derive 2-3 shorts/cuts from a long video with fresh hooks; never recycle without checking the promise still holds.

## Publishing
Never publish automatically. Drafts only (Buffer/Metricool style tools, `ai-video-marketing/.../auto-poster` needs the user's own keys) and only when the user asks. Record scheduled time suggestions, not actions.

## Gate
`vs gate deliver` (final mp4 + handoff.md). Then `vs status` should show all seven phases PASS.
