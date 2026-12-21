# Automated QA - video.mp4

AUTOMATED: PASS

## Spec
- 1280x720 @ 24.00 fps, 15.0s, h264 yuv420p, audio: aac
- Loudness -15.7 LUFS (target -14), LRA 5.0, peak -2.0 dBFS

## Hook (first 3.0s)
- frame 0 has content: True
- first movement: 0.03333333333333333
- cuts inside hook: []
- motion energy: 1.75
- visual events: 1

## Pacing
- {'cuts': 5, 'cuts_per_min': 20.0, 'avg_shot_s': 2.5, 'longest_shot_s': 4.2}

## Captions
- {'cues': 3}

## Fails: none

## Warnings
- audio ends abruptly (last 0.35s mean -21 dB; fade the tail)
- HOOK: no cut/reframe in the first seconds; check the hook strip for a visual that sells the promise
- first caption starts at 2.7s

## Look at these before shipping (the automatic pass cannot judge them)
- sheets/hook_strip.png: does the first 3s show the promise with motion, readable MUTED?
- sheets/phone_360px.png: is text legible at phone size? safe zones respected?
- sheets/contact.png: does the visual style stay consistent scene to scene?
- sheets/ending_strip.png: does it land (not just stop)?
- sheets/around_events.png (if present): is each flagged pop/flash a defect or intentional?