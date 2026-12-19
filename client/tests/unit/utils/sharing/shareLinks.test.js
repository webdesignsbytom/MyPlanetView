// @vitest-environment node
import { describe, expect, it } from 'vitest';
import {
  challengeShare,
  firstName,
  giftShare,
  guessScoreShare,
  guessShare,
  mapShare,
  postcardShare,
  referralShare,
  showShare,
  vsShare,
} from '@/utils/sharing/shareLinks';

const LINK = 'https://myplanetview.me/x';
// The analytics word is a plain word, never an id, a name or a code (utils/analytics/initGA.js)
const PLAIN_WORD = /^[a-z]+$/;

describe('firstName', () => {
  it('takes a display name’s first word', () => {
    expect(firstName('Charlie Reid')).toBe('Charlie');
    expect(firstName('  Sam  ')).toBe('Sam');
    expect(firstName('')).toBe('');
    expect(firstName(null)).toBe('');
  });
});

describe('the words each link goes out with', () => {
  it('a challenge names its sender, never “him” or “her” (the user’s wording, 29 Nov 2026)', () => {
    const share = challengeShare({ link: LINK, title: 'Most new countries this year', sender: 'Tom' });
    expect(share.message).toBe('Tom challenges you to Most new countries this year. Try and beat Tom on My Planet View:');
    expect(share.subject).toBe('Tom challenges you: Most new countries this year');
    expect(share.label).toBe('Join link');
    expect(share.message).not.toMatch(/\b(him|her)\b/);
    // No name to give
    expect(challengeShare({ link: LINK, title: 'Race' }).message).toBe('You’re challenged to Race. Join the race on My Planet View:');
  });

  it('Vs mode, a map and a trip', () => {
    expect(vsShare({ link: LINK, title: 'Who has travelled most?', sender: 'Tom' }).message).toBe(
      'Tom wants to compare travels with you on My Planet View. Who’s been further?',
    );
    expect(vsShare({ link: LINK, title: 'X' }).message).toBe('Compare travels with me on My Planet View. Who’s been further?');
    expect(mapShare({ link: LINK, name: 'Sam & Alex’s travels' })).toMatchObject({
      label: 'Share link',
      message: 'Have a look at my travel map on My Planet View:',
      subject: 'Sam & Alex’s travels',
      contentType: 'map',
    });
    expect(mapShare({ link: LINK, kind: 'trip', name: 'Japan in spring' })).toMatchObject({
      message: 'Have a look at our trip, Japan in spring, on My Planet View:',
      contentType: 'trip',
    });
  });

  it('a slideshow and a postcard keep their old names and notes, and open in a new tab', () => {
    expect(showShare({ link: LINK, title: 'Paris and Rome' })).toMatchObject({
      label: 'Link to Paris and Rome',
      name: 'Paris and Rome',
      message: 'Watch my slideshow “Paris and Rome” on My Planet View:',
      copiedNote: 'Copied: paste it to whoever you like.',
      openable: true,
    });
    // Shared from its end card, where it may be someone else's
    expect(showShare({ link: LINK, title: 'Paris and Rome', own: false }).message).toBe('Watch the slideshow “Paris and Rome” on My Planet View:');
    expect(postcardShare({ link: LINK, name: 'your postcard to Gran', place: 'France' })).toMatchObject({
      label: 'Link to your postcard to Gran',
      message: 'I’ve sent you a postcard from France. Turn it over on My Planet View:',
      subject: 'A postcard from France',
      fieldProps: { 'data-postcard-link': '' },
    });
    expect(postcardShare({ link: LINK }).subject).toBe('A postcard for you');
  });

  it('a guess game, a score, an invite and a gift', () => {
    expect(guessShare({ link: LINK, title: 'Where in the world?' }).label).toBe('Link to Where in the world?');
    expect(guessScoreShare({ link: LINK, title: 'G', words: 'I scored 900.' })).toEqual({ link: LINK, message: 'I scored 900.', subject: 'G', contentType: 'guess' });
    expect(referralShare({ link: LINK })).toMatchObject({ label: 'Your invite link', subject: 'A free month of My Planet View' });
    const gift = giftShare({ link: LINK, gift: { code: 'AAAA-BBBB-CCCC', months: 12, planName: 'First Class' } });
    expect(gift).toMatchObject({ name: 'the gift AAAA-BBBB-CCCC', field: false });
    expect(gift.message).toBe('A gift for you on My Planet View: A year of First Class. Open it here:');
  });

  it('every one tells analytics a plain word, and carries its link', () => {
    const shares = [
      mapShare({ link: LINK }),
      challengeShare({ link: LINK, title: 'T' }),
      vsShare({ link: LINK, title: 'T' }),
      showShare({ link: LINK, title: 'T' }),
      postcardShare({ link: LINK }),
      guessShare({ link: LINK, title: 'T' }),
      guessScoreShare({ link: LINK, title: 'T', words: 'w' }),
      referralShare({ link: LINK }),
      giftShare({ link: LINK, gift: { code: 'C', months: 12, planName: 'Business' } }),
    ];
    for (const share of shares) {
      expect(share.link).toBe(LINK);
      expect(share.contentType).toMatch(PLAIN_WORD);
    }
  });
});
