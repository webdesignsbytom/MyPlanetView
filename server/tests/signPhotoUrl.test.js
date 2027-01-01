// A signed photo URL tells the browser to keep the file for as long as the URL lives
// (PHOTO_CACHE_CONTROL, 26 Dec 2026): R2 answers with the Cache-Control signed into it.
// Offline: dummy credentials and an R2-shaped endpoint; signing is local maths.
import { describe, it, expect, beforeAll, afterAll, afterEach, vi } from 'vitest';
import { PHOTO_CACHE_CONTROL, PHOTO_URL_TTL_SECONDS } from '../src/utils/constants/mediaConstants.js';

// Set before the modules load, so their `dotenv/config` (which never overrides) and
// any real STORAGE_* values in the environment play no part
const DUMMY_ENV = {
  STORAGE_REGION: 'auto',
  STORAGE_ENDPOINT: 'https://0123456789abcdef.eu.r2.cloudflarestorage.com',
  STORAGE_ACCESS_KEY: 'test-access-key',
  STORAGE_SECRET_KEY: 'test-secret-key',
  STORAGE_BUCKET: 'test-public',
  STORAGE_PRIVATE_BUCKET: 'test-private',
  STORAGE_PRIVATE_REGION: 'auto',
  STORAGE_PRIVATE_ENDPOINT: 'https://0123456789abcdef.eu.r2.cloudflarestorage.com',
  STORAGE_PRIVATE_ACCESS_KEY: 'test-access-key',
  STORAGE_PRIVATE_SECRET_KEY: 'test-secret-key',
  DATABASE_URL: 'postgresql://placeholder:placeholder@localhost:5432/placeholder',
};

const KEY = 'photos/user-1/abc123-display.webp';

let signPrivateGetObject;
let signPhotoUrl;

beforeAll(async () => {
  for (const [name, value] of Object.entries(DUMMY_ENV)) vi.stubEnv(name, value);
  ({ signPrivateGetObject } = await import('../src/services/s3/s3private.js'));
  ({ signPhotoUrl } = await import('../src/services/s3/mediaService.js'));
});

afterEach(() => vi.useRealTimers());
afterAll(() => vi.unstubAllEnvs());

const params = (url) => new URL(url).searchParams;

describe('PHOTO_CACHE_CONTROL', () => {
  it('keeps the file privately for as long as the URL lives (two hours)', () => {
    expect(PHOTO_URL_TTL_SECONDS).toBe(7200);
    expect(PHOTO_CACHE_CONTROL).toBe('private, max-age=7200');
  });
});

describe('signPrivateGetObject', () => {
  it('signs the Cache-Control it is given into the URL', async () => {
    const url = await signPrivateGetObject({ key: KEY, cacheControl: 'private, max-age=60' });
    expect(params(url).get('response-cache-control')).toBe('private, max-age=60');
  });

  it('asks for no Cache-Control when given none', async () => {
    const url = await signPrivateGetObject({ key: KEY });
    expect(params(url).has('response-cache-control')).toBe(false);
  });
});

describe('signPhotoUrl', () => {
  it('asks R2 to answer with the two-hour keep, valid for two hours', async () => {
    const url = await signPhotoUrl(KEY);
    expect(params(url).get('response-cache-control')).toBe(PHOTO_CACHE_CONTROL);
    expect(params(url).get('X-Amz-Expires')).toBe(String(PHOTO_URL_TTL_SECONDS));
  });

  it('keeps the same URL within the hour, so the kept file is used again', async () => {
    vi.useFakeTimers({ toFake: ['Date'] });
    vi.setSystemTime(new Date('2026-12-26T10:05:00Z'));
    const early = await signPhotoUrl(KEY);
    vi.setSystemTime(new Date('2026-12-26T10:55:00Z'));
    const late = await signPhotoUrl(KEY);
    expect(late).toBe(early);
    vi.setSystemTime(new Date('2026-12-26T11:01:00Z'));
    expect(await signPhotoUrl(KEY)).not.toBe(early);
  });

  it('keeps the keep on a download link too', async () => {
    const url = await signPhotoUrl(KEY, { downloadAs: 'paris.webp' });
    expect(params(url).get('response-cache-control')).toBe(PHOTO_CACHE_CONTROL);
    expect(params(url).get('response-content-disposition')).toBe('attachment; filename="paris.webp"');
  });
});
