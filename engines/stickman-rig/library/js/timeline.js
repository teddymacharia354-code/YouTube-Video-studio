// Deterministic Frame-Seekable Timeline Controller (window.seekToFrame(f) @ 30.0 FPS)
export class DeterministicTimeline {
  constructor(fps = 30, durationSec = 68.3) {
    this.fps = fps;
    this.duration = durationSec;
    this.totalFrames = Math.round(fps * durationSec);
  }
  frameToTime(frameIdx) {
    return Math.max(0, Math.min(this.duration, frameIdx / this.fps));
  }
}
