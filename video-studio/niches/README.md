# Niches (channel profiles)

A **niche** is a channel's identity: who it is for, which viewer experience it sells, its episode formula, recurring cast and world rules,
packaging patterns, tone and red lines, and its production defaults (mode, engine, format, style, voice). The pipeline stays the same;
the niche changes what it makes. One niche = one channel. Switch niches per video; keep several side by side.

    python3 scripts/studio.py niche list                    # all niches found (project, user, skill)
    python3 scripts/studio.py niche show what-if-comedy
    python3 scripts/studio.py niche new space-facts         # scaffold your own from the template
    python3 scripts/studio.py niche check space-facts       # validate sections + production defaults
    python3 scripts/studio.py init ep-014 "what if gravity only worked on Mondays" --niche what-if-comedy

Each niche is a folder:
- `niche.md`     the profile (sections below; `## Production defaults` lines are machine-read)
- `bible.md`     world rules + recurring cast + visual identity (what must stay consistent across episodes)
- `ideas.md`     idea bank with status (idea -> researched -> scripted -> published)
- `learnings.md` what analytics/reviews taught you (one change per learning; feeds the next episode)

Search order (first match wins): `./niches/` in the project -> `$VIDEO_STUDIO_NICHES` -> `~/.video-studio/niches/` -> this folder.
Keep your private niches in `~/.video-studio/niches/` (or your own repo) so updating the skill never touches them.
`niche new` writes to `~/.video-studio/niches/` by default (`--here` writes into the current project, `--skill` into this folder).
Build a niche by following `references/16-viewer-psychology.md`: choose the viewer EXPERIENCE first, the format afterwards.
