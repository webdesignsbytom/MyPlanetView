import React, { useEffect, useId, useRef, useState } from 'react';
import { FaEllipsisH, FaEnvelope, FaFacebook, FaFacebookMessenger, FaRegCopy, FaSms, FaTelegramPlane, FaWhatsapp } from 'react-icons/fa';
// Components
import Button from '@/components/common/Button';
import SvgIcon from '@/components/common/SvgIcon';
import TextAreaInput from '@/components/ui/TextAreaInput';
import { INPUT_SURFACE_CLASS } from '@/components/ui/TextInput';
// Hooks
import useMediaQuery from '@/hooks/useMediaQuery';
// Utils
import { openAddress, targetsFor, withLink } from '@/utils/sharing/shareTargets';
import { trackShare } from '@/utils/analytics/siteActions';
import { X_ICON } from '@/utils/data/svgIcons';

// A message is kept to a text's length
const WORDS_MAX = 500;
// How long a copy button says "Copied"
const COPIED_MS = 2500;
// X's mark is in the site's own icons (react-icons' fa6 set is one very large file)
function XIcon(props) {
  return <SvgIcon icon={X_ICON} {...props} />;
}
const ICONS = {
  whatsapp: FaWhatsapp,
  telegram: FaTelegramPlane,
  messenger: FaFacebookMessenger,
  text: FaSms,
  email: FaEnvelope,
  facebook: FaFacebook,
  x: XIcon,
  sheet: FaEllipsisH,
};
const COPY_FAILED = 'It couldn’t be copied here: select it and copy it yourself.';
const COPIED_NOTES = { link: 'The link is copied.', message: 'The message and link are copied.' };

/**
 * Sending a link (docs/FEATURE-PLAN.md "Sharing links"; 29 Nov 2026, the user's wish): the
 * message, ready-made and changeable, with "Copy message" on its label's row; the link that goes
 * after it, in a field with "Copy link"; then a round icon button per way to send, its name under
 * it (utils/sharing/shareTargets.js: chat apps, a text, email from the sender's own email app,
 * social sites), "More" for the phone's own share sheet where the browser has one (Instagram,
 * Snapchat, Signal and the rest are only there). 14 Dec 2026, the user's report ("these share
 * buttons are terrible"): they were big pills, an icon over a bold name, four to a row. In the
 * share dialog (ShareCardDialog `link`). `url`, `message`, `subject` (an email's subject, the
 * share sheet's title), `contentType` (the analytics word). Each button is named for its app;
 * nothing of the sites loads until one is pressed. A copy button says "Copied" for a moment, and
 * screen readers hear what was copied.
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
        <div className='grid grid-cols-[minmax(0,1fr)_auto] items-end gap-2'>
          <label htmlFor={wordsId} className='text-sm font-medium'>
            Your message
          </label>
          <Button quiet small onClick={() => copy('message')}>
            <FaRegCopy aria-hidden='true' className='self-center' />
            <span>{copied === 'message' ? 'Copied' : 'Copy message'}</span>
          </Button>
        </div>
        <TextAreaInput id={wordsId} value={words} onChange={(e) => setWords(e.target.value)} rows={3} maxLength={WORDS_MAX} />
      </div>
      <div className='grid gap-2'>
        <label htmlFor={linkId} className='text-sm font-medium'>
          The link goes after it
        </label>
        <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2'>
          <input id={linkId} readOnly value={url} onFocus={(e) => e.target.select()} className={`${INPUT_SURFACE_CLASS} truncate text-sm`} />
          <Button quiet small onClick={() => copy('link')}>
            <FaRegCopy aria-hidden='true' className='self-center' />
            <span>{copied === 'link' ? 'Copied' : 'Copy link'}</span>
          </Button>
        </div>
      </div>
      <div className='grid gap-3'>
        <p id={waysId} className='text-sm font-medium'>
          Send it with
        </p>
        <ul className='grid grid-cols-[repeat(auto-fit,minmax(4.5rem,1fr))] gap-x-1 gap-y-3' aria-labelledby={waysId}>
          {choices.map(({ id, name, press }) => {
            const Icon = ICONS[id];
            return (
              <li key={id} className='grid'>
                <button type='button' onClick={press} data-send-via={id} className='group grid cursor-pointer justify-items-center gap-1.5 rounded-lg px-1 py-1.5'>
                  <span className='grid size-12 place-items-center rounded-full border border-poster-brown text-xl text-colour6 transition group-hover:border-colour6 group-hover:bg-colour6/10 group-active:scale-95'>
                    <Icon aria-hidden='true' />
                  </span>
                  <span className='text-center text-xs leading-tight'>{name}</span>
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
