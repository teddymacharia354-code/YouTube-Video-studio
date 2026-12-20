# Voice, sound, images (specialists, called at their step)

Sources: `engines/voice-direction`, `engines/sound-design`, `engines/image-generation`, `engines/ai-video-marketing/skills/video-editing/transcribe`,
html-explainer `tts_*.py` (edge-tts / Volcano). Each has `UPSTREAM_SKILL.md` + `references/` + `scripts/`; read the full text when you reach the step.

## Voice (build before picture when narrated)
Cast first, then direct, then verify with measurements (you cannot hear): noise floor, loudness, speech-to-text round-trip with repeats, accent/language drift on short words.
Providers: ElevenLabs first (`ELEVENLABS_API_KEY`), OpenAI/Gemini/Cartesia/Hume/Fish alternatives, edge-tts free fallback (`pip install edge-tts`; html-explainer pins 7.3.1).
Outputs needed downstream: `audio/narration.wav` (loudness-matched) + `audio/words.json` ([{w,s,e}] word timings) + `audio/captions.srt`.
Word timings: Deepgram nova-2 -> ElevenLabs -> local (faster-)Whisper with `word_timestamps`; the script text as initial prompt; check word count equals the script (merge split words).
Tags are never spoken aloud; same energy on every line is a tell - direct emotion per beat. Per-character budgets (ElevenLabs bills per character): ~14.4 chars/s of audio.
No API key and no edge-tts: write the script and timings anyway, render silent, state clearly that voice is missing.

## Sound (half the film)
Principles: every visible state change that should sound gets a cue on the frame the picture computes; music has a dynamic shape and a drop (find by measuring energy);
bed ducks under voice (~8-10 dB, sidechain); the payoff is the loudest moment; tail fades; master -14 LUFS / <= -1.5 dBTP for social (-16 podcasts).
- Animation/explainer clips: `scripts/sfx_synth.py` (deterministic foley: whoosh, hit, block, land, boom, riser, pop, click) from an events list, then compose masters the mix.
- Brand/promo films: sound-design workflow (`engines/sound-design/scripts`: `music_analyze.py`, `music_splice.py`, `foley.py`, `mix.py`, `audio_qa.py`) or video-director's cinetic score workflow.
- Music licence rule: prefer commercial-use without attribution (Pixabay, CC0, Mixkit); CC-BY only with credit in the caption; never NC/ND; never in-app platform music for business accounts.
  Record URL, author, licence in `CREATIVE.md`/`handoff.md`; keep the file out of git. Meme/game-pack SFX and "closing dings" are AI-slop tells.

## Images (props with a job)
OpenAI GPT Image default; Gemini/FLUX/Recraft/Ideogram/Seedream when they fit. Structured prompts with a LOCKED style suffix, character/palette consistency via cast sheets + references
(20-50 images), size for camera moves, clean cutouts (check real alpha), review output like a hostile art director, track cost. Model ids churn monthly: check `references/models.md` dates first.
Generated imagery is never evidence; label illustrations. No model-rendered text in frame. No provider silently switched; never claim files you did not create (cartoon-motion rule).
