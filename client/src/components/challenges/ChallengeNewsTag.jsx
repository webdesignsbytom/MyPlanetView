import React, { useState } from 'react';
import { Link } from 'react-router-dom';
// Components
import LuggageTag from '@/components/map/LuggageTag';
import CloseStamp from '@/components/common/CloseStamp';
// Hooks
import useNoteClose from '@/hooks/useNoteClose';
import useMyChallenges from '@/hooks/useMyChallenges';
// Constants
import { challengePath } from '@/utils/constants/routes';
// Utils
import { mapNoteWords } from '@/utils/challenges/challengeWords';
import { todayString } from '@/utils/offers/offerContext';

const CLOSED_KEY = 'mpv:challengeNoteClosed';
const readClosed = () => {
  try {
    return sessionStorage.getItem(CLOSED_KEY);
  } catch {
    return null;
  }
};

/**
 * A friends challenge with news since you last looked (docs/history/HISTORY.md job 23, the user's wish:
 * "people can just check in and see that their rank has changed or new results are in"): in the
 * map's notes, "You're 2nd in Most countries 2027" and "Open the challenge", from your
 * challenges list (kept for the visit, checked quietly). Opening the challenge marks it seen, so
 * the note goes; closed, it stays away for the day.
 */
function ChallengeNewsTag() {
  const { challenges } = useMyChallenges();
  const [today] = useState(() => todayString());
  const [closed, setClosed] = useState(readClosed);
  const withNews = (challenges ?? []).find((c) => c.news) ?? null;
  const key = withNews ? `${withNews.id}:${today}` : null;
  const shown = Boolean(withNews) && closed !== key;

  const close = () => {
    if (!shown) return;
    try {
      sessionStorage.setItem(CLOSED_KEY, key);
    } catch {
      // Storage blocked: it closes for now
    }
    setClosed(key);
  };
  // In the map's notes, its close stamp closes them all
  const closeNotes = useNoteClose(close);

  if (!shown) return null;
  return (
    <LuggageTag as='section' aria-label='Friends challenge news' className='max-w-[min(24rem,calc(100vw-1.5rem))] text-sm' data-challenge-note={withNews.id}>
      <span className='grid grid-cols-[minmax(0,1fr)_auto] items-start gap-2'>
        <span className='grid gap-1.5'>
          <span className='font-semibold'>{mapNoteWords(withNews)}</span>
          <span className='text-xs'>Something changed since you last looked.</span>
          <Link to={challengePath(withNews.id)} className='justify-self-start text-xs font-semibold text-poster-red-deep underline underline-offset-2'>
            Open the challenge
          </Link>
        </span>
        <CloseStamp small onClick={closeNotes} label='Close: friends challenge news' />
      </span>
    </LuggageTag>
  );
}

export default ChallengeNewsTag;
