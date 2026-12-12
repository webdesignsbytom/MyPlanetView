// scripts/upload-public-media.mjs's upload (`npm run media:upload`, and step 3 of
// `npm run seed:live`), against a fake public bucket and a media folder of its own.
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { FOLDERS, uploadPublicMedia } from '../scripts/upload-public-media.mjs';

const BUCKET = 'public-test-bucket';
let mediaDir;

// assets/media/<folder>/<name> with `bytes` bytes
async function writeFile(key, bytes) {
  const file = path.join(mediaDir, key);
  await fs.mkdir(path.dirname(file), { recursive: true });
  await fs.writeFile(file, Buffer.alloc(bytes, 1));
}

/** A bucket holding `held` (key → size), listing `pageSize` keys a page; `failKeys` refuse a put. */
function fakeBucket(held = {}, { pageSize = 1000, failKeys = [] } = {}) {
  const objects = new Map(Object.entries(held).map(([key, size]) => [key, { size }]));
  const calls = [];
  const send = async (command) => {
    const name = command.constructor.name;
    const input = command.input;
    calls.push(name);
    expect(input.Bucket).toBe(BUCKET);
    if (name === 'ListObjectsV2Command') {
      const keys = [...objects.keys()].filter((key) => key.startsWith(input.Prefix)).sort();
      const start = Number(input.ContinuationToken ?? 0);
      const page = keys.slice(start, start + pageSize);
      const more = start + pageSize < keys.length;
      return {
        Contents: page.map((Key) => ({ Key, Size: objects.get(Key).size })),
        IsTruncated: more,
        NextContinuationToken: more ? String(start + pageSize) : undefined,
      };
    }
    if (name === 'PutObjectCommand') {
      if (failKeys.includes(input.Key)) throw new Error('connection reset');
      expect(input.Body.length).toBe(input.ContentLength);
      objects.set(input.Key, { size: input.ContentLength, contentType: input.ContentType, cacheControl: input.CacheControl });
      return {};
    }
    if (name === 'DeleteObjectsCommand') {
      for (const { Key } of input.Delete.Objects) objects.delete(Key);
      return { Errors: [] };
    }
    throw new Error(`Unexpected command ${name}`);
  };
  return { objects, calls, s3: { send } };
}

const upload = (bucket, opts) => uploadPublicMedia(opts, { s3: bucket.s3, bucket: BUCKET, mediaDir });

beforeEach(async () => {
  mediaDir = await fs.mkdtemp(path.join(os.tmpdir(), 'media-upload-'));
  // Every folder the upload reads, empty unless a test fills it
  for (const folder of Object.keys(FOLDERS)) await fs.mkdir(path.join(mediaDir, folder));
  vi.spyOn(console, 'log').mockImplementation(() => {});
  vi.spyOn(console, 'error').mockImplementation(() => {});
});

afterEach(async () => {
  vi.restoreAllMocks();
  await fs.rm(mediaDir, { recursive: true, force: true });
});

describe('uploadPublicMedia', () => {
  it('sends only the images the bucket lacks or holds at another size, with their type and caching', async () => {
    await writeFile('visitCountryPosters/fr-paris-800.avif', 30);
    await writeFile('visitCountryPosters/fr-paris-800.webp', 40);
    await writeFile('landmarkPhotos/eiffel-tower-480.webp', 50);
    await writeFile('landmarkPhotos/Thumbs.db', 10);
    const bucket = fakeBucket({
      'visitCountryPosters/fr-paris-800.avif': 30, // the same: kept
      'landmarkPhotos/eiffel-tower-480.webp': 12, // another size: sent again
    });

    expect(await upload(bucket)).toEqual({ sent: 2, failed: 0, deleted: 0, notDeleted: 0 });
    expect(bucket.calls.filter((name) => name === 'PutObjectCommand')).toHaveLength(2);
    expect(bucket.objects.get('visitCountryPosters/fr-paris-800.webp')).toEqual({
      size: 40,
      contentType: 'image/webp',
      cacheControl: FOLDERS.visitCountryPosters,
    });
    expect(bucket.objects.get('landmarkPhotos/eiffel-tower-480.webp')).toEqual({
      size: 50,
      contentType: 'image/webp',
      cacheControl: FOLDERS.landmarkPhotos,
    });
    // Not an image: never sent
    expect(bucket.objects.has('landmarkPhotos/Thumbs.db')).toBe(false);
  });

  it('reads every page of the bucket’s listing, so a full bucket sends nothing', async () => {
    for (const n of [1, 2, 3, 4, 5]) await writeFile(`postcardPhotos/city-${n}-1200.webp`, 20);
    const bucket = fakeBucket(Object.fromEntries([1, 2, 3, 4, 5].map((n) => [`postcardPhotos/city-${n}-1200.webp`, 20])), { pageSize: 2 });

    expect(await upload(bucket)).toEqual({ sent: 0, failed: 0, deleted: 0, notDeleted: 0 });
    expect(bucket.calls).not.toContain('PutObjectCommand');
  });

  it('sends nothing on a dry run, and every file with force', async () => {
    await writeFile('oneShotPhotos/lion-480.webp', 20);
    const bucket = fakeBucket({ 'oneShotPhotos/lion-480.webp': 20 });

    await writeFile('oneShotPhotos/puffin-480.webp', 20);
    expect(await upload(bucket, { dryRun: true })).toMatchObject({ sent: 0 });
    expect(bucket.objects.has('oneShotPhotos/puffin-480.webp')).toBe(false);

    expect(await upload(bucket, { force: true })).toMatchObject({ sent: 2 });
  });

  it('with prune, deletes what the bucket has in a folder that assets/media/ no longer does', async () => {
    await writeFile('festivalPhotos/ie-st-patricks-day-480.webp', 20);
    const bucket = fakeBucket({ 'festivalPhotos/ie-st-patricks-day-480.webp': 20, 'festivalPhotos/ie-old-pick-480.webp': 20 });

    expect(await upload(bucket, { prune: true, dryRun: true })).toMatchObject({ deleted: 0 });
    expect(bucket.objects.has('festivalPhotos/ie-old-pick-480.webp')).toBe(true);

    expect(await upload(bucket, { prune: true })).toMatchObject({ deleted: 1, notDeleted: 0 });
    expect([...bucket.objects.keys()]).toEqual(['festivalPhotos/ie-st-patricks-day-480.webp']);
  });

  it('counts a file that fails and still sends the rest', async () => {
    await writeFile('landmarkPhotos/colosseum-480.webp', 20);
    await writeFile('landmarkPhotos/big-ben-480.webp', 20);
    const bucket = fakeBucket({}, { failKeys: ['landmarkPhotos/big-ben-480.webp'] });

    expect(await upload(bucket)).toMatchObject({ sent: 1, failed: 1 });
    expect(bucket.objects.has('landmarkPhotos/colosseum-480.webp')).toBe(true);
  });

  it('sends one folder with only', async () => {
    await writeFile('landmarkPhotos/colosseum-480.webp', 20);
    await writeFile('visitCountryPosters/it-rome-800.webp', 20);
    const bucket = fakeBucket();

    expect(await upload(bucket, { only: 'landmarkPhotos' })).toMatchObject({ sent: 1 });
    expect([...bucket.objects.keys()]).toEqual(['landmarkPhotos/colosseum-480.webp']);
  });

  it('needs the bucket’s name', async () => {
    await expect(uploadPublicMedia({}, { s3: fakeBucket().s3, bucket: '', mediaDir })).rejects.toThrow(/STORAGE_BUCKET/);
  });
});
