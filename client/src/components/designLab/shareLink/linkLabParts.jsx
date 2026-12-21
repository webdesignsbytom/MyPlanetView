import React, { useEffect, useRef, useState } from 'react';
// Icons
import { FaCommentDots, FaEllipsisH, FaFacebookMessenger, FaTelegramPlane } from 'react-icons/fa';
// Components
import SvgIcon from '@/components/common/SvgIcon';
// Hooks
import useMediaQuery from '@/hooks/useMediaQuery';
// Utils
import { mapShare } from '@/utils/sharing/shareLinks';
import { openAddress, targetsFor, withLink } from '@/utils/sharing/shareTargets';
import { ENVELOPE_ICON, FACEBOOK_ICON, X_ICON } from '@/utils/data/svgIcons';
import { WHATSAPP_ICON } from '@/utils/sharing/sendMarks';

// The link every "Share the link" sample sends (the design lab, 21 Dec 2026, the user's wish: "not
// a fan of this share section as well .. can we also copy it to the dev page and do a few
// redesigns"): a map's share link, with the words the map's dialog gives it. Pressing a way opens
// that app or site with them, as the real dialog does; nothing else is sent or saved.
export const SAMPLE_MAP_NAME = 'Maya’s world';
export const sampleLink = () => {
  const url = `${typeof window === 'undefined' ? '' : window.location.origin}/shared/7MJC-8VH4-WM46`;
  const { message, subject, contentType } = mapShare({ link: url, kind: 'map', name: SAMPLE_MAP_NAME });
  return { url, message, subject, contentType };
};

// Each way's mark, as ShareLinkChoices draws it
const svgIcon = (icon) =>
  function LabSvgIcon(props) {
    return <SvgIcon icon={icon} {...props} />;
  };
export const WAY_ICONS = {
  whatsapp: svgIcon(WHATSAPP_ICON),
  telegram: FaTelegramPlane,
  messenger: FaFacebookMessenger,
  text: FaCommentDots,
  email: svgIcon(ENVELOPE_ICON),
  facebook: svgIcon(FACEBOOK_ICON),
  x: svgIcon(X_ICON),
  sheet: FaEllipsisH,
};

// What each way does, said in a few words (the list design's line under each name)
export const WAY_LINES = {
  whatsapp: 'Opens WhatsApp',
  telegram: 'Opens Telegram',
  messenger: 'Opens Messenger',
  text: 'Opens your messages',
  email: 'Opens your email app',
  facebook: 'Posts it on Facebook',
  x: 'Posts it on X',
  sheet: 'Your phone’s own list',
};

const COPIED_MS = 2500;

/**
 * Sending a link, as ShareLinkChoices does it: the words to change (`words`), copying the link or
 * the message with it (`copy('link' | 'message')`, `copied` which one for a moment), and the ways
 * to send on this screen (`ways`: `{ id, name, press }`, "More" where the browser has a share sheet).
 */
export function useLinkSending({ url, message = '', subject = '' }) {
  const [words, setWords] = useState(message);
  const [copied, setCopied] = useState(null);
  const timer = useRef(null);
  useEffect(() => () => clearTimeout(timer.current), []);
  const touch = useMediaQuery('(pointer: coarse)');
  const canUseSheet = typeof navigator !== 'undefined' && typeof navigator.share === 'function';

  const copy = async (what) => {
    clearTimeout(timer.current);
    try {
      await navigator.clipboard.writeText(what === 'link' ? url : withLink(words, url));
      setCopied(what);
      timer.current = setTimeout(() => setCopied(null), COPIED_MS);
    } catch {
      setCopied(null);
    }
  };
  const ways = targetsFor({ touch }).map((target) => ({
    id: target.id,
    name: target.name,
    press: () => openAddress(target.href({ words, url, subject })),
  }));
  if (canUseSheet) {
    ways.push({
      id: 'sheet',
      name: 'More',
      press: () => navigator.share({ title: subject || undefined, text: words.trim() || undefined, url }).catch(() => {}),
    });
  }
  return { words, setWords, copied, copy, ways };
}
