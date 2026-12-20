/**
 * Visual language — per brand.
 *
 * Everything in COLORS and the font choices in fonts.ts comes from BRAND.md
 * and FORMATS.md. The values below are neutral placeholders: legible, but
 * deliberately unbranded. Replace them before the first render — and ask the
 * user before inventing colors that are not in the foundation files.
 */

export const COLORS = {
  /** Composition background behind every clip. */
  background: '#000000',
  /** Overlay text on dark or busy footage. Never pure #FFF — it clips. */
  text: '#F5F4F2',
  /** Overlay text on bright footage (e.g. a white wall). */
  textOnLight: '#1A1A1E',
  /** Single accent color. One is enough. */
  accent: '#D8C9A8',
  /** Dark tone for scrims and the subtitle outline. */
  scrim: '#121216',
  /** Subtitle base color. Slightly warm off-white reads calmer than pure white. */
  subtitle: '#FAF8F4',
  /** The word currently being spoken. Differs by hue, not by brightness. */
  subtitleActive: '#D8C9A8',
} as const;

/**
 * Safe zone, measured against the Instagram Reels mask (1080×1920).
 *
 * The commonly quoted values (top 150 / bottom 260) are far too optimistic —
 * the header covers almost twice as much, the caption and nav bar eat the
 * bottom. Measured free area:
 *
 *   free:  x 60…1021,  y 296…1533
 *   from y ≥ 1179 the right action column (like, comment, share, menu)
 *   cuts in — there the free area already ends at x 886.
 */
export const SAFE = {
  top: 296,
  bottom: 386,
  side: 60,
  /** From this height on, the action column on the right eats into the frame. */
  actionColumnFromY: 1179,
  /** Right edge below actionColumnFromY. */
  actionColumnX: 886,
} as const;

/**
 * Maximum text width for anything centered below SAFE.actionColumnFromY:
 * 2 × (886 − 540) = 692. Subtitles and cards stay left of the action column.
 */
export const SAFE_CENTERED_WIDTH = 692;

/** Subtitle block: bottom edge sits on this y. 33 px ≈ 11 pt at 1080 px width. */
export const SUBTITLE_BASELINE_Y = 1420;
export const SUBTITLE_FONT_SIZE = 33;

/**
 * Per-shoot calibration: keeps the subject's face still while zooming.
 *
 * A face rarely sits at 50% of the frame height. When it sits higher, zooming
 * in pushes it up and out of frame. This offset shifts the image down as the
 * scale grows, so the head stays put and the crop eats the bottom of the
 * frame instead — usually the least interesting part.
 *
 * Rule of thumb: offset ≈ (0.5 − faceY) × 1920, where faceY is the face's
 * vertical position as a fraction of frame height (e.g. 0.39 → ≈ 211).
 * 0 means: face is centered, nothing to compensate.
 */
export const SUBJECT_OFFSET = 0;
