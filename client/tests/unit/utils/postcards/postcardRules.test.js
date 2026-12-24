// Postcards: the client's copy of the server's rules (utils/postcards/postcardRules.js), and the
// words the maker and the page use
import { describe, expect, it } from 'vitest';
import {
  FREE_PHOTO_GROUPS,
  PAID_POSTCARD_KINDS,
  POSTCARDS_PER_PERSON,
  POSTCARD_DEFAULT_FRONT_FONT,
  POSTCARD_DEFAULT_MESSAGE_FONT,
  POSTCARD_DEFAULT_STYLE,
  POSTCARD_FRONT_FONTS,
  POSTCARD_FRONT_PRESETS,
  POSTCARD_FRONT_LINES,
  frontLinesFrom,
  POSTCARD_FRONT_FONT_CHOICES,
  POSTCARD_KINDS,
  POSTCARD_LIMITS,
  POSTCARD_MESSAGES,
  POSTCARD_MESSAGE_FONTS,
  POSTCARD_MESSAGE_FONT_CHOICES,
  POSTCARD_PICTURE_MAX_BYTES,
  POSTCARD_PHOTO_TABS,
  POSTCARD_PICTURE_TYPES,
  POSTCARD_STYLES,
  POSTCARD_STYLE_CHOICES,
  canSendPostcardKind,
  checkPostcardPicture,
  isFreePhotoGroup,
  landmarkFitsPlace,
  messageFrom,
  parsePostcardInput,
  postcardLink,
  postcardTitle,
  sentOnWords,
  shownKind,
} from '@/utils/postcards/postcardRules';
import * as server from '../../../../../server/src/utils/postcards.js';
import { EVENT_MESSAGES } from '../../../../../server/src/utils/responses/responses.js';

// The server's words use a plain apostrophe; the client's a curly one
const plain = (text) => text.replace(/’/g, "'");

