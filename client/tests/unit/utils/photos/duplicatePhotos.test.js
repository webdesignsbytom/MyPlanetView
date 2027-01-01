// Photos already on the map (src/utils/photos/duplicatePhotos.js; 2 Jan 2027, the browser test
// run's finding 33): each file's SHA-256, worked out a few at a time with a pause between, the map
// asked which are on it (500 at a time), those set aside, and the confirm box's words.
import { createHash } from 'node:crypto';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { DUPLICATE_CHECK_MAX, HASH_AT_ONCE, duplicateWords, hashFile, hashFiles, hashesOnMap, setAsideDuplicates } from '@/utils/photos/duplicatePhotos';

const bytes = (text) => new TextEncoder().encode(text);
const sha256 = (text) => createHash('sha256').update(bytes(text)).digest('hex');
const jpeg = (text, name = `${text}.jpg`) => new File([bytes(text)], name, { type: 'image/jpeg' });
const video = (name = 'clip.mp4') => new File([bytes('film')], name, { type: 'video/mp4' });

afterEach(() => vi.unstubAllGlobals());

describe('hashFile', () => {
  it('is the SHA-256 of the file’s bytes, in lower-case hex', async () => {
    expect(await hashFile(jpeg('paris'))).toBe(sha256('paris'));
    expect(await hashFile(jpeg('paris', 'other-name.jpg'))).toBe(sha256('paris'));
    expect(await hashFile(jpeg('rome'))).not.toBe(sha256('paris'));
  });

  it('is null where the browser can’t work it out (no crypto.subtle off https) or the file can’t be read', async () => {
    expect(await hashFile({ name: 'not-a-file.jpg' })).toBeNull();
    const broken = Object.assign(jpeg('x'), { arrayBuffer: () => Promise.reject(new Error('gone')) });
    expect(await hashFile(broken)).toBeNull();
    vi.stubGlobal('crypto', {});
    expect(await hashFile(jpeg('paris'))).toBeNull();
  });
});

describe('hashFiles', () => {
  it('hashes a few at a time, saying how far it’s got, and lets the page breathe between batches', async () => {
    const files = Array.from({ length: 10 }, (_, i) => jpeg(`p${i}`));
    let running = 0;
    let most = 0;
    let ticks = 0;
    const hash = async (file) => {
      running += 1;
      most = Math.max(most, running);
      await Promise.resolve();
      running -= 1;
      return `h-${file.name}`;
    };
    // A task queued now runs only if the hashing gives way to the page before it's done
    const tick = () => setTimeout(() => {
      ticks += 1;
      if (ticks < 10) tick();
    }, 0);
    tick();
    const onProgress = vi.fn();
    const hashes = await hashFiles(files, { atOnce: 4, hash, onProgress });
    expect(most).toBe(4);
    expect(onProgress.mock.calls.map(([done]) => done)).toEqual([4, 8, 10]);
    expect(ticks).toBeGreaterThanOrEqual(2);
    expect([...hashes.entries()].map(([file, h]) => [file.name, h])).toEqual(files.map((file) => [file.name, `h-${file.name}`]));
    expect(HASH_AT_ONCE).toBe(4);
  });

  it('stops when asked, with an AbortError', async () => {
    const controller = new AbortController();
    const hash = vi.fn(async () => {
      controller.abort();
      return 'h';
    });
    await expect(hashFiles([jpeg('a'), jpeg('b'), jpeg('c')], { atOnce: 1, hash, signal: controller.signal })).rejects.toMatchObject({ name: 'AbortError' });
    expect(hash).toHaveBeenCalledTimes(1);
  });

  it('keeps a file it couldn’t hash, as null', async () => {
    const file = jpeg('a');
    const hashes = await hashFiles([file], { hash: async () => null });
    expect(hashes.get(file)).toBeNull();
  });
});

describe('hashesOnMap', () => {
  it('asks the map about each hash once, at most 500 at a time, never about a missing one', async () => {
    const hashes = Array.from({ length: 1201 }, (_, i) => `h${i}`);
    const check = vi.fn(async (mapId, { hashes: sent }) => ({ hashes: sent.filter((h) => h.endsWith('7')) }));
    const found = await hashesOnMap('m1', [...hashes, 'h0', null, null], { check });
    expect(check.mock.calls.map(([mapId, body]) => [mapId, body.hashes.length, body.tripId])).toEqual([
      ['m1', 500, undefined],
      ['m1', 500, undefined],
      ['m1', 201, undefined],
    ]);
    expect(DUPLICATE_CHECK_MAX).toBe(500);
    expect(found.size).toBe(hashes.filter((h) => h.endsWith('7')).length);
  });

  it('names the trip for a trip page’s uploader, and asks nothing when there’s nothing to ask', async () => {
    const check = vi.fn(async () => ({ hashes: [] }));
    await hashesOnMap('m1', ['h1'], { tripId: 't1', check });
    expect(check).toHaveBeenCalledWith('m1', { hashes: ['h1'], tripId: 't1' });
    check.mockClear();
    expect((await hashesOnMap('m1', [null], { check })).size).toBe(0);
    expect(check).not.toHaveBeenCalled();
  });
});

describe('setAsideDuplicates', () => {
  it('sets aside the photos already on the map, in the order chosen, leaving the videos out', async () => {
    const paris = jpeg('paris');
    const rome = jpeg('rome');
    const lyon = jpeg('lyon');
    const clip = video();
    const check = vi.fn(async () => ({ hashes: [sha256('rome'), sha256('paris')] }));
    const found = await setAsideDuplicates({ mapId: 'm1', files: [paris, clip, lyon, rome], check });
    expect(found.duplicates).toEqual([paris, rome]);
    expect(found.hashOf.get(lyon)).toBe(sha256('lyon'));
    expect(found.hashOf.has(clip)).toBe(false);
    expect(check.mock.calls[0][1].hashes.sort()).toEqual([sha256('paris'), sha256('rome'), sha256('lyon')].sort());
  });

  it('finds none when the check fails, so everything goes', async () => {
    const file = jpeg('paris');
    const found = await setAsideDuplicates({ mapId: 'm1', files: [file], check: vi.fn().mockRejectedValue(new Error('offline')) });
    expect(found.duplicates).toEqual([]);
    expect(found.hashOf.get(file)).toBe(sha256('paris'));
  });
});

describe('duplicateWords', () => {
  it('asks about one photo of one', () => {
    expect(duplicateWords(1, 1)).toEqual({
      header: 'Already on this map',
      message: 'This photo is already on this map. Add it again?',
      others: null,
      addLabel: 'Add it anyway',
      skipLabel: 'Skip it',
    });
  });

  it('asks about some of them, saying the others go either way', () => {
    expect(duplicateWords(3, 12)).toMatchObject({
      message: '3 of these 12 photos are already on this map. Add them again?',
      others: 'The other 9 upload either way.',
      addLabel: 'Add them anyway',
      skipLabel: 'Skip them',
    });
    expect(duplicateWords(1, 2)).toMatchObject({ message: '1 of these 2 photos is already on this map. Add it again?', others: 'The other one uploads either way.' });
  });

  it('asks about all of them', () => {
    expect(duplicateWords(1200, 1200)).toMatchObject({ message: 'All 1,200 of these photos are already on this map. Add them again?', others: null });
  });
});
