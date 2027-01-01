import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
// Api
import { getDeal } from '@/api/plansApi';
// Components
import LuggageTag from '@/components/map/LuggageTag';
import CloseStamp from '@/components/common/CloseStamp';
// Hooks
import useNoteClose from '@/hooks/useNoteClose';
// Constants
import { ACCOUNT_PAGE_URL } from '@/utils/constants/routes';
// Utils
import { dealTagWords } from '@/utils/plans/dealOffers';
import { onPlanChanged } from '@/utils/plans/planEvents';
import { todayString } from '@/utils/offers/offerContext';

const CLOSED_KEY = 'mpv:dealTagClosed';
const readClosed = () => {
  try {
    return sessionStorage.getItem(CLOSED_KEY);
  } catch {
    return null;
  }
};

/**
 * A special offer running (HISTORY.md job 22; docs/API.md "Special offers"): on the maps the viewer
 * owns, a luggage tag in the map's notes, "25% off, just for you", what it is and its last day,
 * and "See my offer", to the account page's plan card. It asks for the account's offer once (GET
 * /billing/deal), and again when the plan changes in this tab. Closed, it stays away for the day.
 */
function DealTag() {
  const [deal, setDeal] = useState(null);
  const [today] = useState(() => todayString());
  const [closed, setClosed] = useState(readClosed);

  useEffect(() => {
    let alive = true;
    const load = () =>
      getDeal()
        .then((reply) => alive && setDeal(reply?.deal ?? null))
        .catch(() => {});
    load();
    const stop = onPlanChanged(load);
    return () => {
      alive = false;
      stop();
    };
  }, []);

  const shown = Boolean(deal) && closed !== `${deal.id}:${today}`;
  const close = () => {
    if (!shown) return;
    const key = `${deal.id}:${today}`;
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
  const words = dealTagWords(deal);
  return (
    <LuggageTag as='section' aria-label='Your special offer' className='max-w-[min(24rem,calc(100vw-1.5rem))] text-sm' data-deal-tag={deal.percentOff}>
      <span className='grid grid-cols-[minmax(0,1fr)_auto] items-start gap-2'>
        <span className='grid gap-1.5'>
          <span className='font-semibold'>{words.title}</span>
          <span className='text-xs'>{words.text}</span>
          <Link
            to={`${ACCOUNT_PAGE_URL}#account-plan-heading`}
            className='justify-self-start text-xs font-semibold text-poster-red-deep underline underline-offset-2'
          >
            See my offer
          </Link>
        </span>
        <CloseStamp small onClick={closeNotes} label='Close: your special offer' />
      </span>
    </LuggageTag>
  );
}

export default DealTag;