describe('the server’s rules, copied', () => {
  it('has the same kinds, styles, limits and caps', () => {
    expect([...POSTCARD_KINDS]).toEqual([...server.POSTCARD_KINDS]);
    expect([...PAID_POSTCARD_KINDS]).toEqual([...server.PAID_POSTCARD_KINDS]);
    expect([...POSTCARD_STYLES]).toEqual([...server.POSTCARD_STYLES]);
    expect(POSTCARD_DEFAULT_STYLE).toBe(server.POSTCARD_DEFAULT_STYLE);
    expect([...POSTCARD_FRONT_FONTS]).toEqual([...server.POSTCARD_FRONT_FONTS]);
    expect([...POSTCARD_MESSAGE_FONTS]).toEqual([...server.POSTCARD_MESSAGE_FONTS]);
    expect(POSTCARD_DEFAULT_FRONT_FONT).toBe(server.POSTCARD_DEFAULT_FRONT_FONT);
    expect(POSTCARD_FRONT_LINES).toBe(server.POSTCARD_FRONT_LINES);
    for (const lines of [undefined, null, [], ['', '', ''], ['Hello from', 'Peru'], ['<b>Hi</b>', '  Peru  ', 'Cusco\nCity'], ['a', 'b', 'c', 'd'], ['x'.repeat(41)], 'text', [5]]) {
      expect(frontLinesFrom(lines)).toEqual(server.frontLinesFrom(lines));
    }
    expect(POSTCARD_DEFAULT_MESSAGE_FONT).toBe(server.POSTCARD_DEFAULT_MESSAGE_FONT);
    expect({ ...POSTCARD_LIMITS }).toEqual({ ...server.POSTCARD_LIMITS });
    expect(POSTCARDS_PER_PERSON).toBe(server.POSTCARDS_PER_PERSON);
    expect([...POSTCARD_PICTURE_TYPES]).toEqual([...server.POSTCARD_PICTURE_TYPES]);
    expect(POSTCARD_PICTURE_MAX_BYTES).toBe(server.POSTCARD_PICTURE_MAX_BYTES);
    expect([...FREE_PHOTO_GROUPS]).toEqual([...server.FREE_PHOTO_GROUPS]);
  });

  it('words its refusals as the server does', () => {
    for (const [key, words] of Object.entries(POSTCARD_MESSAGES)) expect(plain(words), key).toBe(EVENT_MESSAGES[key]);
  });

  it('decides plans, landmarks, messages and kinds alike', () => {
    for (const plan of ['FREE', 'REGULAR', 'PREMIUM', null]) {
      for (const kind of [...POSTCARD_KINDS, 'POSTER']) expect(canSendPostcardKind(plan, kind)).toBe(server.canSendPostcardKind(plan, kind));
    }
    for (const [landmark, place] of [['FR', 'FR'], ['GB', 'XE'], ['ID', 'XB'], ['IT', 'FR'], ['FR', 'XE'], [null, 'FR']]) {
      expect(landmarkFitsPlace(landmark, place)).toBe(server.landmarkFitsPlace(landmark, place));
    }
    for (const message of ['Hi\r\n\r\n\r\nthere  \nGran', '<b>Bold</b>', '', '   ', undefined, 7, 'x'.repeat(401)]) {
      expect(messageFrom(message)).toBe(server.messageFrom(message));
    }
    for (const sides of [{ kind: 'LANDMARK', landmark: null, hasPicture: false }, { kind: 'PHOTO', landmark: null, hasPicture: true }, { kind: 'PHOTO', hasPicture: false }]) {
      expect(shownKind(sides)).toBe(server.shownKind(sides));
    }
  });

  it('parses the same cards (a UUID landmark, as the server’s) and refuses the same ones', () => {
    const landmarkId = '00000000-0000-4000-8000-000000000001';
    const bodies = [
      { kind: 'COUNTRY', countryCode: 'FR', message: 'Hi!', toName: ' Gran\n', fromName: 'Sam' },
      { kind: 'LANDMARK', countryCode: 'FR', landmarkId, message: 'Hi', style: 'night' },
      { kind: 'PHOTO', countryCode: 'FR', pictureKey: 'k', message: 'Hi', style: 'airmail' },
      // The ticket styles (24 Dec 2026)
      { kind: 'COUNTRY', countryCode: 'FR', message: 'Hi', style: 'ticket-navy' },
      { kind: 'COUNTRY', countryCode: 'FR', message: 'Hi', style: 'ticket-admit' },
      { kind: 'COUNTRY', countryCode: 'FR', message: 'Hi', style: 'ticket' },
      { kind: 'PHOTO', countryCode: 'FR', message: 'Hi' },
      { kind: 'POSTER', countryCode: 'FR', message: 'Hi' },
      { kind: 'COUNTRY', countryCode: 'fr', message: 'Hi' },
      { kind: 'COUNTRY', countryCode: 'FR', message: 'Hi', style: 'neon' },
      { kind: 'COUNTRY', countryCode: 'FR', message: 'Hi', frontFont: 'serif', messageFont: 'typed' },
      { kind: 'COUNTRY', countryCode: 'FR', message: 'Hi', frontFont: 'gothic' },
      { kind: 'COUNTRY', countryCode: 'FR', message: 'Hi', frontLines: ['Hello from', 'Peru', ''] },
      { kind: 'COUNTRY', countryCode: 'FR', message: 'Hi', frontLines: ['a', 'b', 'c', 'd'] },
      { kind: 'COUNTRY', countryCode: 'FR', message: 'Hi', messageFont: 'comic' },
      { kind: 'COUNTRY', countryCode: 'FR', message: 'Hi', frontFont: null, messageFont: null },
      { kind: 'COUNTRY', countryCode: 'FR', message: '' },
      { kind: 'COUNTRY', countryCode: 'FR', message: 'x'.repeat(401) },
      { kind: 'COUNTRY', countryCode: 'FR', message: 'Hi', toName: 'x'.repeat(41) },
      { kind: 'LANDMARK', countryCode: 'FR', message: 'Hi' },
      // A country's card with its photo's landmark (a city or the wilderness), or none
      { kind: 'COUNTRY', countryCode: 'FR', landmarkId, message: 'Hi' },
      { kind: 'COUNTRY', countryCode: 'FR', landmarkId: null, message: 'Hi' },
      { kind: 'COUNTRY', countryCode: 'FR', landmarkId: '', message: 'Hi' },
      { kind: 'COUNTRY', countryCode: 'FR', landmarkId: 7, message: 'Hi' },
      null,
    ];
    for (const body of bodies) {
      const mine = parsePostcardInput(body);
      const theirs = server.parsePostcardInput(body);
      expect(mine.ok).toBe(theirs.ok);
      if (theirs.ok) expect(mine.value).toEqual(theirs.value);
      else expect(mine.error).toBe(theirs.error);
    }
  });

  it('checks a picture as the server does', () => {
    for (const picture of [
      { contentType: 'image/jpeg', bytes: 10 },
      { contentType: 'image/gif', bytes: 10 },
      { contentType: 'image/png', bytes: 0 },
      { contentType: 'image/webp', bytes: POSTCARD_PICTURE_MAX_BYTES + 1 },
    ]) {
      expect(checkPostcardPicture(picture)).toBe(server.checkPostcardPicture(picture));
    }
  });
});

