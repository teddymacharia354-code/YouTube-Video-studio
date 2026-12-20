import React, { useCallback, useEffect, useMemo, useState } from 'react';
import {
  AbsoluteFill,
  Sequence,
  staticFile,
  useCurrentFrame,
  useDelayRender,
  useVideoConfig,
} from 'remotion';
import { createTikTokStyleCaptions } from '@remotion/captions';
import type { Caption, TikTokPage } from '@remotion/captions';
import { SUBTITLE } from './fonts';
import {
  COLORS,
  SAFE,
  SAFE_CENTERED_WIDTH,
  SUBTITLE_BASELINE_Y,
  SUBTITLE_FONT_SIZE,
} from './theme';

/**
 * Burned-in subtitles.
 *
 * They run with the spoken text and highlight the word currently being
 * spoken; the block itself stands still. Regular weight, not bold — the
 * outline carries legibility, bold shouts.
 *
 * Position: bottom edge on SUBTITLE_BASELINE_Y, centered, at most
 * SAFE_CENTERED_WIDTH wide. That keeps the text left of the Instagram
 * action column and off the nav bar.
 */

/** How often the subtitles turn over. Smaller = fewer words per page. */
const SWITCH_EVERY_MS = 1100;

/**
 * Outline from eight directions. `-webkit-text-stroke` would sit centered
 * on the glyph edge and thin out the letters.
 *
 * At 33 px only 1 px strong: a letter stem is about 3 px wide here — a
 * heavier outline from both sides leaves hardly any core and the type
 * turns grey. The soft shadow does the actual separation from the footage.
 */
const OUTLINE = [
  `1px 0 0 ${COLORS.scrim}`,
  `-1px 0 0 ${COLORS.scrim}`,
  `0 1px 0 ${COLORS.scrim}`,
  `0 -1px 0 ${COLORS.scrim}`,
  `1px 1px 0 ${COLORS.scrim}`,
  `-1px 1px 0 ${COLORS.scrim}`,
  `1px -1px 0 ${COLORS.scrim}`,
  `-1px -1px 0 ${COLORS.scrim}`,
  `0 2px 10px ${COLORS.scrim}D9`,
  `0 0 22px ${COLORS.scrim}8C`,
].join(', ');

export type SubtitlesByClip = Record<string, Caption[]>;

type Word = { text: string; fromMs: number; toMs: number };

/**
 * Whisper emits sub-word pieces ("edu" + "cation"). Highlighting those
 * individually would run the emphasis through the middle of a word.
 * Anything that does not start with a space belongs to the previous piece.
 */
const mergeIntoWords = (
  tokens: { text: string; fromMs: number; toMs: number }[],
): Word[] => {
  const words: Word[] = [];

  for (const token of tokens) {
    const startsWord = token.text.startsWith(' ') || words.length === 0;

    if (startsWord) {
      words.push({ ...token });
    } else {
      const prev = words[words.length - 1];
      prev.text += token.text;
      prev.toMs = token.toMs;
    }
  }

  return words;
};

const SubtitlePage: React.FC<{ page: TikTokPage; baseMs: number }> = ({
  page,
  baseMs,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  /* `baseMs` is the clip time at which this Sequence starts. On the first
     page it lies before `page.startMs`, because the subtitle starts with
     the clip — without this reference the highlight would run ahead. */
  const nowMs = baseMs + (frame / fps) * 1000;
  const words = useMemo(() => mergeIntoWords(page.tokens), [page.tokens]);

  return (
    <AbsoluteFill
      style={{
        alignItems: 'center',
        justifyContent: 'flex-end',
        paddingBottom: 1920 - SUBTITLE_BASELINE_Y,
        paddingLeft: SAFE.side,
        paddingRight: SAFE.side,
      }}
    >
      <div
        style={{
          fontFamily: SUBTITLE,
          fontWeight: 400,
          fontSize: SUBTITLE_FONT_SIZE,
          lineHeight: 1.3,
          color: COLORS.subtitle,
          textAlign: 'center',
          textShadow: OUTLINE,
          maxWidth: SAFE_CENTERED_WIDTH,
          whiteSpace: 'pre-wrap',
        }}
      >
        {words.map((word, i) => {
          const active = word.fromMs <= nowMs && word.toMs > nowMs;
          return (
            <span
              key={`${word.fromMs}-${i}`}
              style={{
                color: active ? COLORS.subtitleActive : COLORS.subtitle,
              }}
            >
              {word.text}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export const SubtitleTrack: React.FC<{
  clips: { id: string; from: number; durationInFrames: number }[];
  /** Frame ranges where a card stands — the subtitles stay silent there. */
  blocked: [number, number][];
  fps: number;
  /** Path under public/, e.g. "subtitles.json" — keyed by clip id. */
  src: string;
}> = ({ clips, blocked, fps, src }) => {
  const [data, setData] = useState<SubtitlesByClip | null>(null);
  const { delayRender, continueRender, cancelRender } = useDelayRender();
  const [handle] = useState(() => delayRender());

  const load = useCallback(async () => {
    try {
      const res = await fetch(staticFile(src));
      setData((await res.json()) as SubtitlesByClip);
      continueRender(handle);
    } catch (e) {
      cancelRender(e);
    }
  }, [continueRender, cancelRender, handle, src]);

  useEffect(() => {
    load();
  }, [load]);

  const sequences = useMemo(() => {
    if (!data) return [];

    const isBlocked = (from: number, to: number) =>
      blocked.some(([a, b]) => from < b && to > a);

    return clips.flatMap((clip) => {
      const subtitles = data[clip.id];
      if (!subtitles) return [];

      const { pages } = createTikTokStyleCaptions({
        captions: subtitles,
        combineTokensWithinMilliseconds: SWITCH_EVERY_MS,
      });

      const clipEnd = clip.from + clip.durationInFrames;

      return pages.flatMap((page, i) => {
        const next = pages[i + 1] ?? null;
        /* The first page starts with the clip, the last one runs to its
           end. Otherwise a gap flashes at every cut point — and the
           subtitle belongs to the audio, not to the clip. */
        const startFrameInClip =
          i === 0 ? 0 : Math.round((page.startMs / 1000) * fps);
        const start = clip.from + startFrameInClip;
        const end = next
          ? Math.min(
              clip.from + Math.round((next.startMs / 1000) * fps),
              clipEnd,
            )
          : clipEnd;
        const duration = end - start;

        if (duration <= 0) return [];
        if (isBlocked(start, end)) return [];

        return [
          <Sequence
            key={`${clip.id}-${i}`}
            name={`Sub ${clip.id} ${i + 1}`}
            from={start}
            durationInFrames={duration}
          >
            <SubtitlePage page={page} baseMs={(startFrameInClip / fps) * 1000} />
          </Sequence>,
        ];
      });
    });
  }, [data, clips, blocked, fps]);

  if (!data) return null;

  return <AbsoluteFill>{sequences}</AbsoluteFill>;
};
