// The ways to send a link from the share dialog (docs/FEATURE-PLAN.md "Sharing links: one share
// dialog and link previews"; 29 Nov 2026, the user's wish: "a share modal where you pick how you
// want to share. a bunch of social medias or email or text or chat apps"). Each builds an address
// from the words and the link, opened only when its button is pressed, so nothing loads from these
// sites before then. Email opens the sender's own email app: we never send it for them (the user,
// 29 Nov 2026). The dialog draws them as buttons, not links: the social-sharing blocklists hide
// links by their address (a[href^="https://wa.me/"] and the like), which would leave gaps.

const enc = encodeURIComponent;
const clean = (words) => String(words || '').trim();

/** The words with the link after them, as one message: "Have a look… https://…". */
export const withLink = (words, url) => [clean(words), url].filter(Boolean).join(' ');

/**
 * Every way to send, in the order shown. `touchOnly`: an app a computer has no handler for
 * (texts, Messenger's app link), shown only on touch screens. `href({ words, url, subject })`.
 */
export const SHARE_TARGETS = [
  { id: 'whatsapp', name: 'WhatsApp', href: ({ words, url }) => `https://wa.me/?text=${enc(withLink(words, url))}` },
  {
    id: 'telegram',
    name: 'Telegram',
    href: ({ words, url }) => `https://t.me/share/url?url=${enc(url)}${clean(words) ? `&text=${enc(clean(words))}` : ''}`,
  },
  { id: 'messenger', name: 'Messenger', touchOnly: true, href: ({ url }) => `fb-messenger://share/?link=${enc(url)}` },
  // `sms:?&body=` is the form both iPhones and Android phones read
  { id: 'text', name: 'Text message', touchOnly: true, href: ({ words, url }) => `sms:?&body=${enc(withLink(words, url))}` },
  {
    id: 'email',
    name: 'Email',
    href: ({ words, url, subject }) =>
      `mailto:?${clean(subject) ? `subject=${enc(clean(subject))}&` : ''}body=${enc([clean(words), url].filter(Boolean).join('\n\n'))}`,
  },
  // Facebook takes the link alone: it never takes ready-made words
  { id: 'facebook', name: 'Facebook', href: ({ url }) => `https://www.facebook.com/sharer/sharer.php?u=${enc(url)}` },
  { id: 'x', name: 'X', href: ({ words, url }) => `https://x.com/intent/post?${clean(words) ? `text=${enc(clean(words))}&` : ''}url=${enc(url)}` },
];

/** The ways to offer on this screen: the touch-only ones on touch screens alone. */
export const targetsFor = ({ touch = false } = {}) => SHARE_TARGETS.filter((target) => touch || !target.touchOnly);

/** A website opens in a new tab; an app's address (email, texts, Messenger) opens where it is. */
export const opensInTab = (href) => href.startsWith('https://');

/** Open a way to send's address, as `opensInTab` says. */
export function openAddress(href) {
  if (opensInTab(href)) window.open(href, '_blank', 'noopener,noreferrer');
  else window.location.assign(href);
}
