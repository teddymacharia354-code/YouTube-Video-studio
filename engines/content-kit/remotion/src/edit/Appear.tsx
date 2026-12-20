import React from 'react';
import {
  Easing,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';

/**
 * Entrances for cards, text and stickers.
 *
 * Two characters:
 *
 *   'soft' – cards and text. Scales up without overshoot, just decisive
 *            enough not to feel timid.
 *   'pop'  – stickers. A real spring with visible overshoot: snaps past
 *            1.00 and settles. That is the pop.
 */
const SOFT = Easing.bezier(0.16, 1, 0.3, 1);

export const Appear: React.FC<{
  children: React.ReactNode;
  delay?: number;
  kind?: 'soft' | 'pop';
  /** Transform origin — for stickers, the edge they sit on. */
  origin?: string;
  /** 'soft' only: starting scale. */
  from?: number;
}> = ({ children, delay = 0, kind = 'soft', origin = 'center', from = 0.9 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame - delay;

  const scale =
    kind === 'pop'
      ? // low damping, high stiffness, little mass: a short, hard snap
        0.62 +
        0.38 *
          spring({
            frame: t,
            fps,
            config: { damping: 8.5, stiffness: 220, mass: 0.55 },
          })
      : interpolate(t, [0, 10], [from, 1], {
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
          easing: SOFT,
        });

  return (
    <div
      style={{
        transformOrigin: origin,
        opacity: interpolate(t, [0, kind === 'pop' ? 4 : 8], [0, 1], {
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        }),
        scale: String(scale),
      }}
    >
      {children}
    </div>
  );
};
