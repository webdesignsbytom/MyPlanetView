// @vitest-environment node
import { describe, expect, it } from 'vitest';
import * as tags from '@/utils/photos/photoTags';
// The server's rules, which the client's copy must match
import * as serverTags from '../../../../../server/src/utils/photoTags.js';

describe('photo tags (the client’s copy)', () => {
  it('has the server’s limits', () => {
    expect(tags.PHOTO_TAGS_MAX).toBe(serverTags.PHOTO_TAGS_MAX);
    expect(tags.PHOTO_TAG_MAX).toBe(serverTags.PHOTO_TAG_MAX);
  });

  it('cleans and reads tags exactly as the server does', () => {
    const typed = ['  sunset ', '#Beach', '## boat trip', 'a\nb', '<i>x</i>', 'a‮b', 'x'.repeat(40), '🌅'.repeat(40), ' ', '#', 7];
    for (const value of typed) expect(tags.cleanPhotoTag(value)).toBe(serverTags.cleanPhotoTag(value));
    const lists = [undefined, null, [], ['Sunset', 'sunset', ' ', '#Beach'], 'sunset', ['a', 2], Array.from({ length: 21 }, (_, i) => `t${i}`)];
    for (const list of lists) expect(tags.parsePhotoTags(list)).toEqual(serverTags.parsePhotoTags(list));
  });

  it('adds a typed tag at the end, cleaned, never twice or past 20', () => {
    expect(tags.addPhotoTag(['sunset'], ' #Harbour ')).toEqual(['sunset', 'Harbour']);
    const same = ['sunset'];
    expect(tags.addPhotoTag(same, 'SUNSET')).toBe(same);
    expect(tags.addPhotoTag(same, '  ')).toBe(same);
    const full = Array.from({ length: 20 }, (_, i) => `t${i}`);
    expect(tags.addPhotoTag(full, 'one more')).toBe(full);
  });
});
