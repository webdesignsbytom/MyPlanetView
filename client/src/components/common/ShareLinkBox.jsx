import React, { useEffect, useId, useRef, useState } from 'react';
// Icons
import { FaExternalLinkAlt, FaRegCopy } from 'react-icons/fa';
import { IoShareSocial } from 'react-icons/io5';
import { FiLink } from 'react-icons/fi';
// Components
import Button from '@/components/common/Button';
import CopyFieldButton from '@/components/common/CopyFieldButton';
import ShareLinkButton from '@/components/common/ShareLinkButton';
import TextInput from '@/components/ui/TextInput';
// Utils
import { trackShare } from '@/utils/analytics/siteActions';

const COPIED_MS = 2500;
const COPY_FAILED = 'It couldn’t be copied here: select the link and copy it yourself.';

/**
 * A link to share (29 Nov 2026, the user's wish: one piece for every link, never a copy each;
 * docs/FEATURE-PLAN.md "Sharing links"): the link in a field to select, with a copy icon inside it
 * at its right (21 Dec 2026, the user's wish: "all inputs with a sharing link have the copy icon on
 * the right of the input", site wide), "Share" (the share dialog: chat apps, a text, email, social
 * sites), and the place's own touches. Each place's words come from utils/sharing/shareLinks.js.
 * Used by the map's sharing dialog, slideshows, postcards, Vs mode, friends challenges, "Invite a
 * friend", guess games and gifts.
 * - `link`, `label` (the field's name), `name` (what the link is to, naming the buttons: "Copy the
 *   link to Paris and Rome"), `message`, `subject`, `contentType` (the share dialog's words);
 * - `field: false` leaves the field out, and the copy is then a "Copy link" button beside Share (a
 *   gift's, whose code is shown above it); `openable` adds "Open it" in a new tab; `copiedNote` says
 *   what to do with a copied link (else screen readers hear "Copied."); `fieldProps` go on the field
 *   (`data-*`); `details` shows under the buttons (the share code), with a reset's link at the end
 *   of its row;
 * - `reset` `{ label, question, busy, onConfirm }`: a new link, asked first (`onConfirm` answering
 *   `false` keeps the question open, as when it failed); `children` more buttons, in a row under.
 * The field is a text field like every other (ui/TextInput); the copy icon (CopyFieldButton, a tick
 * for a moment once copied) is inside it, and "Share" and "Open it" small buttons with icons beside
 * it from `sm`, under it on phones, side by side.
 * `feature` (the share dialog's own link, 17 Dec 2026, the user's design): a link icon at the
 * field's left too, "Share" beside it on every screen, and the reset's link under them at the
 * right. Since 21 Dec 2026 (the user's pick from the design lab's boarding pass) "Share" is the
 * burgundy button with its word, no longer its icon alone. `title` (the share dialog's "Share
 * link") names the field over it, with the reset's link at the right of that row (the user's wish,
 * the same day: "put make a new link on the top right on the same row as the text 'share link'").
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
  title = null,
  children = null,
}) {
  const fieldId = useId();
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
  // The buttons beside (or under) the field: "Copy link" only with no field to hold its icon,
  // "Share", "Open it"
  const buttonCount = (field ? 0 : 1) + 1 + (openable ? 1 : 0);
  const fieldInput = field ? (
    <span className='relative grid' data-share-link-field=''>
      {feature ? <FiLink aria-hidden='true' className='pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-lg text-atlas-gold' /> : null}
      <TextInput
        {...fieldProps}
        id={title ? fieldId : fieldProps?.id}
        readOnly
        value={link}
        aria-label={label}
        onFocus={(e) => e.target.select()}
        className={`truncate pr-12! ${feature ? 'pl-10!' : 'text-sm'}`}
      />
      {/* A copy icon to tap inside the field, at its right */}
      <CopyFieldButton
        copied={copied}
        onCopy={copy}
        label={copyLabel || 'Copy link'}
        title='Copy link'
        data-share-link-copy={copied ? 'copied' : ''}
      />
    </span>
  ) : null;
  return (
    <div className='grid gap-2'>
      {title ? (
        // The field's name, and the reset's link at the right of its row
        <div className='grid grid-cols-[minmax(0,1fr)_auto] items-baseline gap-3' data-share-link-title=''>
          <label htmlFor={fieldId} className='text-sm font-semibold'>
            {title}
          </label>
          {resetButton}
        </div>
      ) : null}
      {feature ? (
        <div className='grid grid-cols-[minmax(0,1fr)_auto] gap-2' data-share-link-row data-share-link-feature=''>
          {fieldInput}
          <div className='grid' data-share-link-actions>
            <ShareLinkButton
              quiet={false}
              icon={<IoShareSocial aria-hidden='true' className='self-center' />}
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
          {fieldInput}
          <div
            className={`grid gap-2 sm:grid-flow-col sm:grid-cols-none sm:auto-cols-max ${['grid-cols-1', 'grid-cols-2', 'grid-cols-3'][buttonCount - 1]} ${field ? '' : 'sm:justify-start'}`}
            data-share-link-actions
          >
            {field ? null : (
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
      {details || (resetButton && !title) ? (
        <div className={details && resetButton && !title ? 'grid grid-cols-[minmax(0,1fr)_auto] items-baseline gap-3' : 'grid'} data-share-link-foot>
          {details}
          {title ? null : resetButton}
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
