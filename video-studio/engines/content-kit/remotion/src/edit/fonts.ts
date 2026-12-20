import { loadFont as loadInter } from '@remotion/google-fonts/Inter';

/**
 * Typography — per brand, from BRAND.md / FORMATS.md.
 *
 * Two families, separated by function:
 *
 *   DISPLAY  – title cards, quote cards, big numbers. This is where the
 *              brand's voice lives; swap it first.
 *   SUBTITLE – burned-in subtitles. Needs open counters and has to stay
 *              legible small and over moving footage. A humanist sans
 *              almost always beats the display face here.
 *
 * Inter is the neutral placeholder for both. To swap: pick another family
 * from @remotion/google-fonts, or use a system font by plain family name —
 * but then check the render on the target machine: a machine without the
 * font falls back silently.
 */

const { fontFamily: inter } = loadInter('normal', {
  weights: ['400', '600', '700'],
  subsets: ['latin'],
});

/** Titles, quotes, numbers. */
export const DISPLAY = inter;

/** Subtitles. Regular weight — the outline carries legibility, bold shouts. */
export const SUBTITLE = `${inter}, 'Avenir Next', 'Segoe UI', system-ui, sans-serif`;