describe('the mock’s landmarks', () => {
  it('take any id, as the mock’s are `lm-<slug>`', () => {
    expect(parsePostcardInput({ kind: 'LANDMARK', countryCode: 'FR', landmarkId: 'lm-eiffel-tower', message: 'Hi' }).value.landmarkId).toBe('lm-eiffel-tower');
    expect(parsePostcardInput({ kind: 'COUNTRY', countryCode: 'FR', landmarkId: 'lm-paris-banks-of-the-seine', message: 'Hi' }).value.landmarkId).toBe(
      'lm-paris-banks-of-the-seine',
    );
  });
});

describe('the words', () => {
  it('links a card on this site, and names it by its place or landmark', () => {
    expect(postcardLink('https://myplanetview.me', 'PST2-CRD8-FRNC')).toBe('https://myplanetview.me/postcard/PST2-CRD8-FRNC');
    expect(postcardTitle('France')).toBe('A postcard from France');
    expect(postcardTitle('France', 'Eiffel Tower')).toBe('A postcard from Eiffel Tower');
    expect(postcardTitle(null)).toBe('A postcard from somewhere');
    expect(sentOnWords('2026-11-26T22:30:00.000Z')).toBe('26 November 2026');
  });

  it('offers the front’s photos in four tabs, a city’s and the wilderness’s free, and the seven styles in order', () => {
    expect(POSTCARD_PHOTO_TABS.map((t) => [t.value, t.label, t.free])).toEqual([
      ['c', 'City', true],
      ['w', 'Wilderness', true],
      ['l', 'Landmarks', false],
      ['own', 'Your photo', false],
    ]);
    for (const tab of POSTCARD_PHOTO_TABS) expect(isFreePhotoGroup(tab.value)).toBe(tab.free);
    expect(isFreePhotoGroup(undefined)).toBe(false);
    expect(POSTCARD_STYLE_CHOICES.map((c) => c.value)).toEqual([...POSTCARD_STYLES]);
    expect(POSTCARD_FRONT_PRESETS[0].lines('Peru', 'Machu Picchu')).toEqual(['Greetings from', 'Peru', 'Machu Picchu']);
    expect(POSTCARD_FRONT_FONT_CHOICES.map((c) => c.value)).toEqual([...POSTCARD_FRONT_FONTS]);
    expect(POSTCARD_MESSAGE_FONT_CHOICES.map((c) => c.value)).toEqual([...POSTCARD_MESSAGE_FONTS]);
  });
});
