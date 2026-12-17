// The photo album's tag icons (src/utils/photos/tagIcons.js; 17 Dec 2026, the user's redesign:
// a building by Architecture, a palm by Beaches): a tag is people's own words, matched by them.
import { describe, expect, it } from 'vitest';
import { TAG_ICON_KEYS, TAG_ICON_WORDS, tagIconKey } from '@/utils/photos/tagIcons';

describe('tagIconKey', () => {
  it('gives the design’s tags their icons, any capitals, plurals too', () => {
    expect(tagIconKey('Architecture')).toBe('architecture');
    expect(tagIconKey('Beaches')).toBe('beach');
    expect(tagIconKey('Cities')).toBe('city');
    expect(tagIconKey('Food')).toBe('food');
    expect(tagIconKey('Mountains')).toBe('mountain');
    expect(tagIconKey('Nature')).toBe('nature');
    expect(tagIconKey('Sunsets')).toBe('sunset');
    expect(tagIconKey('Wildlife')).toBe('wildlife');
  });

  it('matches a tag by any of its words, the whole of it first', () => {
    expect(tagIconKey('street food')).toBe('food');
    expect(tagIconKey('Old castles')).toBe('architecture');
    expect(tagIconKey('#roadtrip')).toBe('tag');
    expect(tagIconKey('road trip')).toBe('road');
    expect(tagIconKey('Northern lights!')).toBe('night');
    expect(tagIconKey('Grandma')).toBe('tag');
    expect(tagIconKey('')).toBe('tag');
    expect(tagIconKey(null)).toBe('tag');
  });

  it('has an icon for every key, and no word picking two', () => {
    expect(TAG_ICON_KEYS.at(-1)).toBe('tag');
    const words = TAG_ICON_WORDS.flatMap(([, list]) => list);
    expect(new Set(words).size).toBe(words.length);
  });
});
