import React, { useEffect, useId, useRef, useState } from 'react';
import { FaCommentDots, FaEllipsisH, FaFacebookMessenger, FaTelegramPlane } from 'react-icons/fa';
import { FiLink } from 'react-icons/fi';
// Components
import CopyFieldButton from '@/components/common/CopyFieldButton';
import SvgIcon from '@/components/common/SvgIcon';
import TextAreaInput from '@/components/ui/TextAreaInput';
import TextInput from '@/components/ui/TextInput';
// Hooks
import useMediaQuery from '@/hooks/useMediaQuery';
// Utils
import { openAddress, targetsFor, withLink } from '@/utils/sharing/shareTargets';
import { trackShare } from '@/utils/analytics/siteActions';
import { ENVELOPE_ICON, FACEBOOK_ICON, X_ICON } from '@/utils/data/svgIcons';
import { WHATSAPP_ICON } from '@/utils/sharing/sendMarks';
// Styles
import '@/styles/stubTicket.css';

// A message is kept to a text's length
const WORDS_MAX = 500;
// How long a copy icon shows its tick
const COPIED_MS = 2500;
// Each way's mark, solid and bold so it reads at a glance (21 Dec 2026, the user's wish: "thick
// icons so we can see them clearly"): X's, Facebook's and the envelope from the site's own icons
// (react-icons' fa6 set is one very large file), WhatsApp's solid one (utils/sharing/sendMarks.js)
const svgIcon = (icon) =>
  function ShareSvgIcon(props) {
    return <SvgIcon icon={icon} {...props} />;
  };
const ICONS = {
  whatsapp: svgIcon(WHATSAPP_ICON),
  telegram: FaTelegramPlane,
  messenger: FaFacebookMessenger,
  text: FaCommentDots,
  email: svgIcon(ENVELOPE_ICON),
  facebook: svgIcon(FACEBOOK_ICON),
  x: svgIcon(X_ICON),
  sheet: FaEllipsisH,
};
const COPY_FAILED = 'It couldn’t be copied here: select it and copy it yourself.';
const COPIED_NOTES = { link: 'The link is copied.', message: 'The message and link are copied.' };
// Small spaced capitals in gold, a ticket's printed labels
const LABEL = 'text-2xs font-bold uppercase tracking-xl text-atlas-gold';
// The perforation's punched ends, showing the dialog's own colour
const NOTCH = 'stub-ticket-notch absolute -top-2.5 z-10 size-5 rounded-full';

/**
 * Laid out as the design lab's boarding pass with stamps since 21 Dec 2026 (the user's pick, "i like
 * option 3", "let use that now"; the gold circles with the marks alone before it, below): one
 * ticket, "Boarding pass · Your message" and a barcode over the words, then the link, each in its
 * field with its copy icon; then behind a dashed perforation punched at both ends, "Send it with"
 * over the ways as the site's gold rubber stamps, tilted one way then the other, each its mark in a
 * double gold ring with its name under it in small capitals, as many to a row as fit.
 *
 * Sending a link (docs/FEATURE-PLAN.md "Sharing links"; 29 Nov 2026, the user's wish): the
 * message, ready-made and changeable, then the link that goes after it, each field with a copy
 * icon inside it at its right (21 Dec 2026, the user's wish: "replace the copy buttons with the copy
 * icon inside the inputs"; the message's copies the message with the link), then "Send it with"
 * under a gold rule: a button per way to send (utils/sharing/shareTargets.js: chat apps, a text,
 * email from the sender's own email app, social sites), "More" for the phone's own share sheet where
 * the browser has one (Instagram, Snapchat, Signal and the rest are only there). Each was its mark
 * alone, solid and bold, in navy on a gold circle, four to a row on a phone, until the boarding pass
 * above (the same day, the
 * user's wishes: the outlined circles with names under them "need way better styling", then, of
 * buttons with a name beside the icon, "dont have the text just have the icons in a yellow circle
 * and thick icons"). In the share dialog
 * (ShareCardDialog `link`). `url`, `message`, `subject` (an email's subject, the share sheet's
 * title), `contentType` (the analytics word). Each button is named for its app; nothing of the sites
 * loads until one is pressed. A copy icon shows a tick for a moment, and screen readers hear what
 * was copied.
 */
