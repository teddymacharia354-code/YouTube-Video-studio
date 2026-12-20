# Reel template

Remotion project that turns a cut list into a finished 1080×1920 reel:
trimmed clips, zoom dramaturgy, overlays, word-level subtitles, freeze-frame
tail. It is driven by the **/remotion-cut** skill in this repo — the skill
finds the takes in your raw footage, writes `src/edit/timeline.ts` and
`public/subtitles.json`, and renders.

## Layout

```
remotion/
├─ src/edit/timeline.ts      the cut list — the one file written per video
├─ src/edit/theme.ts         brand tokens, safe zone, subject offset
├─ src/edit/fonts.ts         typography (placeholder: Inter)
├─ src/edit/Reel.tsx         the composition
├─ src/edit/Shot.tsx         one clip with zoom + audio fade
├─ src/edit/SubtitleTrack.tsx word-level subtitles (@remotion/captions)
├─ src/edit/Overlays.tsx     stat overlay + comment trigger
├─ src/edit/Appear.tsx       entrances (soft / pop)
├─ scripts/transcribe.mjs    whisper.cpp transcription, self-installing
└─ public/clips/             trimmed, normalized clips (1080×1920, 30 fps)
```

## Commands

```bash
npm install
npm run dev        # Remotion Studio — check the cut before rendering
npm run render     # → out/reel.mp4
node scripts/transcribe.mjs clip.wav --merge public/subtitles.json
```

## Per brand, once

Fill `src/edit/theme.ts` (colors from BRAND.md / FORMATS.md) and
`src/edit/fonts.ts`. Set `SUBJECT_OFFSET` after the first shoot — it keeps
the face still while zooming.

Copy this folder once per brand, or reuse it per video — `timeline.ts`,
`public/clips/` and `public/subtitles.json` are the only per-video state.
