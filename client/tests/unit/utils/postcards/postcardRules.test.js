// Postcards: the client's copy of the server's rules (utils/postcards/postcardRules.js), and the
// words the maker and the page use
import { describe, expect, it } from 'vitest';
import {
  FREE_PHOTO_GROUPS,
  PAID_POSTCARD_KINDS,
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
  POSTCARD_MESSAGE_FONTS,
  POSTCARD_MESSAGE_FONT_CHOICES,
  POSTCARD_PICTURE_MAX_BYTES,
  POSTCARD_PHOTO_TABS,
  POSTCARD_PICTURE_TYPES,
  POSTCARD_STYLES,
  POSTCARD_STYLE_CHOICES,
  isFreePhotoGroup,
  messageFrom,
  postcardLink,
  postcardTitle,
  sentOnWords,
  shownKind,
} from '@/utils/postcards/postcardRules';
import * as server from '../../../../../server/src/utils/postcards.js';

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
    expect([...POSTCARD_PICTURE_TYPES]).toEqual([...server.POSTCARD_PICTURE_TYPES]);
    expect(POSTCARD_PICTURE_MAX_BYTES).toBe(server.POSTCARD_PICTURE_MAX_BYTES);
    expect([...FREE_PHOTO_GROUPS]).toEqual([...server.FREE_PHOTO_GROUPS]);
  });

  it('decides plans, landmarks, messages and kinds alike', () => {
    for (const message of ['Hi\r\n\r\n\r\nthere  \nGran', '<b>Bold</b>', '', '   ', undefined, 7, 'x'.repeat(401)]) {
      expect(messageFrom(message)).toBe(server.messageFrom(message));
    }
    for (const sides of [{ kind: 'LANDMARK', landmark: null, hasPicture: false }, { kind: 'PHOTO', landmark: null, hasPicture: true }, { kind: 'PHOTO', hasPicture: false }]) {
      expect(shownKind(sides)).toBe(server.shownKind(sides));
    }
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
