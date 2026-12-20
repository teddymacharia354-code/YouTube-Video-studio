import React from 'react';
import { Video } from '@remotion/media';
import { AbsoluteFill, Freeze, Sequence, staticFile } from 'remotion';
import { Shot } from './Shot';
import { StatOverlay, QuestionOverlay } from './Overlays';
import { SubtitleTrack } from './SubtitleTrack';
import { COLORS, SUBJECT_OFFSET } from './theme';
import {
  CUT_FRAMES,
  FPS,
  OVERLAYS,
  SHOTS,
  TAIL_FRAMES,
  shotStart,
} from './timeline';

/** Last frame of the closing clip, muted — so the closing line can be read. */
const TailFreeze: React.FC = () => {
  const last = SHOTS[SHOTS.length - 1];

  return (
    <Freeze frame={last.durationInFrames - 1}>
      <AbsoluteFill style={{ backgroundColor: COLORS.background, overflow: 'hidden' }}>
        <Video
          src={staticFile(`clips/${last.id}.mp4`)}
          durationInFrames={last.durationInFrames}
          muted
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            scale: String(last.zoomTo),
            translate: `0px ${(last.zoomTo - 1) * SUBJECT_OFFSET}px`,
          }}
        />
      </AbsoluteFill>
    </Freeze>
  );
};

export const Reel: React.FC = () => {
  if (SHOTS.length === 0) {
    return (
      <AbsoluteFill
        style={{
          backgroundColor: COLORS.background,
          alignItems: 'center',
          justifyContent: 'center',
          color: COLORS.text,
          fontFamily: 'system-ui, sans-serif',
          fontSize: 40,
          padding: 80,
          textAlign: 'center',
        }}
      >
        Fill src/edit/timeline.ts — see the /remotion-cut skill.
      </AbsoluteFill>
    );
  }

  return (
    <AbsoluteFill style={{ backgroundColor: COLORS.background }}>
      {SHOTS.map((shot, i) => (
        <Sequence
          key={shot.id}
          name={`${i + 1} · ${shot.beat}`}
          from={shotStart(i)}
          durationInFrames={shot.durationInFrames}
        >
          <Shot shot={shot} />
        </Sequence>
      ))}

      {TAIL_FRAMES > 0 && (
        <Sequence name="Tail · freeze frame" from={CUT_FRAMES} durationInFrames={TAIL_FRAMES}>
          <TailFreeze />
        </Sequence>
      )}

      <SubtitleTrack
        clips={SHOTS.map((shot, i) => ({
          id: shot.id,
          from: shotStart(i),
          durationInFrames: shot.durationInFrames,
        }))}
        blocked={OVERLAYS.filter((o) => o.blockSubtitles).map((o) => [
          o.from,
          o.from + o.durationInFrames,
        ])}
        fps={FPS}
        src="subtitles.json"
      />

      {OVERLAYS.map((o) => (
        <Sequence
          key={o.name}
          name={`Overlay · ${o.name}`}
          from={o.from}
          durationInFrames={o.durationInFrames}
        >
          {o.kind === 'stat' ? (
            <StatOverlay
              value={o.value}
              label={o.label}
              durationInFrames={o.durationInFrames}
            />
          ) : (
            <QuestionOverlay text={o.text} durationInFrames={o.durationInFrames} />
          )}
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
