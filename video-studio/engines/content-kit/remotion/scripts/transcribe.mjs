/**
 * Word-level transcription via whisper.cpp — installs itself on first run.
 *
 * Usage:
 *   node scripts/transcribe.mjs <audio.wav ...> [--model medium] [--lang de] [--merge public/subtitles.json]
 *
 * Inputs must be 16 kHz mono WAV:
 *   ffmpeg -i clip.mp4 -ar 16000 -ac 1 clip.wav
 *
 * Writes <input>.json (a @remotion/captions Caption[]) next to each input.
 * With --merge, additionally writes one JSON object keyed by input basename
 * (the clip id) — the format SubtitleTrack expects in public/subtitles.json.
 */
import path from 'node:path';
import fs from 'node:fs';
import {
  downloadWhisperModel,
  installWhisperCpp,
  toCaptions,
  transcribe,
} from '@remotion/install-whisper-cpp';

const WHISPER_VERSION = '1.7.4';
const WHISPER_DIR = path.join(process.cwd(), 'whisper');

const args = process.argv.slice(2);
const flag = (name) => {
  const i = args.indexOf(`--${name}`);
  return i === -1 ? null : args.splice(i, 2)[1];
};

const model = flag('model') ?? 'medium';
const language = flag('lang');
const mergeTarget = flag('merge');
const inputs = args;

if (inputs.length === 0) {
  console.error('No input files. Usage: node scripts/transcribe.mjs <audio.wav ...>');
  process.exit(1);
}

await installWhisperCpp({ to: WHISPER_DIR, version: WHISPER_VERSION });
await downloadWhisperModel({ model, folder: WHISPER_DIR });

const merged = {};

for (const input of inputs) {
  const { transcription } = await transcribe({
    inputPath: path.resolve(input),
    whisperPath: WHISPER_DIR,
    whisperCppVersion: WHISPER_VERSION,
    model,
    tokenLevelTimestamps: true,
    ...(language ? { language } : {}),
  });

  const { captions } = toCaptions({ whisperCppOutput: transcription });

  const outPath = input.replace(/\.wav$/i, '') + '.json';
  fs.writeFileSync(outPath, JSON.stringify(captions, null, 2));
  console.log(`${outPath} — ${captions.length} tokens`);

  merged[path.basename(input).replace(/\.wav$/i, '')] = captions;
}

if (mergeTarget) {
  fs.mkdirSync(path.dirname(mergeTarget), { recursive: true });
  fs.writeFileSync(mergeTarget, JSON.stringify(merged, null, 2));
  console.log(`${mergeTarget} — ${Object.keys(merged).length} clips`);
}
