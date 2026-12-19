import React, { useState } from 'react';
// Components
import Button from '@/components/common/Button';
import ShareLinkButton from '@/components/common/ShareLinkButton';
// Utils
import { DAILY_URL, resultText, resultTitle } from '@/utils/daily/dailyWords';

/**
 * The day's result to share once it's over (19 Dec 2026, the user's drawing: at the top of the
 * card's right side): the words to paste into chats (never the answer: squares and arrows, a lost
 * day's closest miss in the viewer's `unit`), then "Copy the result" and "Share your result"
 * side by side (one over the other on a phone, where their words don't fit), and a line saying
 * the copy worked.
 */
function DailyResult({ number, guesses, won, unit = 'km' }) {
  const [copied, setCopied] = useState('');
  const text = resultText({ number, guesses, won }, { unit });

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(text);
      setCopied('The result is copied: paste it into a chat.');
    } catch {
      setCopied('It couldn’t be copied here: select the result above and copy it.');
    }
  };

  return (
    <div className='grid gap-3' data-daily-share=''>
      <p className='sr-only'>Your result, to paste into a chat:</p>
      <p className='whitespace-pre-line break-words rounded-md border border-field-edge bg-field px-3 py-2 font-mono text-sm text-colour4' data-daily-share-text=''>
        {text}
      </p>
      <div className='grid'>
        <div className='grid gap-2 sm:grid-cols-2'>
          <Button onClick={copy}>Copy the result</Button>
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
        </div>
        {/* Always in the page (a live region added or shown later may go unread), taking no
            room until it has something to say */}
        <p role='status' className='mt-2 text-sm empty:mt-0'>
          {copied}
        </p>
      </div>
    </div>
  );
}

export default DailyResult;
