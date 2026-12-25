import { describe, expect, it } from 'vitest';

import * as server from '../../../../../server/src/utils/plural.js';
import { plural, pluralCount, pluralWord } from '@/utils/functions/plural';

describe('plural helpers', () => {
  it('picks the word for a count', () => {
    expect(pluralWord(1, 'photo')).toBe('photo');
    expect(pluralWord(0, 'photo')).toBe('photos');
    expect(pluralWord(2, 'country', 'countries')).toBe('countries');
    expect(pluralWord(1, 'is', 'are')).toBe('is');
    expect(pluralWord(3, 'is', 'are')).toBe('are');
  });

  it('writes the count and its word', () => {
    expect(plural(1, 'trip')).toBe('1 trip');
    expect(plural(12, 'person', 'people')).toBe('12 people');
    expect(plural(1234, 'photo')).toBe('1234 photos');
  });

  it('writes a big count with commas', () => {
    expect(pluralCount(1234, 'photo')).toBe('1,234 photos');
    expect(pluralCount(1, 'person', 'people')).toBe('1 person');
    expect(pluralCount(undefined, 'view')).toBe('0 views');
    expect(pluralCount('7', 'click')).toBe('7 clicks');
  });

  it('matches the server’s copy', () => {
    for (const n of [0, 1, 2, 1234]) {
      expect(server.pluralWord(n, 'map')).toBe(pluralWord(n, 'map'));
      expect(server.plural(n, 'country', 'countries')).toBe(plural(n, 'country', 'countries'));
      expect(server.pluralCount(n, 'photo')).toBe(pluralCount(n, 'photo'));
    }
  });
});
