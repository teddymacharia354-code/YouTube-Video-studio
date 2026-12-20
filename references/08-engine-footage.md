# Engine: footage (talking head, screen recording, long-to-short, captions)

Sources: `engines/askitar-editing/skills/{video-editor,editor-reels,explicador-ia-cristal}` + `agents/*` (Oscar Bohórquez, MIT; Spanish, personal brand - mine the PROCESS, not the brand),
`engines/ai-video-marketing/skills/{video-editing/*,capcut/*,video-analysis/*}` (Matt Penny, MIT), `engines/video-director/references/footage.md`,
`engines/content-kit/skills/cut`.

## Intake (decide; ask only if a wrong guess wastes work)
Where is it going (platform)? What should the viewer do at the end? Captions/graphics or a clean cut? Never touch the ORIGINAL: copy to a work folder outside
cloud-synced dirs; save output beside the original with a new name.

## Pipeline
1 Ingest + admission (probe, fps, audio, dark/grainy honesty report) -> 2 Transcribe with WORD timestamps (Deepgram nova-2 -> ElevenLabs -> local Whisper/faster-whisper; `ai-video-marketing/skills/video-editing/transcribe`)
-> 3 Choose takes: where a sentence restarts ("otra vez", "let's redo that"), keep the BEST (default last complete) take; cut pauses > 0.5 s (frame-accurate re-encode, not stream copy)
(`rough-cut`) -> 4 Level audio (loudness range + speech dynamics; level AI voice and real voice SEPARATELY, ~-16 LUFS each before the mix; `level-audio`) ->
5 Captions: 2-4 words at a time, from word timings, inside safe zones (9:16: x 60-960, y 220-1480; captions ~y1150-1350 at 1080x1920), styled ASS (`video-editor/scripts/make_ass.py`, `capcut/subtitles`)
-> 6 Graphics: overlay cards on the talking head, punch-ins (`zoom-highlights`), b-roll/cutaways, screen-demo polish; build overlays with html-explainer frames or stickman clips (alpha) and composite via `compose.py`
-> 7 Music + SFX, duck under voice -> 8 Render (libx264 crf 14-16, AAC 192-256k, yuv420p, faststart; vertical 1080x1920 or wide 1920x1080) -> phase 6 review.
Faceless variant (`capcut/faceless-video`): researched de-AI'd script -> voice -> word timings -> shot list cut on key nouns -> style-consistent images -> Ken Burns -> word-highlight captions.
Long-to-short: pick 6-45 s segments that stand alone, write a new hook, re-layout (never crop) per format.
Reference analysis: `video-analysis/peek` (frames + transcript + vision) and `youtube-editing-style` to measure a creator's edit rhythm; `mograph-snatcher/remix` to rebuild graphics as templates (needs HyperFrames).
Brand setup: `create-design-md` and `create-frames-md` produce DESIGN.md (visual system) and frames.md (motion system: timing tokens, easing, stagger, transitions) so overlays stay consistent - feed them into `style_lock.py` inputs.
CapCut path (`capcut/*`) builds drafts through a bridge; optional, Windows/macOS GUI oriented. Premiere path: `askitar-editing/agents/editor-premiere.md` (MCP).
Honesty on poor footage: fix what can be fixed (gamma lift, `hqdn3d`, mild sharpen), then state plainly how it came out and whether a reshoot is needed.
