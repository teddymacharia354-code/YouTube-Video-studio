# Phase 2 - Hooks (second, before any script text)

The hook decides whether anything else gets seen. It is THREE tracks written separately:
| track | job | rule |
|---|---|---|
| picture 0-3 s | stop the thumb | motion or a face in frame 1; the strongest image, never a logo |
| spoken line | open the loop | 5-12 words (HARD max 12), concrete |
| on-screen text | anchor muted viewers | <= 6 words, complements the line, never repeats it |
Short-form hook = the first 3-5 s spoken on screen. Long-form hook = the TITLE + thumbnail + first 30 s.
Sources: `engines/content-kit/skills/hook`, `engines/ai-video-marketing/skills/content-writing/hook-generator` (404-hook bank + 8 structures),
`engines/scriptwriting/references/hooks.md` (recognition ladder).

## Psychology of a hook (references/16, sections 2.1-2.4, 5)
A strong hook opens an understandable information gap or contradiction, sets a prediction the video can break meaningfully, and promises a payoff it will keep.
Tag every variant with the mechanism it uses (information gap, contradiction, incongruity, stakes, mental simulation, result-first). Curiosity needs comprehension: if the viewer cannot tell
what they are curious about, it is confusion. Packaging patterns for title/thumbnail: mystery, impossible scenario, betrayal, survival, transformation, identity mystery, forbidden discovery,
consequences, contradiction, challenge - pick one, keep thumbnail and title complementary (never identical), never mislead.

## Process
1. Write the PROMISE in one sentence: what does the viewer know/can do after that they could not before? Every hook hints at exactly this.
2. Generate TEN variants across >= 6 different patterns (not one pattern ten ways). Table: `# | pattern | spoken | visual | why it holds`.
   Patterns: counter-thesis, mistake, number, result first, insider, direct address, cost, open loop, in medias res, insider question.
   Structures to diagnose first (hook-generator): Educational/Tutorial, Secret Reveal, Contrarian/Negative, Raw Shock, Question,
   Experimentation, Fortuneteller, Comparison.
3. Pull proven frameworks: `python3 engines/ai-video-marketing/skills/content-writing/hook-generator/scripts/find_hooks.py --help`
   (404 real hooks with view counts; query it, never eyeball the CSV). Pour the idea into the framework; do not invent shapes from vibes.
4. Recognition ladder (score the first ~5 words): viewer's own behaviour > named audience > concrete number/stake > founder origin
   > generic "Have you ever..." (never scores).
5. Recommend one (CHOSEN) and name the WEAKEST; flag any variant that overstretches the promise ("an unfulfilled promise costs reach on the next video").

## Hard rules
- Concrete beats abstract ("four hundred euros" > "a lot of money"). No preamble. No announcing ("In this video...").
- The picture must pull its weight alone: movement, contrast, an unusual object, a reaction, or the END STATE shown first.
- It must read MUTED (restate test later in review).
- Banned openers: "Attention!", "Stop scrolling", "This will change your life", "Nobody talks about this",
  "I wish I'd known this sooner", "You won't believe...", "The ultimate guide", "Guys/you all" as first word.
- Regulated topics: no result promises; no number without a source.
- Animation-specific: the hook IS an action frame (fight already happening, the paradox on screen, the chart already moving).
  Frame 0 = thumbnail: design it for a stranger, keep the centre clear.

## Gate
`vs gate hooks`: >= 8 variants, >= 5-6 patterns, CHOSEN present and <= 12 words, PROMISE present, no banned phrase.
The script's BEAT 1 must reuse the CHOSEN line verbatim (gate 3 checks).
