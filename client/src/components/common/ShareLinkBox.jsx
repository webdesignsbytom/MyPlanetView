import React, { useEffect, useRef, useState } from 'react';
// Components
import Button from '@/components/common/Button';
import ShareLinkButton from '@/components/common/ShareLinkButton';
// Utils
import { trackShare } from '@/utils/analytics/siteActions';

const COPIED_MS = 2500;
const COPY_FAILED = 'It couldn’t be copied here: select the link and copy it yourself.';

/**
 * A link to share (29 Nov 2026, the user's wish: one piece for every link, never a copy each;
 * docs/FEATURE-PLAN.md "Sharing links"): the link in a field to select, "Copy link", "Share" (the
 * share dialog: chat apps, a text, email, social sites), and the place's own touches. Each place's
 * words come from utils/sharing/shareLinks.js. Used by the map's sharing dialog, slideshows,
 * postcards, Vs mode, friends challenges, "Invite a friend", guess games and gifts.
 * - `link`, `label` (the field's name), `name` (what the link is to, naming the buttons: "Copy the
 *   link to Paris and Rome"), `message`, `subject`, `contentType` (the share dialog's words);
 * - `field: false` leaves the field out; `openable` adds "Open it" in a new tab; `copiedNote` says
 *   what to do with a copied link (else the button says "Copied" and screen readers hear it);
 *   `fieldProps` go on the field (`data-*`); `details` shows under the buttons (the share code);
 * - `reset` `{ label, question, busy, onConfirm }`: a new link, asked first (`onConfirm` answering
 *   `false` keeps the question open, as when it failed); `children` more buttons in the row.
 */
function ShareLinkBox({
  link,
  label = 'Share link',
  name = null,
  message = '',
  subject = '',
  contentType = 'link',
  field = true,
  openable = false,
  copiedNote = '',
  fieldProps = null,
  details = null,
  reset = null,
  children = null,
}) {
  const [copied, setCopied] = useState(false);
  const [note, setNote] = useState({ text: '', shown: false });
  const [confirming, setConfirming] = useState(false);
  const timer = useRef(null);
  useEffect(() => () => clearTimeout(timer.current), []);

  const copy = async () => {
    clearTimeout(timer.current);
    try {
      await navigator.clipboard.writeText(link);
      setCopied(true);
      setNote(copiedNote ? { text: copiedNote, shown: true } : { text: 'Copied.', shown: false });
      trackShare({ method: 'copy', contentType });
      timer.current = setTimeout(() => setCopied(false), COPIED_MS);
    } catch {
      setCopied(false);
      setNote({ text: COPY_FAILED, shown: true });
    }
  };
  const confirmReset = async () => {
    const done = await reset.onConfirm();
    if (done !== false) setConfirming(false);
  };

  return (
    <div className='grid gap-2'>
      {field ? (
        <input
          readOnly
          value={link}
          aria-label={label}
          onFocus={(e) => e.target.select()}
          className='w-full truncate border border-field-edge bg-field px-2 py-2 text-sm'
          {...fieldProps}
        />
      ) : null}
      <div className='grid gap-2 sm:auto-cols-fr sm:grid-flow-col'>
        <Button quiet onClick={copy} ariaLabel={name ? `Copy the link to ${name}` : undefined}>
          {copied ? 'Copied' : 'Copy link'}
        </Button>
        <ShareLinkButton link={link} message={message} subject={subject} contentType={contentType} name={name} />
        {openable ? (
          <a href={link} target='_blank' rel='noopener noreferrer' className='btn-paper text-center' aria-label={`Open ${name || 'the link'} (opens in a new tab)`}>
            Open it
          </a>
        ) : null}
        {children}
      </div>
      {details}
      <p className={note.shown ? 'text-sm' : 'sr-only'} aria-live='polite'>
        {note.text}
      </p>
      {!reset ? null : confirming ? (
        <div className='grid gap-2 rounded-lg border px-3 py-2 text-sm tone-warn'>
          <p>{reset.question}</p>
          <div className='grid grid-row gap-2'>
            <Button danger busy={reset.busy} onClick={confirmReset}>
              {reset.label}
            </Button>
            <Button quiet onClick={() => setConfirming(false)}>
              Keep this one
            </Button>
          </div>
        </div>
      ) : (
        <button type='button' onClick={() => setConfirming(true)} className='justify-self-start text-xs underline underline-offset-2'>
          {reset.label}
        </button>
      )}
    </div>
  );
}

export default ShareLinkBox;
