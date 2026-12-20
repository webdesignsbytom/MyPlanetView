import React, { useEffect, useRef, useState } from 'react';
// Icons
import { FaExternalLinkAlt, FaRegCopy } from 'react-icons/fa';
import { IoShareSocial } from 'react-icons/io5';
import { FiCheck, FiLink } from 'react-icons/fi';
// Components
import Button from '@/components/common/Button';
import ShareLinkButton from '@/components/common/ShareLinkButton';
import { INPUT_SURFACE_CLASS } from '@/components/ui/TextInput';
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
 *   `fieldProps` go on the field (`data-*`); `details` shows under the buttons (the share code),
 *   with a reset's link at the end of its row;
 * - `reset` `{ label, question, busy, onConfirm }`: a new link, asked first (`onConfirm` answering
 *   `false` keeps the question open, as when it failed); `children` more buttons, in a row under.
 * The field is a text field like every other (INPUT_SURFACE_CLASS), and "Copy link", "Share" and
 * "Open it" small buttons with icons beside it from `sm`, under it on phones (9 Dec 2026, the
 * user's wish: a field of its own with square corners, and two big stretched buttons).
 * `feature` (the share dialog's own link, 17 Dec 2026, the user's design): a link icon in the
 * field, "Copy link" the full-size main button, "Share" its icon alone beside it, and the reset's
 * link under them at the right.
 * `copyInField` (the account page's postcards, 20 Dec 2026, the user's wish: "the buttons dont fit.
 * there should be a copy icon people can tap on the right inside the input"): the copy button is an
 * icon inside the field at its right (a tick once copied), so only "Share" (and "Open it") are
 * buttons, side by side on a phone too.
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
  feature = false,
  copyInField = false,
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
  const resetButton =
    reset && !confirming ? (
      <button
        type='button'
        onClick={() => setConfirming(true)}
        className={`${feature ? 'justify-self-end text-sm' : 'justify-self-start text-xs'} underline underline-offset-2`}
      >
        {reset.label}
      </button>
    ) : null;

  const copyLabel = name ? `Copy the link to ${name}` : undefined;
  const inField = field && copyInField;
  // The buttons beside (or under) the field: "Copy link" unless it's inside it, "Share", "Open it"
  const buttonCount = (inField ? 0 : 1) + 1 + (openable ? 1 : 0);
  const fieldInput = field ? (
    <input
      readOnly
      value={link}
      aria-label={label}
      onFocus={(e) => e.target.select()}
      className={`${INPUT_SURFACE_CLASS} truncate text-sm ${inField ? 'pr-12!' : ''}`}
      {...fieldProps}
    />
  ) : null;
  return (
    <div className='grid gap-2'>
      {feature ? (
        <div className='grid gap-2 sm:grid-cols-[minmax(0,1fr)_auto]' data-share-link-row data-share-link-feature=''>
          <span className='relative grid'>
            <FiLink aria-hidden='true' className='pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-lg text-atlas-gold' />
            <input
              readOnly
              value={link}
              aria-label={label}
              onFocus={(e) => e.target.select()}
              className={`${INPUT_SURFACE_CLASS} truncate pl-10!`}
              {...fieldProps}
            />
          </span>
          <div className='grid grid-cols-[minmax(0,1fr)_auto] gap-2' data-share-link-actions>
            <Button onClick={copy} ariaLabel={copyLabel}>
              <FaRegCopy aria-hidden='true' className='self-center' />
              <span>{copied ? 'Copied' : 'Copy link'}</span>
            </Button>
            <ShareLinkButton
              iconOnly
              icon={<IoShareSocial aria-hidden='true' className='self-center text-lg' />}
              link={link}
              message={message}
              subject={subject}
              contentType={contentType}
              name={name}
            />
          </div>
        </div>
      ) : (
        <div className={field ? 'grid gap-2 sm:grid-cols-[minmax(0,1fr)_auto]' : 'grid'} data-share-link-row>
          {inField ? (
            <span className='relative grid' data-share-link-field=''>
              {fieldInput}
              {/* A copy icon to tap inside the field, at its right */}
              <button
                type='button'
                onClick={copy}
                aria-label={copyLabel || 'Copy link'}
                title='Copy link'
                className='absolute right-1 top-1/2 grid size-9 -translate-y-1/2 place-items-center rounded-md text-base text-atlas-gold transition hover:bg-atlas-gold/15 pointer-coarse:size-10'
                data-share-link-copy={copied ? 'copied' : ''}
              >
                {copied ? <FiCheck aria-hidden='true' strokeWidth={3} /> : <FaRegCopy aria-hidden='true' />}
              </button>
            </span>
          ) : (
            fieldInput
          )}
          <div
            className={`grid gap-2 sm:grid-flow-col sm:grid-cols-none sm:auto-cols-max ${['grid-cols-1', 'grid-cols-2', 'grid-cols-3'][buttonCount - 1]} ${field ? '' : 'sm:justify-start'}`}
            data-share-link-actions
          >
            {inField ? null : (
              <Button quiet small onClick={copy} ariaLabel={copyLabel}>
                <FaRegCopy aria-hidden='true' className='self-center' />
                <span>{copied ? 'Copied' : 'Copy link'}</span>
              </Button>
            )}
            <ShareLinkButton small icon={<IoShareSocial aria-hidden='true' className='self-center' />} link={link} message={message} subject={subject} contentType={contentType} name={name} />
            {openable ? (
              <a
                href={link}
                target='_blank'
                rel='noopener noreferrer'
                className='btn-paper grid-row justify-center gap-2 [--btn-leading:1.25rem] [--btn-pad-x:0.75rem] [--btn-pad-y:0.25rem] [--btn-size:1rem] pointer-coarse:[--btn-pad-y:0.5rem]'
                aria-label={`Open ${name || 'the link'} (opens in a new tab)`}
              >
                <FaExternalLinkAlt aria-hidden='true' className='self-center text-xs' />
                <span>Open it</span>
              </a>
            ) : null}
          </div>
        </div>
      )}
      {children ? <div className='grid gap-2 sm:auto-cols-fr sm:grid-flow-col'>{children}</div> : null}
      {/* The share code and "Reset link" on one row, the link at its end (9 Dec 2026, the user's wish) */}
      {details || resetButton ? (
        <div className={details && resetButton ? 'grid grid-cols-[minmax(0,1fr)_auto] items-baseline gap-3' : 'grid'} data-share-link-foot>
          {details}
          {resetButton}
        </div>
      ) : null}
      <p className={note.shown ? 'text-sm' : 'sr-only'} aria-live='polite'>
        {note.text}
      </p>
      {reset && confirming ? (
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
      ) : null}
    </div>
  );
}

export default ShareLinkBox;
