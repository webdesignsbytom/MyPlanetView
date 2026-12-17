// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { BEARERS_NAMED_MAX, bearerNames, bearerRequest, bearerRequestLines, bookSerial } from '@/utils/passport/bearerRequest';

// The bearer's request on the passport's empty right-hand page (17 Dec 2026, the user's pick)
describe('bearerNames', () => {
  it('names a lone traveller in full, or by their first name when that’s all there is', () => {
    expect(bearerNames([{ name: 'Maya', lastName: 'Lindqvist' }])).toBe('Maya Lindqvist');
    expect(bearerNames([{ name: ' Sam ', lastName: '' }])).toBe('Sam');
  });

  it('names two to four travellers by their first names', () => {
    expect(bearerNames([{ name: 'Charlie', lastName: 'Reid' }, { name: 'Alex' }])).toBe('Charlie and Alex');
    expect(bearerNames([{ name: 'Alex' }, { name: 'Charlie' }, { name: 'Nora' }])).toBe('Alex, Charlie and Nora');
    const four = ['Jo', 'Mia', 'Leo', 'Ann'].map((name) => ({ name }));
    expect(four).toHaveLength(BEARERS_NAMED_MAX);
    expect(bearerNames(four)).toBe('Jo, Mia, Leo and Ann');
  });

  it('names nobody for a big family, or a map with no one on it yet', () => {
    const five = ['Jo', 'Mia', 'Leo', 'Ann', 'Kit'].map((name) => ({ name }));
    expect(bearerNames(five)).toBe('everyone named in this passport');
    expect(bearerNames([])).toBe('everyone named in this passport');
    expect(bearerNames()).toBe('everyone named in this passport');
    // A traveller with no name at all isn't counted
    expect(bearerNames([{ name: '' }, { name: 'Maya', lastName: 'Lindqvist' }])).toBe('Maya Lindqvist');
  });
});

describe('bearerRequest', () => {
  it('is the site’s own request, in our own words, never a government’s', () => {
    const words = bearerRequest([{ name: 'Maya', lastName: 'Lindqvist' }]);
    expect(words).toBe(
      'My Planet View requests all those whom it may concern to let Maya Lindqvist wander freely, take far too many photos and come home with stories.',
    );
    expect(words).not.toMatch(/Majesty|Secretary of State|let or hindrance/);
  });

  it('is set line by line, the names alone the part written in by hand', () => {
    const lines = bearerRequestLines([{ name: 'Alex' }, { name: 'Nora' }]);
    expect(lines.map((line) => line.before)).toEqual([
      'My Planet View',
      'requests all those',
      'whom it may concern',
      'to let ',
      'wander freely,',
      'take far too many photos',
      'and come home with stories.',
    ]);
    expect(lines.filter((line) => line.names).map((line) => line.names)).toEqual(['Alex and Nora']);
  });
});

describe('bookSerial', () => {
  it('is nine digits, the same for a map every time, another for another map', () => {
    expect(bookSerial('map-1')).toMatch(/^\d{9}$/);
    expect(bookSerial('map-1')).toBe(bookSerial('map-1'));
    expect(bookSerial('map-2')).not.toBe(bookSerial('map-1'));
  });
});
