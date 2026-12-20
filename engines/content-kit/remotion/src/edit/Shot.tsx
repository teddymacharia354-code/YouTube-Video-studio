import React from 'react';
import { Video } from '@remotion/media';
import {
  AbsoluteFill,
  Easing,
  interpolate,
  staticFile,
  useCurrentFrame,
} from 'remotion';
import type { Shot as ShotType } from './timeline';
import { COLORS, SUBJECT_OFFSET } from './theme';

/** Short fade against clicking at the cut points — every take carries its own room tone level. */
const AUDIO_FADE = 2;

export const Shot: React.FC<{
  shot: ShotType;
  dir?: string;
  /**
   * Frames of audio fade on both edges. Default 2; a cut without silences
   * leaves only ~0.06 s before the first sound and fades over 1 frame,
   * otherwise the fade lands on the word onset.
   */
  audioFade?: number;
}> = ({ shot, dir = 'clips', audioFade = AUDIO_FADE }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = shot;

  const scale = interpolate(
    frame,
    [0, durationInFrames],
    [shot.zoom, shot.zoomTo],
    {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
      easing: Easing.linear,
    },
  );

  return (
    <AbsoluteFill style={{ backgroundColor: COLORS.background, overflow: 'hidden' }}>
      <Video
        src={staticFile(`${dir}/${shot.id}.mp4`)}
        durationInFrames={durationInFrames}
        volume={(f) =>
          interpolate(
            f,
            [0, audioFade, durationInFrames - audioFade, durationInFrames],
            [0, 1, 1, 0],
            { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' },
          )
        }
        style={{
          width: '100%',
          height: '100%',
          objectFit: 'cover',
          scale: String(scale),
          /* Keeps the subject's face still while zooming — see theme.ts. */
          translate: `0px ${(scale - 1) * SUBJECT_OFFSET}px`,
        }}
      />
    </AbsoluteFill>
  );
};
