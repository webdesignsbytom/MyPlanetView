import { describe, expect, it } from 'vitest';
import { PHOTO_TAGS_MAX, PHOTO_TAG_MAX, cleanPhotoTag, parsePhotoTags } from '../src/utils/photoTags.js';

// A photo's tags (15 Dec 2026, the user's wish: "display any image tags and allow people to add new tags")
describe('photo tags', () => {
  it('cleans one tag: one line, single spaces, no markup, a leading # dropped, cut to its length', () => {
    expect(cleanPhotoTag('  sunset  ')).toBe('sunset');
    expect(cleanPhotoTag('#sunset')).toBe('sunset');
    expect(cleanPhotoTag('## boat trip')).toBe('boat trip');
    expect(cleanPhotoTag('long\nweekend\t away')).toBe('long weekend away');
    expect(cleanPhotoTag('<b>beach</b>')).toBe('beach');
    expect(cleanPhotoTag('a‮b')).toBe('a b');
    expect(cleanPhotoTag('x'.repeat(40))).toHaveLength(PHOTO_TAG_MAX);
    // Never half an emoji
    expect(Array.from(cleanPhotoTag('🌅'.repeat(40)))).toHaveLength(PHOTO_TAG_MAX);
    expect(cleanPhotoTag('   ')).toBe('');
    expect(cleanPhotoTag('#')).toBe('');
    expect(cleanPhotoTag(7)).toBe('');
  });

  it('reads a list: missing leaves it, null clears it, repeats and empties dropped, the first kept', () => {
    expect(parsePhotoTags(undefined)).toEqual({ ok: true, value: undefined });
    expect(parsePhotoTags(null)).toEqual({ ok: true, value: [] });
    expect(parsePhotoTags([])).toEqual({ ok: true, value: [] });
    expect(parsePhotoTags(['Sunset', ' ', 'sunset', '#Beach', 'SUNSET '])).toEqual({ ok: true, value: ['Sunset', 'Beach'] });
  });

  it('refuses more than 20, or anything but a list of text', () => {
    expect(parsePhotoTags(Array.from({ length: PHOTO_TAGS_MAX }, (_, i) => `t${i}`)).ok).toBe(true);
    expect(parsePhotoTags(Array.from({ length: PHOTO_TAGS_MAX + 1 }, (_, i) => `t${i}`))).toEqual({ ok: false });
    expect(parsePhotoTags('sunset')).toEqual({ ok: false });
    expect(parsePhotoTags(['sunset', 3])).toEqual({ ok: false });
  });
});
