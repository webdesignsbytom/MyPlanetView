import React, { useEffect, useRef, useState } from 'react';
// Components
import CopyFieldButton from '@/components/common/CopyFieldButton';
import ShareLinkButton from '@/components/common/ShareLinkButton';
// Utils
import { DAILY_URL, resultText, resultTitle } from '@/utils/daily/dailyWords';

// How long the copy icon shows its tick
const COPIED_MS = 2000;

/**
 * The day's result to share once it's over (19 Dec 2026, the user's drawing: at the top of the
 * card's right side): the words to paste into chats (never the answer: squares and arrows, a lost
 * day's closest miss in the viewer's `unit`) with the site's copy icon inside the box at its top
 * right (21 Dec 2026, the user's wish: "this should have a copy icon inside the input", as every
 * share link's field has; a "Copy the result" button before), a tick for a moment once copied,
 * then "Share your result", and a line saying the copy worked.
 */
function DailyResult({ number, guesses, won, unit = 'km' }) {
  const [note, setNote] = useState('');
  const [copied, setCopied] = useState(false);
  const timer = useRef(null);
  useEffect(() => () => clearTimeout(timer.current), []);
  const text = resultText({ number, guesses, won }, { unit });

  const copy = async () => {
    clearTimeout(timer.current);
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      setNote('The result is copied: paste it into a chat.');
      timer.current = setTimeout(() => setCopied(false), COPIED_MS);
    } catch {
      setCopied(false);
      setNote('It couldn’t be copied here: select the result above and copy it.');
    }
  };

  return (
    <div className='grid gap-3' data-daily-share=''>
      <p className='sr-only'>Your result, to paste into a chat:</p>
      <div className='relative'>
        <p className='whitespace-pre-line break-words rounded-md border border-field-edge bg-field py-2 pl-3 pr-12 font-mono text-sm text-colour4' data-daily-share-text=''>
          {text}
        </p>
        <CopyFieldButton place='top' copied={copied} onCopy={copy} label='Copy the result' data-daily-copy='' />
      </div>
      <div className='grid'>
        <ShareLinkButton
          link={DAILY_URL}
          message={resultText({ number, guesses, won }, { url: null, unit })}
          subject={resultTitle(number)}
          contentType='daily_landmark'
          name='your result'
          title='Share your result'
        >
          Share your result
        </ShareLinkButton>
        {/* Always in the page (a live region added or shown later may go unread), taking no
            room until it has something to say */}
        <p role='status' className='mt-2 text-sm empty:mt-0'>
          {note}
        </p>
      </div>
    </div>
  );
}

export default DailyResult;
