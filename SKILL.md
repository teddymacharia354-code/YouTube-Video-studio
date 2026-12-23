---
name: video-studio
description: End-to-end video production pipeline for Claude, Codex and OpenCode. Use whenever the user wants to make, plan, script, animate, edit, review or publish a video in any style - stickman/cartoon/painterly animation, HTML/GSAP explainers and motion graphics, animation+explainer hybrids, Remotion promos and launch films, talking-head/footage edits with captions, shorts/reels/tiktok or YouTube. Runs in strict priority order - research, hooks, script, plan + style lock, build, review of the RENDERED video, deliver - with gates, a decision log, automated QA (hook, pacing, audio, captions) and ready-to-ship exports. Triggers include "make a video", "animate", "explainer", "stickman", "hook", "script this", "review my render", "video for shorts/youtube", "turn this into a video".
---

# Video Studio

One skill, one pipeline, many engines. You are the producer, director and editor. The user gives an idea; you
deliver a checked, finished video file, deciding the details yourself unless a wrong guess would be expensive.

`SKILL_DIR` = the folder holding this file. Every command below is `python3 $SKILL_DIR/scripts/studio.py ...`
(alias it: `vs() { python3 "$SKILL_DIR/scripts/studio.py" "$@"; }`). Works the same from Claude Code, Codex CLI and
OpenCode: it is plain files + a shell. Read a reference only when you reach the step that needs it.

## 0. Operating policy (read once)

1. **Decide, then log.** If the user says "decide", "best option", "surprise me", or gives a bare idea, pick the
   answer yourself and write one line (choice + reason) to the decision log in `CREATIVE.md`. Ask at most ONE
   batched question, only when a wrong guess would waste a render (no topic, unknown platform AND length, private
   footage you cannot find). Never ask for approval between phases; the gates are the approval.
2. **Priority order is law:** research -> hooks -> script -> plan + style lock -> build -> review the render -> deliver.
   Do not build before the hook and script exist; do not deliver before the render passed review.
3. **Truth.** No number without a source. Label generated or illustrative material. Never invent UI, results,
   testimonials. Never claim "made in 10 minutes". No scraping behind logins, no publishing without the user's go-ahead
   (drafts only).
4. **Measure, don't guess.** You cannot hear and a video judge samples ~1 fps. Use `review` (numbers + sheets) and read the
   sheet images yourself before saying a video is good.
5. **Scope is exact.** Don't add scenes, narration, music or captions nobody asked for; offer them. SFX on visible
   events are craft, not scope.
6. **Resume-safe.** All state is files in the project (`state.json`, `CREATIVE.md`, artifacts). `studio.py status` tells
   any agent where to continue.

## 1. Quick start

```bash
vs doctor                                   # what can this machine render? (ffmpeg, chromium, node, whisper, keys)
vs init my-video "30s stickman fight, funny, for shorts"   # scaffold ./my-video + route.json
cd my-video && vs status                    # phase table, NEXT phase
vs route "<brief>"                          # mode + engines + style candidates (override only with a logged reason)
```

## 2. The pipeline (each phase ends with a gate: `vs gate <phase>`)

| # | Phase | You produce | Gate checks | Read |
|---|---|---|---|---|
| 1 | **Research + concept** | `research/research.md`: angle, what already works (outliers/competitors), sourced facts, counter-positions, VERDICT; `research/concept.md`: the 8-step viewer-psychology concept (experience, mechanisms, promise, progression, stakes, payoff, packaging, satisfaction check, risks) | verdict, sources, all 8 concept steps filled in your own words, weaknesses named; stop on DOES NOT HOLD | `references/01-research.md`, `references/16-viewer-psychology.md` |
| 2 | **Hooks** | `hooks.md`: promise + 10 variants (>=6 patterns, spoken <=12 words + visual), CHOSEN | >=8 variants, pattern spread, chosen <=12 words, no banned phrases | `references/02-hooks.md` |
| 3 | **Script** | `script.md`: beat format with timecodes, VO verbatim, TEXT, SHOT, SOUND; anti-AI pass | PROMISE, >=3 beats, VO present, length within 15% of target, BEAT 1 uses CHOSEN hook, no AI tells | `references/03-script.md` |
| 4 | **Plan** | route -> mode/engines; **style lock** (`vs style`); `storyboard.md`; `timeline.json` (planned segments); `CREATIVE.md` | storyboard, mode filled, `style/style-lock.json`, timeline valid | `references/04-plan-storyboard-style.md` |
| 5 | **Build** | voice/narration clock -> segments per engine -> `vs compose` -> `out/draft.mp4` then `out/master.mp4` | a rendered file exists | engine reference (section 4) |
| 6 | **Review** | `vs review out/draft.mp4 --platform shorts` -> look at `qa/sheets/*.png` -> 4 critics (Director, Picture, Taste, Viewer) -> `qa/critic-notes.md` | automated PASS **and** `VERDICT: SHIP` | `references/12-review-qa.md` |
| 7 | **Deliver** | `vs deliver`: master + platform export + poster + captions + `handoff.md` (+ title/description/chapters/thumbnail text for YouTube) | files exist, hand-off written | `references/13-deliver-publish.md` |

