// A photo's content hash (src/utils/contentHash.js; 2 Jan 2027, the browser test run's finding 33):
// the confirm's one hash and the duplicates check's list, sanitised, with the check's cap
import { describe, expect, it } from 'vitest';
import { DUPLICATE_CHECK_MAX, parseContentHash, parseContentHashes } from '../src/utils/contentHash.js';
import { EVENT_MESSAGES } from '../src/utils/responses/responses.js';
import { PHOTO_DUPLICATES_RATE_LIMIT, PHOTO_PRESIGN_RATE_LIMIT } from '../src/utils/constants/rateLimitConstants.js';

const hash = (n) => n.toString(16).padStart(64, '0');
const A = 'a'.repeat(64);

describe('parseContentHash', () => {
  it('takes none', () => {
    expect(parseContentHash(undefined)).toEqual({ ok: true, value: undefined });
    expect(parseContentHash(null)).toEqual({ ok: true, value: undefined });
  });

  it('takes 64 hex characters, kept in lower case', () => {
    expect(parseContentHash(A)).toEqual({ ok: true, value: A });
    expect(parseContentHash('AB'.repeat(32))).toEqual({ ok: true, value: 'ab'.repeat(32) });
  });

  it('refuses anything else', () => {
    for (const value of ['', 'a'.repeat(63), 'a'.repeat(65), 'g'.repeat(64), ` ${'a'.repeat(63)}`, `${'a'.repeat(63)}\n`, 42, {}, [A], true]) {
      expect(parseContentHash(value), JSON.stringify(value)).toEqual({ ok: false });
    }
  });
});

describe('parseContentHashes', () => {
  it('takes a list, each hash once, in lower case', () => {
    expect(parseContentHashes([A, hash(1), A.toUpperCase()])).toEqual({ hashes: [A, hash(1)] });
  });

  it('refuses no list, an empty one, or one with anything but hashes in it', () => {
    for (const value of [undefined, null, 'x', {}, [], [A, 'nope'], [A, null], [A, undefined]]) {
      expect(parseContentHashes(value), JSON.stringify(value)).toEqual({ error: 'photoDuplicatesInvalid' });
    }
  });

  it(`takes up to ${DUPLICATE_CHECK_MAX} at once, and says so past it`, () => {
    expect(DUPLICATE_CHECK_MAX).toBe(500);
    const full = Array.from({ length: DUPLICATE_CHECK_MAX }, (_, i) => hash(i));
    expect(parseContentHashes(full).hashes).toHaveLength(DUPLICATE_CHECK_MAX);
    expect(parseContentHashes([...full, hash(DUPLICATE_CHECK_MAX)])).toEqual({ error: 'photoDuplicatesTooMany' });
  });

  it('has the words for each refusal, the cap among them', () => {
    expect(EVENT_MESSAGES.photoDuplicatesInvalid).toBeTruthy();
    expect(EVENT_MESSAGES.photoDuplicatesTooMany).toContain(String(DUPLICATE_CHECK_MAX));
  });
});

describe('the check’s rate limit', () => {
  it('is per user, as roomy as the presigns’, under a name of its own', () => {
    expect(PHOTO_DUPLICATES_RATE_LIMIT).toEqual({ name: 'photo-duplicates', windowMs: 15 * 60 * 1000, max: 120 });
    expect(PHOTO_DUPLICATES_RATE_LIMIT.name).not.toBe(PHOTO_PRESIGN_RATE_LIMIT.name);
  });
});
