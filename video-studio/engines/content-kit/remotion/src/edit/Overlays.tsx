import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { Appear } from './Appear';
import { DISPLAY } from './fonts';
import { COLORS, SAFE, SAFE_CENTERED_WIDTH } from './theme';

/** Fade-out shared by all overlays: the last 8 frames. */
const useFadeOut = (durationInFrames: number) => {
  const frame = useCurrentFrame();
  return interpolate(frame, [durationInFrames - 8, durationInFrames], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
};

/**
 * A number with one line under it, upper third of the frame.
 *
 * Whether the dark or the light text color works depends on the footage
 * behind it — bright wall means dark text. Check against the actual clip,
 * not against the default.
 */
export const StatOverlay: React.FC<{
  value: string;
  label: string;
  durationInFrames: number;
  /** Set true when the footage behind the overlay is bright. */
  onLight?: boolean;
}> = ({ value, label, durationInFrames, onLight = false }) => {
  const color = onLight ? COLORS.textOnLight : COLORS.text;

  return (
    <AbsoluteFill
      style={{
        alignItems: 'center',
        paddingTop: SAFE.top + 60,
        opacity: useFadeOut(durationInFrames),
      }}
    >
      <Appear kind="soft">
        <div
          style={{
            fontFamily: DISPLAY,
            textAlign: 'center',
            maxWidth: SAFE_CENTERED_WIDTH,
          }}
        >
          <div style={{ fontSize: 128, fontWeight: 700, lineHeight: 1, color }}>
            {value}
          </div>
          <div style={{ fontSize: 42, marginTop: 16, color }}>{label}</div>
        </div>
      </Appear>
    </AbsoluteFill>
  );
};

/**
 * The comment trigger: one italic line, lower third, above the subtitle
 * baseline. Stays inside the centered safe width so it clears the action
 * column.
 */
export const QuestionOverlay: React.FC<{
  text: string;
  durationInFrames: number;
}> = ({ text, durationInFrames }) => {
  return (
    <AbsoluteFill
      style={{
        alignItems: 'center',
        justifyContent: 'flex-end',
        paddingBottom: 1920 - (SAFE.actionColumnFromY - 40),
        opacity: useFadeOut(durationInFrames),
      }}
    >
      <Appear kind="soft">
        <div
          style={{
            fontFamily: DISPLAY,
            fontStyle: 'italic',
            fontSize: 52,
            lineHeight: 1.25,
            color: COLORS.text,
            textAlign: 'center',
            maxWidth: SAFE_CENTERED_WIDTH,
            textShadow: `0 2px 24px ${COLORS.scrim}`,
          }}
        >
          {text}
        </div>
      </Appear>
    </AbsoluteFill>
  );
};
