import React from 'react';
import { Composition } from 'remotion';
import { Reel } from './edit/Reel';
import { FPS, TOTAL_FRAMES } from './edit/timeline';

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="Reel"
      component={Reel}
      durationInFrames={TOTAL_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
  );
};