Fix loop: a failed review sends you back to the specific phase that owns the defect (hook problem -> phase 2/3,
motion/style problem -> 5, audio -> 5, captions -> 5). At most **2 fix rounds**; then ship the best version and list
open issues in `handoff.md`.

## 2b. Niches and viewer psychology (channels)

A **niche** is a channel profile (`niches/<slug>/`: `niche.md`, `bible.md`, `ideas.md`, `learnings.md`): audience, the viewer EXPERIENCE it sells,
episode formula, recurring cast and world rules, packaging patterns, tone/red lines, and production defaults (mode, engine, format, length, style preset).
The pipeline is identical for every niche; the niche decides what it makes. Several niches can coexist; switch per video.
```bash
vs niche list                                   # project ./niches, $VIDEO_STUDIO_NICHES, ~/.video-studio/niches, then the skill's own
vs niche new space-facts --title "Space Facts"  # scaffold your own (default location: ~/.video-studio/niches)
vs init ep-014 "what if rain fell upwards" --niche what-if-comedy [--platform shorts]   # copies niche + bible, sets format, locks the style
```
Starter niche shipped: `what-if-comedy` (five series: World Glitch, Ridiculous Jobs, Animals Run Society, Tiniest Civilization, Everything Has A Price).
When a niche is active: read `niche.md` + `bible.md` first; every idea comes from the niche's series and bank (`ideas.md`), obeys its world rules and red lines,
reuses the cast, and ends by appending the idea status and any learning to `ideas.md` / `learnings.md`.
**Viewer psychology is the foundation for ideas, hooks, scripts and review** (`references/16-viewer-psychology.md`, the author's own skill, verbatim):
understand the human experience first, choose format afterwards; fast editing is not engagement; no invented statistics; separate established findings from creative hypotheses;
never promise virality; every promise must be kept. Phase 1 fills `research/concept.md` (its section 11 framework) and the Viewer critic in phase 6 uses its sections 2, 7, 9, 12.
With no niche selected (a one-off video) skip the niche files but still do the concept.

## 3. Modes and engine choice (`vs route` automates this; the table is the reasoning)

| Mode | Use when | Engine(s) | Read |
|---|---|---|---|
| **ANIMATION** | original 2D acting, effects, illustrated sequences | `toonforge-studio` via `vs produce` with editable artwork, rigs, custom artwork characters or independent cels. Use `cartoon-3d-shorts` only for explicit 3D | [Directed production](docs/unified/performance.md), [Custom artwork characters](docs/unified/custom-characters.md) |
| **HTML-EXPLAINER** | charts, typography, diagrams and interfaces | `vs produce` with frame-seekable HTML/GSAP plates from `html-explainer` | [Directed production](docs/unified/performance.md) |
| **HYBRID** | illustrated subjects and graphics in the same story | `vs produce` composites both on the same shot clock | [Directed production](docs/unified/performance.md) |
| **PROMO** | launch/promo film, product demo, motion graphics over footage | `video-director` (Remotion) + `content-kit/remotion-cut` + voice/image/sound specialists | `07-engine-remotion.md` |
| **FOOTAGE** | talking head, interview, screen recording, long-to-short, captions only | `askitar-editing`, `ai-video-marketing` rough-cut/transcribe/subtitles/zoom, `video-director/footage.md` | `08-engine-footage.md` |

Default format: shorts/reels/tiktok 1080x1920 @30fps; YouTube 1920x1080 @30fps. 60fps only for UI-heavy explainers.
Voice, music, images: `references/10-voice-sound-images.md`.

## 4. How to build (phase 5 in one paragraph)

For routed 2D, explainer and hybrid work, direct a shot list from the script. Use `vs produce story.json --out out/production --resume`. Review the rendered video and editable project. Use the assembly workflow below only when external segments require it. Avoid adding narration or captions twice.

Fix the **clock first**: with narration, the voice is the clock (generate VO, get word timings, build everything to
those seconds); without narration, the music or the planned beat map is the clock. Lock the style
(`vs style --preset ... | --accent "#hex"`) so every engine reads the same palette, type, line weight and motion
tokens (`style/theme.css`, `tokens.js`, `tokens.ts`). Render each segment with its engine into `out/seg/`, silent
and at the project resolution/fps (`vs capture` for any HTML/canvas engine, the engine's own renderer otherwise).
Synthesise SFX for animation segments with `vs sfx` or use the sound-design workflow for brand films. Declare
segments, overlays, audio and captions in `timeline.json`, then `vs compose --draft` (half-res, fast) -> review ->
`vs compose` (full). Never screen-record; always seek frame by frame (deterministic, no dropped frames).

## 5. Consistency and fluidity (the non-negotiables; full list in `references/11-consistency-and-fluidity.md`)

- **One style lock, one timeline, one clock.** Palette, fonts, line weight, character sheet, easing set and camera
  grammar come from `style/style-lock.json`. All engines render to the same size/fps/pixel format.
- **Character identity.** Share the approved design and palette across shots. Redraw the silhouette, expression or perspective when the view changes.
- **Acting.** Use `flow` through passing keys, deliberate holds at rests and stage targets for planted limbs. Drive contact with the actual moving surface. Inspect the silhouettes, foot roll, reach, recoil and settle in decoded frames. Keep timing specific to the script.
- **Hook = frame 0.** Motion in the first 0.5 s, the promise visible and readable muted, <=12 spoken words, frame 0 is the thumbnail.
- **Sound is half the film.** Every visible state change that should sound has a cue; music ducks under voice; master -14 LUFS, peak <= -1.5 dBTP.
- **Captions inside safe zones**, 2-4 words at a time for shorts, sourced from word timings (never interpolated).

## 6. Sub-agents (optional but recommended when the agent supports them)

Builders may be parallel (one scene group each, files they own only). **The judge is never the builder:** the four
critics (Director, Picture, Taste, Viewer) run in a fresh context, read-only, with the spec and `qa/sheets` only
(`qa/CRITIC_PROMPTS.md` is generated for you; Claude Code users can also install `agents/*.md`). If the agent has no
sub-agents, run the three critic passes yourself one after another, re-reading the sheets each time.

## 7. Cross-agent notes

- **Claude Code**: install to `~/.claude/skills/video-studio` (or project `.claude/skills/`); `agents/` -> `~/.claude/agents/`.
- **Codex CLI**: install to `~/.agents/skills/video-studio` (older builds: `~/.codex/skills/`). Ask for it by name:
  "use video-studio to make ...".
- **OpenCode**: reads `~/.config/opencode/skills/`, `~/.claude/skills/` and `~/.agents/skills/`; the skill appears in its skill tool.
- `install.sh` copies to all of them (`niches/` travels with it; keep private niches in `~/.video-studio/niches/`). Shell access + Python 3 + ffmpeg is all the core needs; engines add Chromium/Node as listed by `vs doctor`.
- Paths are never absolute inside the skill; always resolve `SKILL_DIR` from where this file was loaded.

## 8. File map

```
SKILL.md                this file          scripts/   studio.py doctor route style_lock capture_frames compose review_video sfx_synth
references/             phase + engine guides (01..16; 16 = viewer psychology)
niches/                 channel profiles (starter: what-if-comedy; _template to make your own)
engines/                upstream engines kept intact (code + docs): html-explainer, art-motion, stickman-rig, cartoon-3d-shorts,
                        cartoon-motion, video-director, scriptwriting, voice-direction, sound-design, image-generation,
                        content-kit, ai-video-marketing, askitar-editing   (each has UPSTREAM_SKILL.md = the original skill text)
agents/                 four critics (director, picture, taste, viewer) + researcher + builder briefs
upstream-licenses/      MIT licences of every source repo (keep when redistributing)
```

Add more upstream skills any time: `vs add-engine <repo.zip|folder> --keywords "a,b" --modes ANIMATION` (renames nested SKILL.md, keeps licences, registers it for routing, writes a stub playbook to complete).
When something is not covered here, open the matching `engines/<name>/UPSTREAM_SKILL.md` - it is the original, complete skill.
