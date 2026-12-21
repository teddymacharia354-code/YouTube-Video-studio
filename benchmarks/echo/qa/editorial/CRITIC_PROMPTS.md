# Critic prompts (four lenses; run each in a FRESH read-only sub-agent or fresh context; give only the spec + these files)
Files: benchmarks/echo/qa/editorial/sheets/*.png, benchmarks/echo/qa/editorial/report.md, brief/script/storyboard. Do NOT share builder reasoning.
Each critic: list issues with timestamp + concrete fix, most important first; drop any claim you cannot confirm on a frame.

## 1 DIRECTOR
- Muted, from hook_strip.png alone: what is this video about and why keep watching? (restate test: one sentence)
- Does the hook visual show/prove the promise within 2-3 s? Is the spoken/on-screen hook <= 12 words and concrete?
- Weakest 3 seconds? Does it land at the end (outcome, not a summary)? Does anything promised in the hook go undelivered?
## 2 PICTURE
- Motion fluid (no teleporting, no linear easing, no idle wobble filler)? Style consistent across scenes (palette, line weight, type, character look)?
- Text legible on phone_360px.png and inside safe zones? One focal point per frame? Brand/style tokens respected?
## 3 TASTE (anti-AI pass)
- Generic AI mannerisms: contrast reveals ("it's not X, it's Y"), 'Imagine...', explanatory labels narrating the picture, summary cards, em dashes, gradient/glass/purple-blue defaults, default font, stock ukulele music, meme SFX.
- Swap test: could a competitor run this unchanged? Mute-each-line test: does the picture already say it?
## 4 VIEWER (viewer psychology - references/16-viewer-psychology.md)
- Is there a clear central promise, and is it kept? Is every opened loop paid (no unfulfilled promise, no unexplained twist)?
- Meaningful progression vs mere stimulation: does each turn CHANGE the situation, or is it louder/faster repetition? Where would viewers leave (early/middle/end, section 9.4)?
- Emotion/stakes: does the viewer understand what matters and to whom? Is the humour/twist earned (understandable in retrospect)?
- Closure + natural continuation (not an ad). Score the ten principles (novelty, curiosity, clarity, investment, anticipation, progression, surprise, reward, closure, continuation) 0-2 each; flag any 0.
- Packaging truth: does the thumbnail/title promise exactly what the video delivers?
Write findings to benchmarks/echo/qa/editorial/critic-notes.md ending with a line 'VERDICT: SHIP' or 'VERDICT: FIX' and the numbered fix list.