function ShareLinkChoices({ url, message = '', subject = '', contentType = 'link' }) {
  const uid = useId();
  const wordsId = `${uid}-words`;
  const linkId = `${uid}-link`;
  const waysId = `${uid}-ways`;
  const [words, setWords] = useState(message);
  const [note, setNote] = useState({ text: '', shown: false });
  const [copied, setCopied] = useState(null);
  const timer = useRef(null);
  useEffect(() => () => clearTimeout(timer.current), []);
  const touch = useMediaQuery('(pointer: coarse)');
  const canUseSheet = typeof navigator !== 'undefined' && typeof navigator.share === 'function';

  const send = (target) => {
    openAddress(target.href({ words, url, subject }));
    trackShare({ method: target.id, contentType });
  };
  const openSheet = async () => {
    try {
      await navigator.share({ title: subject || undefined, text: words.trim() || undefined, url });
      trackShare({ method: 'sheet', contentType });
    } catch {
      // The share sheet closed: nothing to say
    }
  };
  const copy = async (what) => {
    clearTimeout(timer.current);
    try {
      await navigator.clipboard.writeText(what === 'link' ? url : withLink(words, url));
      setCopied(what);
      setNote({ text: COPIED_NOTES[what], shown: false });
      trackShare({ method: 'copy', contentType });
      timer.current = setTimeout(() => setCopied(null), COPIED_MS);
    } catch {
      setCopied(null);
      setNote({ text: COPY_FAILED, shown: true });
    }
  };

  const choices = targetsFor({ touch }).map((target) => ({ id: target.id, name: target.name, press: () => send(target) }));
  if (canUseSheet) choices.push({ id: 'sheet', name: 'More', press: openSheet });

  return (
    <div className='grid gap-3' data-send-choices>
      <div className='stub-ticket relative grid overflow-hidden' data-send-pass=''>
        <div className='grid gap-3 p-5'>
          <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3'>
            {/* The field is named "Your message" alone: "Boarding pass" is the ticket's print, from
                sm (on a phone the two wrapped onto a second line) */}
            <p className={LABEL}>
              <span aria-hidden='true' className='hidden sm:inline'>
                Boarding pass ·{' '}
              </span>
              <label htmlFor={wordsId}>Your message</label>
            </p>
            <span aria-hidden='true' className='atlas-barcode hidden h-5 w-16 sm:block' />
          </div>
          <span className='relative grid' data-copy-field='message'>
            <TextAreaInput
              id={wordsId}
              value={words}
              onChange={(e) => setWords(e.target.value)}
              rows={3}
              maxLength={WORDS_MAX}
              className='pr-12!'
            />
            <CopyFieldButton place='top' copied={copied === 'message'} onCopy={() => copy('message')} label='Copy the message and link' />
          </span>
          <div className='grid gap-1.5'>
            <label htmlFor={linkId} className={LABEL}>
              The link goes after it
            </label>
            <span className='relative grid' data-copy-field='link'>
              <FiLink aria-hidden='true' className='pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-lg text-atlas-gold' />
              <TextInput id={linkId} readOnly value={url} onFocus={(e) => e.target.select()} className='truncate pr-12! pl-10! text-sm' />
              <CopyFieldButton copied={copied === 'link'} onCopy={() => copy('link')} label='Copy link' />
            </span>
          </div>
        </div>
        {/* The stub, behind a dashed perforation punched at both ends */}
        <div className='relative grid gap-3 border-t-2 border-dashed border-atlas-gold-muted p-5' data-send-rule=''>
          <span aria-hidden='true' className={`${NOTCH} -left-2.5`} />
          <span aria-hidden='true' className={`${NOTCH} -right-2.5`} />
          <p id={waysId} className={LABEL}>
            Send it with
          </p>
          {/* As many stamps to a row as fit, each at least 4.5rem wide: every way on one row on a computer */}
          <ul className='grid grid-cols-[repeat(auto-fit,minmax(4.5rem,1fr))] gap-x-2 gap-y-4' aria-labelledby={waysId}>
            {choices.map(({ id, name, press }, i) => {
              const Icon = ICONS[id];
              return (
                <li key={id} className='grid'>
                  <button type='button' onClick={press} title={name} data-send-via={id} className='group grid cursor-pointer justify-items-center gap-1.5'>
                    <span
                      aria-hidden='true'
                      data-send-stamp=''
                      className={`grid size-14 place-items-center rounded-full border-4 border-double border-atlas-gold text-2xl text-atlas-gold transition group-hover:rotate-0 group-hover:bg-atlas-gold/15 group-active:scale-95 ${
                        i % 2 ? 'rotate-6' : '-rotate-6'
                      }`}
                    >
                      <Icon />
                    </span>
                    <span className='text-center text-2xs font-bold uppercase leading-tight tracking-wider text-atlas-cream'>{name}</span>
                  </button>
                </li>
              );
            })}
          </ul>
        </div>
      </div>
      <p className={note.shown ? 'text-sm' : 'sr-only'} aria-live='polite'>
        {note.text}
      </p>
    </div>
  );
}

export default ShareLinkChoices;
