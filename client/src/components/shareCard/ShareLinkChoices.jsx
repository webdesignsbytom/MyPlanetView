import React, { useId, useState } from 'react';
import { FaEllipsisH, FaEnvelope, FaFacebook, FaFacebookMessenger, FaSms, FaTelegramPlane, FaWhatsapp } from 'react-icons/fa';
// Components
import Button from '@/components/common/Button';
import SvgIcon from '@/components/common/SvgIcon';
import FormField from '@/components/ui/FormField';
import TextAreaInput from '@/components/ui/TextAreaInput';
// Hooks
import useMediaQuery from '@/hooks/useMediaQuery';
// Utils
import { openAddress, targetsFor, withLink } from '@/utils/sharing/shareTargets';
import { trackShare } from '@/utils/analytics/siteActions';
import { X_ICON } from '@/utils/data/svgIcons';

// A message is kept to a text's length
const WORDS_MAX = 500;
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

/**
 * Sending a link (docs/FEATURE-PLAN.md "Sharing links"; 29 Nov 2026, the user's wish): the
 * message, ready-made and changeable (the link goes after it), then a button per way to send
 * (utils/sharing/shareTargets.js: chat apps, a text, email from the sender's own email app, social
 * sites), "More" for the phone's own share sheet where the browser has one (Instagram, Snapchat,
 * Signal and the rest are only there), and copying. In the share dialog (ShareCardDialog `link`).
 * `url`, `message`, `subject` (an email's subject, the share sheet's title), `contentType` (the
 * analytics word). Each button is named for its app; nothing of the sites loads until one is pressed.
 */
function ShareLinkChoices({ url, message = '', subject = '', contentType = 'link' }) {
  const wordsId = useId();
  const [words, setWords] = useState(message);
  const [note, setNote] = useState('');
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
  const copy = async (text, done) => {
    try {
      await navigator.clipboard.writeText(text);
      setNote(done);
      trackShare({ method: 'copy', contentType });
    } catch {
      setNote(COPY_FAILED);
    }
  };

  const choices = targetsFor({ touch }).map((target) => ({ id: target.id, name: target.name, press: () => send(target) }));
  if (canUseSheet) choices.push({ id: 'sheet', name: 'More', press: openSheet });

  return (
    <div className='grid gap-4' data-send-choices>
      <div className='grid gap-1'>
        <FormField id={wordsId} label='Your message' align='start' className='grid gap-y-1'>
          <TextAreaInput value={words} onChange={(e) => setWords(e.target.value)} rows={3} maxLength={WORDS_MAX} />
        </FormField>
        <p className='text-xs'>
          The link goes after it: <span className='break-all font-mono'>{url}</span>
        </p>
      </div>
      <ul className='grid grid-cols-3 gap-2 sm:grid-cols-4' aria-label='Send it with'>
        {choices.map(({ id, name, press }) => {
          const Icon = ICONS[id];
          return (
            <li key={id} className='grid'>
              <button
                type='button'
                onClick={press}
                data-send-via={id}
                className='btn-paper gap-1 text-sm leading-tight [--btn-pad-x:0.25rem] [--btn-pad-y:0.625rem]'
              >
                <Icon aria-hidden='true' className='text-2xl' />
                <span>{name}</span>
              </button>
            </li>
          );
        })}
      </ul>
      <div className='grid gap-2 sm:grid-cols-2'>
        <Button quiet onClick={() => copy(url, 'The link is copied.')}>
          Copy link
        </Button>
        <Button quiet onClick={() => copy(withLink(words, url), 'The message and link are copied.')}>
          Copy the message
        </Button>
      </div>
      <p className='text-sm' aria-live='polite'>
        {note}
      </p>
    </div>
  );
}

export default ShareLinkChoices;
