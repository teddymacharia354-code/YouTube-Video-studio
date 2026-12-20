# Phase 1 - Research (first, always)

Goal: know what is TRUE, what already WORKS, and which ANGLE to take, before a single hook or frame exists.
Output: `research/research.md` (template created by `vs init`). Gate: `vs gate research`.

Sources merged here: `engines/content-kit/skills/ideas`, `engines/ai-video-marketing/skills/content-research/*`
(yt-video-research, yt-competitor-research, ig-*, yt-feed-research), `yt-planning`, `video-director/references/direction.md`.

## Step 0 - Viewer psychology first (before the claim)
Read `references/16-viewer-psychology.md`. Start from "what human experience is this audience drawn to, and how can this video deliver it distinctively?" - not from a format.
If a niche is active read `niche.md` + `bible.md` + `ideas.md` first; the idea must fit its series, world rules and red lines.
Fill `research/concept.md` (8 steps: experience, mechanisms, central promise, progression, stakes, payoff, packaging, satisfaction check + weaknesses/retention risks) as you learn; it is gated.
Distinguish established findings from creative hypotheses; never invent studies, numbers or citations.

## Step 1 - Sharpen into ONE testable claim
"Make something about sleep" -> "caffeine after 2 pm cuts deep sleep; its half-life is longer than people assume".
No claim = nothing to substantiate. If the brief is too vague, decide an angle yourself and log it (or ask once).

## Step 2 - Evidence (binding rules)
- Search actively (web search tool if present; never from memory). Primary sources first: guidelines, systematic reviews,
  standards, manufacturer docs, primary data. Never "blogs citing blogs". Search counter-positions explicitly.
- A source is named only if it can be pinned down (author/org, year, url). Otherwise write `to be researched`.
- **No number without a source.** If you cannot source it, leave it out of the script; never estimate.
- State source strength (RCT / meta-analysis / guideline / standard / primary data / single account).
- Health, finance, law: no hook that promises a result; no sharpened claim the video does not back up.
- No web access? Say so in research.md, restrict yourself to claims you can mark "unverified", and do not state figures.

## Step 3 - Verdict (exactly one)
HOLDS | HOLDS WITH CAVEAT (say which narrower claim) | CONTESTED (usually the better video: the contradiction is the topic)
| DOES NOT HOLD (stop; explain what is true instead; propose a new idea; burying a bad idea is a result).

## Step 4 - What already works (packaging + format intelligence)
Find what over-performed on this topic, then work out WHY (hook, angle, format, length, demos) and what viewers asked for.
Preferred order of tools (use what exists, degrade gracefully):
1. vidIQ MCP (`vidiq_outliers`, `vidiq_youtube_search`, `vidiq_video_transcript`) as in `ai-video-marketing/.../yt-video-research`
   (about 60-100 credits per run; 2-3 outlier searches with different phrasings, `publishedWithin` last month, widen if thin).
2. Web search + `yt-dlp` (`--skip-download --write-auto-subs`) for titles/transcripts; YouTube Data API (`YOUTUBE_API_KEY`) or yt-dlp
   for comments. Comments are the topic backlog: what are people asking?
3. Nothing available: reason from the format skeletons in `engines/art-motion/references/animation-grammars` and
   `engines/scriptwriting/references/structures.md`, label the section "no live data".
Proof rules (from yt-planning): find similar ideas that did well on SMALL channels; weaker packaging = stronger proof; >= ~10k views
to count as proof; 3-4 outliers ideal; avoid oversaturated ideas; decide if recency matters.
Decompose, do not copy: record the format skeleton (what each beat DOES, hook mechanic, pacing, CTA mechanic, runtime), never the words.
Long source transcripts: summarise in a sub-agent; do not load a full long-form transcript into the main context.

## Step 5 - Three angles, then choose
Three variants that differ in HOW they enter (gap between common practice and evidence / a mistake the viewer recognises /
a widespread misconception), each: ANCHOR (striking phrase or thesis), MISCONCEPTION, RESOLUTION, proof beat. Pick one; log why.

## Output skeleton (keep it short; the script reads it, humans skim it)
claim - verdict - 3-6 sourced facts - 3 outlier lessons - viewer questions - chosen angle + borrowed format skeleton.
