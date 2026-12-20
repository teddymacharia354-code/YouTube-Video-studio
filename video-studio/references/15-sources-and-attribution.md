# Sources, roles and attribution (all MIT; licences in `upstream-licenses/`)

| upstream repo | author | role in the pipeline | where |
|---|---|---|---|
| media-production-skills | Salomón Muriel | Video Director (Remotion), scriptwriting, voice-direction, sound-design, image-generation | `engines/video-director,scriptwriting,voice-direction,sound-design,image-generation` -> phases 3,4,5,6,7 |
| claude-content-kit | Martin Bende | ideas, hook, script, shotlist, cut, remotion-cut, caption, review, recycling, weekplan | phases 1,2,3,6,7; `engines/content-kit` |
| ai-video-marketing | Matt Penny | research (yt/ig competitor+video), hook-generator (404 bank), scriptwriter, yt-planning/description, storyboard, rough-cut/transcribe/level-audio, capcut, mograph | phases 1,2,3,7; footage; `engines/ai-video-marketing` |
| claude-skills (@askitar) | Oscar Bohórquez | video-editor, editor-reels, explicador-ia-cristal, 7 agents incl. revisor-video (QA) | footage + review; `engines/askitar-editing` |
| art-motion | Hostlife22 | 35 style recipes, 9 explainer grammars, narrated films, render engine | animation; `engines/art-motion` |
| html-explainer | Moh | HTML/GSAP explainer engine, 23 templates, TTS, captions, QC, covers | explainer/hybrid; `engines/html-explainer` |
| cartoon-motion | Griff2325 | character design/rig/animation for screens | animation; `engines/cartoon-motion` |
| stickman-animation (+cartoon-3d-shorts) | Shashank Singh | IK stickman rig, camera/easing/effects, 3D cartoon shorts | animation; `engines/stickman-rig,cartoon-3d-shorts` |

Viewer-psychology skill (`references/16-viewer-psychology.md`) and the starter niche (`niches/what-if-comedy`) are author-supplied by the project owner.
Original skill texts are kept verbatim as `engines/<name>/UPSTREAM_SKILL.md` (nested skill files renamed so agents do not register them as separate skills).
Changes made to upstream code: html-explainer `gate_check.py` also accepts `decided_by: "user-delegated"`; art-motion copy omits CJK fonts, demos, reference films.
New in this skill: `scripts/*`, `SKILL.md`, `references/*`, `agents/*`, the stickman fight example, and the phase gates.
Not supplied (not merged): social-media-skills/youtube-skill, rizwanaabbas/sprite-stage, yenceesanjeev/2d-character-sketch, denerFernandes/animeStudio.
