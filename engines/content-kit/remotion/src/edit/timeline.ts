/**
 * Cut list — the single file the /remotion-cut skill writes per video.
 *
 * Every shot references a trimmed, normalized clip in public/clips/
 * (1080×1920, 30 fps, H.264). `sourceIn` is the timecode in the raw
 * footage — it keeps every cut traceable back to the original file.
 */

export const FPS = 30;

export type Shot = {
  /** File name in public/clips/ without extension, e.g. "01-hook". */
  id: string;
  /** Beat from the script, e.g. "HOOK" or "BODY 1 · number". */
  beat: string;
  /** The wording as actually spoken in the take. */
  text: string;
  /** Start time in the raw footage (seconds) — for traceability only. */
  sourceIn: number;
  /** Clip length in frames. */
  durationInFrames: number;
  /**
   * Framing. With a static camera the perspective change between beats
   * happens here: every cut changes the focal width, otherwise the cuts
   * read as jump cuts.
   */
  zoom: number;
  /** Gentle drift within the take (end value of the zoom). */
  zoomTo: number;
};

export type Overlay =
  | {
      kind: 'stat';
      name: string;
      from: number;
      durationInFrames: number;
      /** The number, e.g. "72 %". */
      value: string;
      /** One line under the number. */
      label: string;
      /** Set true while a card fully covers the subtitle area. */
      blockSubtitles?: boolean;
    }
  | {
      kind: 'question';
      name: string;
      from: number;
      durationInFrames: number;
      /** The comment trigger, e.g. a question to the viewer. */
      text: string;
      blockSubtitles?: boolean;
    };

/**
 * Filled by the /remotion-cut skill. Example shot:
 *
 * {
 *   id: '01-hook',
 *   beat: 'HOOK',
 *   text: 'The exact spoken wording of the take.',
 *   sourceIn: 113.959,
 *   durationInFrames: 203,
 *   zoom: 1.0,
 *   zoomTo: 1.015,
 * }
 */
export const SHOTS: Shot[] = [];

/**
 * Overlays sit on the spoken word, not on the cut — at the earliest 0.3 s
 * after their cut, never two at once, the last one ends before the video
 * does. Exception: a comment trigger holds until the last frame, because
 * reels loop.
 */
export const OVERLAYS: Overlay[] = [];

/** Freeze frame at the end, so the closing line can be read. 0 = none. */
export const TAIL_FRAMES = 60;

export const shotStart = (index: number): number =>
  SHOTS.slice(0, index).reduce((sum, s) => sum + s.durationInFrames, 0);

export const CUT_FRAMES = SHOTS.reduce((sum, s) => sum + s.durationInFrames, 0);

export const TOTAL_FRAMES = Math.max(CUT_FRAMES + TAIL_FRAMES, 1);
