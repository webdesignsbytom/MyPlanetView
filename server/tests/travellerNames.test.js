// An account's name as a traveller's first and last names (utils/travellerNames.js; 2 Jan 2027, the
// browser test run's finding 5).
import { describe, expect, it } from 'vitest';
import { splitFullName } from '../src/utils/travellerNames.js';

describe('splitFullName', () => {
  it('one word is a first name only', () => {
    expect(splitFullName('Riley')).toEqual({ firstName: 'Riley', lastName: '' });
  });

  it('two words: a first and a last name', () => {
    expect(splitFullName('Riley Morgan')).toEqual({ firstName: 'Riley', lastName: 'Morgan' });
  });

  it('three words: the first, then the rest as the last name', () => {
    expect(splitFullName('Riley Anne Morgan')).toEqual({ firstName: 'Riley', lastName: 'Anne Morgan' });
  });

  it('drops spaces round and between the words', () => {
    expect(splitFullName('  Riley \t Anne   Morgan  ')).toEqual({ firstName: 'Riley', lastName: 'Anne Morgan' });
  });

  it('nothing to split gives two empty names', () => {
    for (const value of ['', '   ', null, undefined, 42]) expect(splitFullName(value)).toEqual({ firstName: '', lastName: '' });
  });
});
