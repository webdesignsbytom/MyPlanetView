import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
// Api
import { getTrial } from '@/api/plansApi';
// Components
import LuggageTag from '@/components/map/LuggageTag';
import CloseStamp from '@/components/common/CloseStamp';
// Hooks
import useNoteClose from '@/hooks/useNoteClose';
// Constants
import { ACCOUNT_PAGE_URL } from '@/utils/constants/routes';
// Utils
import { trialNoteText, trialThenText } from '@/utils/plans/trials';
import { onPlanChanged } from '@/utils/plans/planEvents';
import { todayString } from '@/utils/offers/offerContext';

const CLOSED_KEY = 'mpv:trialTagClosed';
const readClosed = () => {
  try {
    return sessionStorage.getItem(CLOSED_KEY);
  } catch {
    return null;
  }
};

/**
 * A free trial running (docs/API.md "Free trials"; 7 Dec 2026): on the maps the viewer owns, a
 * luggage tag in the map's notes, "First Class trial: 12 days left", what happens when it ends
 * ("Then £7.99 a month from 6 January 2027.") and "Your plan", to the account page's plan card. It asks for the account's trial once (GET /billing/trial), and
 * again when one starts in this tab. Closed, it stays away for the day.
 */
function TrialTag() {
  const [trial, setTrial] = useState(null);
  const [today] = useState(() => todayString());
  const [closed, setClosed] = useState(readClosed);

  useEffect(() => {
    let alive = true;
    const load = () =>
      getTrial()
        .then((reply) => alive && setTrial(reply?.trial ?? null))
        .catch(() => {});
    load();
    const stop = onPlanChanged(load);
    return () => {
      alive = false;
      stop();
    };
  }, []);

  const shown = Boolean(trial) && closed !== `${trial.plan}:${today}`;
  const close = () => {
    if (!shown) return;
    const key = `${trial.plan}:${today}`;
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
    <LuggageTag as='section' aria-label='Your free trial' className='max-w-[min(24rem,calc(100vw-1.5rem))] text-sm' data-trial-tag={trial.plan}>
      <span className='grid grid-cols-[minmax(0,1fr)_auto] items-start gap-2'>
        <span className='grid gap-1.5'>
          <span className='font-semibold'>{trialNoteText(trial)}</span>
          <span className='text-xs'>{trialThenText(trial)}</span>
          <Link
            to={`${ACCOUNT_PAGE_URL}#account-plan-heading`}
            className='justify-self-start text-xs font-semibold text-poster-red-deep underline underline-offset-2'
          >
            Your plan
          </Link>
        </span>
        <CloseStamp small onClick={closeNotes} label='Close: your free trial' />
      </span>
    </LuggageTag>
  );
}

export default TrialTag;
