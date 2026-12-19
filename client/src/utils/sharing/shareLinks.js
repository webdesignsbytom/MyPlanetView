// What each link the site gives you to share goes out with (docs/FEATURE-PLAN.md "Sharing links:
// one share dialog and link previews"; 29 Nov 2026, the user's wish: "Tom challenges you to
// [challenge] try and beat him at [site]"). Each gives ShareLinkBox (or ShareLinkButton) what it
// needs, from a link its caller has made: the field's name (`label`), what the link is to (`name`,
// for the buttons' names), the message the sender can change before sending (the link goes after
// it), the email's subject and the share sheet's title (`subject`), the analytics word
// (`contentType`: a plain word, never an id or a name) and the box's own touches. A sender is named
// by their first name, never "him" or "her": we don't know anyone's pronouns.
import { CompanyName } from '@/utils/constants/constants';
import { giftTitle } from '@/utils/gifts/giftWords';

/** A display name's first word ("Charlie Reid" → "Charlie"), or ''. */
export const firstName = (name) => String(name || '').trim().split(/\s+/)[0] || '';

/** A map's or trip's share link, in its sharing dialog. */
export const mapShare = ({ link, kind = 'map', name = '' }) => ({
  link,
  label: 'Share link',
  message: kind === 'trip' ? `Have a look at our trip${name ? `, ${name},` : ''} on ${CompanyName}:` : `Have a look at my travel map on ${CompanyName}:`,
  subject: name || (kind === 'trip' ? 'Our trip' : 'My travel map'),
  contentType: kind === 'trip' ? 'trip' : 'map',
});

/** A friends challenge's join link. */
export const challengeShare = ({ link, title, sender = '' }) => ({
  link,
  label: 'Join link',
  message: sender
    ? `${sender} challenges you to ${title}. Try and beat ${sender} on ${CompanyName}:`
    : `You’re challenged to ${title}. Join the race on ${CompanyName}:`,
  subject: sender ? `${sender} challenges you: ${title}` : `A challenge for you: ${title}`,
  contentType: 'challenge',
});

/** A Vs mode comparison's join link. */
export const vsShare = ({ link, title, sender = '' }) => ({
  link,
  label: 'Join link',
  message: sender
    ? `${sender} wants to compare travels with you on ${CompanyName}. Who’s been further?`
    : `Compare travels with me on ${CompanyName}. Who’s been further?`,
  subject: title,
  contentType: 'vs',
  copiedNote: 'Copied: send it to the friends you want to compare with.',
});

/**
 * A saved slideshow's link. `own: false` for one shared from its end card, where it may be
 * someone else's (its own page, /show/:code): "the slideshow", never "my".
 */
export const showShare = ({ link, title, own = true }) => ({
  link,
  label: `Link to ${title}`,
  name: title,
  message: `Watch ${own ? 'my' : 'the'} slideshow “${title}” on ${CompanyName}:`,
  subject: title,
  contentType: 'slideshow',
  copiedNote: 'Copied: paste it to whoever you like.',
  openable: true,
});

/** A postcard's link (`name`: "your postcard to Gran"; `place`: where it's from). */
export const postcardShare = ({ link, name = 'your postcard', place = '' }) => ({
  link,
  label: `Link to ${name}`,
  name,
  message: place ? `I’ve sent you a postcard from ${place}. Turn it over on ${CompanyName}:` : `I’ve sent you a postcard on ${CompanyName}:`,
  subject: place ? `A postcard from ${place}` : 'A postcard for you',
  contentType: 'postcard',
  copiedNote: 'Copied: paste it to whoever the card is for.',
  openable: true,
  fieldProps: { 'data-postcard-link': '' },
});

/** A "Guess where I was" game's link, from the map's games. */
export const guessShare = ({ link, title }) => ({
  link,
  label: `Link to ${title}`,
  name: title,
  message: `Can you guess where my photos were taken? Play “${title}” on ${CompanyName}:`,
  subject: title,
  contentType: 'guess',
});

/** A player's score, sent on from the game's page (`words`: shareScoreText's). */
export const guessScoreShare = ({ link, title, words }) => ({ link, message: words, subject: title, contentType: 'guess' });

/** A member's own invite link ("Give a month, get a month"). */
export const referralShare = ({ link }) => ({
  link,
  label: 'Your invite link',
  message: `Your first month free on ${CompanyName}, a map of everywhere you’ve been. Here’s my invite:`,
  subject: `A free month of ${CompanyName}`,
  contentType: 'referral',
  fieldProps: { 'data-invite-link': '' },
});

/** A gift's page, from the gifts you've bought: no field, as the code is shown above it. */
export const giftShare = ({ link, gift }) => ({
  link,
  name: `the gift ${gift.code}`,
  message: `A gift for you on ${CompanyName}: ${giftTitle(gift)}. Open it here:`,
  subject: 'A gift for you',
  contentType: 'gift',
  field: false,
});
