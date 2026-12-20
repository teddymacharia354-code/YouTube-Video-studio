# Upstream placeholders removed

The upstream repo shipped these five files as empty one-line comments (capture_frames.mjs, stitch.mjs, preflight.mjs, validate_story.mjs, contact_sheet.py).
Use the tested video-studio equivalents instead (paths relative to the skill root):
- capture + encode:  scripts/capture_frames.py   (any page exposing window.seekToFrame)
- preflight:         scripts/doctor.py
- contact sheets + QA: scripts/review_video.py   (writes qa/sheets/*.png)
- compose/stitch:    scripts/compose.py
