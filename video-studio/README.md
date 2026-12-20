# video-studio

One skill that makes finished videos end to end - research, hooks, script, plan, build, review of the rendered video, delivery - in any mix of:
code-drawn animation (stickman, cartoon, 35 painterly art styles), HTML/GSAP explainers and motion graphics, animation+HTML hybrids,
Remotion promos, and footage edits with captions. Works in Claude Code, Codex CLI and OpenCode (plain `SKILL.md` + a shell).

    bash install.sh --all            # or --claude / --codex / --opencode / --project <dir>
    python3 scripts/studio.py doctor
    python3 scripts/studio.py init my-video "30s stickman fight, funny, for shorts"

Then tell the agent: "use video-studio to make ...". It follows `SKILL.md`: decisions are made for you and logged in `CREATIVE.md`;
gates (`studio.py gate <phase>`) enforce the order; the render is reviewed by numbers (`scripts/review_video.py`) and by four critics before delivery.

Niches (channels): `python3 scripts/studio.py niche list|new|check|show` - each niche is a folder in `niches/` (or `~/.video-studio/niches/` for your private ones) with the audience, viewer
experience, episode formula, cast/world bible, packaging rules and production defaults. `studio.py init ep-1 "idea" --niche what-if-comedy` builds the project from it.
Copy `niches/_template` to start your own channel; the pipeline and engines stay the same. Starter niche: `what-if-comedy`.
More engines: `python3 scripts/studio.py add-engine some-repo.zip --keywords "a,b"`.

Layout: `SKILL.md` (router + pipeline) - `references/` (phase and engine guides) - `scripts/` (studio, doctor, route, style_lock, capture_frames,
compose, review_video, sfx_synth) - `engines/` (merged upstream skills, intact) - `agents/` (critics, researcher, builder) - `upstream-licenses/`.
Requirements: Python 3, ffmpeg + ffprobe, numpy, pillow; Chromium via `pip install playwright && python3 -m playwright install chromium` for animation capture;
Node + `npm install` in `engines/html-explainer/node` for the HTML explainer engine; Remotion project deps for promo films. `studio.py doctor` tells you what is missing.
Sources and attribution: `references/15-sources-and-attribution.md`. Known limits: `references/14-troubleshooting-and-limits.md`.
