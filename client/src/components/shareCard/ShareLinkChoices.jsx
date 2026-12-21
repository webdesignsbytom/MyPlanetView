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
const LABEL = 'text-sm font-semibold';
// Each way to send: its mark alone in navy on a gold circle (the user's wish: no button round it,
// no name beside it), brighter gold under the pointer; its name for screen readers and as a tooltip
const WAY_BUTTON =
  'grid size-14 cursor-pointer place-items-center rounded-full bg-(--atlas-gold) text-[1.625rem] text-(--atlas-deep) shadow-[0_2px_6px_var(--atlas-shadow)] transition hover:bg-(--atlas-gold-bright) active:scale-95'

/**
 * Sending a link (docs/FEATURE-PLAN.md "Sharing links"; 29 Nov 2026, the user's wish): the
 * message, ready-made and changeable, then the link that goes after it, each field with a copy
 * icon inside it at its right (21 Dec 2026, the user's wish: "replace the copy buttons with the copy
 * icon inside the inputs"; the message's copies the message with the link), then "Send it with"
 * under a gold rule: a button per way to send (utils/sharing/shareTargets.js: chat apps, a text,
 * email from the sender's own email app, social sites), "More" for the phone's own share sheet where
 * the browser has one (Instagram, Snapchat, Signal and the rest are only there). Each is its mark
 * alone, solid and bold, in navy on a gold circle, four to a row on a phone (the same day, the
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
    <div className='grid gap-5' data-send-choices>
      <div className='grid gap-2'>
        <label htmlFor={wordsId} className={LABEL}>
          Your message
        </label>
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
      </div>
      <div className='grid gap-2'>
        <label htmlFor={linkId} className={LABEL}>
          The link goes after it
        </label>
        <span className='relative grid' data-copy-field='link'>
          <FiLink aria-hidden='true' className='pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-lg text-atlas-gold' />
          <TextInput id={linkId} readOnly value={url} onFocus={(e) => e.target.select()} className='truncate pr-12! pl-10! text-sm' />
          <CopyFieldButton copied={copied === 'link'} onCopy={() => copy('link')} label='Copy link' />
        </span>
      </div>
      <div className='grid gap-3'>
        <span aria-hidden='true' className='atlas-rule h-px' data-send-rule='' />
        <p id={waysId} className={LABEL}>
          Send it with
        </p>
        {/* As many 3.5rem circles to a row as fit, spread from edge to edge: four on a phone */}
        <ul className='grid grid-cols-[repeat(auto-fill,3.5rem)] justify-between gap-x-4 gap-y-4' aria-labelledby={waysId}>
          {choices.map(({ id, name, press }) => {
            const Icon = ICONS[id];
            return (
              <li key={id} className='grid'>
                <button type='button' onClick={press} aria-label={name} title={name} data-send-via={id} className={WAY_BUTTON}>
                  <Icon aria-hidden='true' />
                </button>
              </li>
            );
          })}
        </ul>
      </div>
      <p className={note.shown ? 'text-sm' : 'sr-only'} aria-live='polite'>
        {note.text}
      </p>
    </div>
  );
}

export default ShareLinkChoices;
