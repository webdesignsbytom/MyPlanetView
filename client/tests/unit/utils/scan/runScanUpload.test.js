// @vitest-environment node
// The photo scan's uploads (job 17; src/utils/scan/runScanUpload.js): one at a time with each
// photo's scan key, a photo already on the map counted, a full country skipped from there, a
// full storage ending it, a locked map stopping it, a 429 waited out, and Stop.
import { afterEach, describe, expect, it, vi } from 'vitest';
import { runScanUpload } from '@/utils/scan/runScanUpload';

const photo = (key) => ({ file: { name: `${key}.jpg` }, key });
const row = (code, keys, overCap = 0) => ({ code, send: keys.map(photo), overCap });
const failure = (status, fields = {}) => Object.assign(new Error('nope'), { response: { status, headers: fields.headers ?? {} }, friendlyMessage: fields.message ?? 'Refused.', ...fields });

afterEach(() => vi.useRealTimers());

describe('runScanUpload', () => {
  it('uploads each photo with its country and scan key, saying how far it’s got', async () => {
    const upload = vi.fn().mockResolvedValue({});
    const onProgress = vi.fn();
    const plan = [row('FR', ['a', 'b'], 3), row('IT', ['c'])];
    const done = await runScanUpload({ mapId: 'm1', plan, uploadRules: { plan: 'FREE' }, upload, onProgress });
    expect(upload.mock.calls.map(([args]) => [args.mapId, args.countryCode, args.importedFrom, args.file.name, args.uploadRules.plan])).toEqual([
      ['m1', 'FR', 'a', 'a.jpg', 'FREE'],
      ['m1', 'FR', 'b', 'b.jpg', 'FREE'],
      ['m1', 'IT', 'c', 'c.jpg', 'FREE'],
    ]);
    expect(done).toMatchObject({ stage: 'done', sent: 3, total: 3, already: 0, full: 3, failed: 0, failures: [], limitError: null });
    expect(onProgress).toHaveBeenCalledWith(expect.objectContaining({ stage: 'photos', sent: 0, total: 3 }));
    expect(onProgress).toHaveBeenLastCalledWith(expect.objectContaining({ stage: 'done', sent: 3 }));
  });

  it('counts a photo on the map already, and skips a country once it’s full', async () => {
    const full = failure(409, { message: 'This map has no room for more photos of France.', planLimit: { limit: 'photosPerCountry', used: 30, max: 30 } });
    const upload = vi
      .fn()
      .mockRejectedValueOnce(failure(409, { message: 'That photo has been imported already.' }))
      .mockRejectedValueOnce(full)
      .mockResolvedValue({});
    const done = await runScanUpload({ mapId: 'm1', plan: [row('FR', ['a', 'b', 'c', 'd']), row('IT', ['e'])], upload });
    // France's third and fourth never sent; Italy's sent
    expect(upload.mock.calls.map(([args]) => args.importedFrom)).toEqual(['a', 'b', 'e']);
    expect(done).toMatchObject({ sent: 1, already: 1, full: 3, failed: 0, limitError: full });
  });

  it('stops sending anything once the storage is full', async () => {
    const full = failure(409, { planLimit: { limit: 'storage', used: 50, max: 50 } });
    const upload = vi.fn().mockRejectedValueOnce(full).mockResolvedValue({});
    const done = await runScanUpload({ mapId: 'm1', plan: [row('FR', ['a', 'b']), row('IT', ['c'])], upload });
    expect(upload).toHaveBeenCalledTimes(1);
    expect(done).toMatchObject({ sent: 0, full: 3, limitError: full });
  });

  it('stops at a locked map, and keeps the first few failures’ words', async () => {
    const upload = vi
      .fn()
      .mockRejectedValueOnce(failure(500, { friendlyMessage: 'Server trouble.' }))
      .mockRejectedValueOnce(failure(403, { friendlyMessage: 'This map is locked.' }))
      .mockResolvedValue({});
    const done = await runScanUpload({ mapId: 'm1', plan: [row('FR', ['a', 'b', 'c'])], upload });
    expect(upload).toHaveBeenCalledTimes(2);
    expect(done).toMatchObject({ sent: 0, failed: 2, failures: ['Server trouble.', 'This map is locked.'] });
  });

  it('waits out a "slow down" and sends the photo again', async () => {
    vi.useFakeTimers();
    const upload = vi.fn().mockRejectedValueOnce(failure(429, { headers: { 'retry-after': '30' } })).mockResolvedValue({});
    const onProgress = vi.fn();
    const running = runScanUpload({ mapId: 'm1', plan: [row('FR', ['a'])], upload, onProgress });
    await vi.advanceTimersByTimeAsync(1000);
    expect(onProgress).toHaveBeenLastCalledWith(expect.objectContaining({ waitingUntil: expect.any(Number) }));
    await vi.advanceTimersByTimeAsync(30000);
    expect(await running).toMatchObject({ sent: 1, failed: 0 });
    expect(upload).toHaveBeenCalledTimes(2);
  });

  it('rejects with an AbortError once stopped', async () => {
    const controller = new AbortController();
    const upload = vi.fn().mockImplementation(async () => controller.abort());
    await expect(runScanUpload({ mapId: 'm1', plan: [row('FR', ['a', 'b'])], upload, signal: controller.signal })).rejects.toMatchObject({ name: 'AbortError' });
    expect(upload).toHaveBeenCalledTimes(1);
  });
});

describe('runScanUpload: each photo on its trip', () => {
  it('sends each photo’s trip from the scan’s trips, else none', async () => {
    const upload = vi.fn().mockResolvedValue({});
    const plan = [{ code: 'VN', send: [{ key: 'a', file: new File(['x'], 'a.jpg') }, { key: 'b', file: new File(['x'], 'b.jpg') }], overCap: 0 }];
    await runScanUpload({ mapId: 'm', plan, tripOf: new Map([['a', 'trip-vn']]), upload });
    expect(upload.mock.calls.map(([body]) => [body.importedFrom, body.tripId])).toEqual([
      ['a', 'trip-vn'],
      ['b', null],
    ]);
  });
});

// 2 Jan 2027, the browser test run's finding 33: photos on the map already by their files
describe('runScanUpload: photos on the map already', () => {
  it('skips the ones the person chose to skip, counting them as on the map already', async () => {
    const upload = vi.fn().mockResolvedValue({});
    const onProgress = vi.fn();
    const done = await runScanUpload({ mapId: 'm1', plan: [row('FR', ['a', 'b']), row('IT', ['c'])], skip: new Set(['a', 'c']), upload, onProgress });
    expect(upload.mock.calls.map(([args]) => args.importedFrom)).toEqual(['b']);
    expect(done).toMatchObject({ sent: 1, already: 2, total: 3, failed: 0 });
    expect(onProgress).toHaveBeenCalledWith(expect.objectContaining({ already: 1, sent: 0 }));
  });

  it('sends each photo’s hash with it (null where there’s none), and lets the upload work it out without the page’s', async () => {
    const upload = vi.fn().mockResolvedValue({});
    await runScanUpload({ mapId: 'm1', plan: [row('FR', ['a', 'b'])], hashOf: new Map([['a', 'ab'.repeat(32)]]), upload });
    expect(upload.mock.calls.map(([args]) => args.contentHash)).toEqual(['ab'.repeat(32), null]);
    upload.mockClear();
    await runScanUpload({ mapId: 'm1', plan: [row('FR', ['a'])], upload });
    expect(upload.mock.calls[0][0].contentHash).toBeUndefined();
  });
});
