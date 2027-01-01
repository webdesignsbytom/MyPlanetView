// The Mux video service (services/stream/videos.js) with Mux's API and the photo queries
// faked: playback links signed once an hour and reused, and the daily clean-up paging
// through Mux's videos, deleting only old ones no row points at.
import crypto from 'node:crypto';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

const fake = vi.hoisted(() => ({ listAssets: vi.fn(), deleteAsset: vi.fn(), getAsset: vi.fn(), known: new Set(), updated: [], places: new Map() }));
vi.mock('../src/services/stream/streamApi.js', () => ({
  listAssets: fake.listAssets,
  deleteAsset: fake.deleteAsset,
  getAsset: fake.getAsset,
}));
vi.mock('../src/domain/photos.js', () => ({
  findStreamUidsIn: async (ids) => new Set(ids.filter((id) => fake.known.has(id))),
  updateVideoByStreamUid: async (id, data) => {
    fake.updated.push({ id, data });
    return { count: 1 };
  },
}));
// The clean-up's kept place in Mux's list
vi.mock('../src/domain/cronCursors.js', () => ({
  findCronCursor: async (job) => fake.places.get(job) ?? null,
  saveCronCursor: async (job, cursor) => {
    fake.places.set(job, cursor);
  },
}));
const signSpy = vi.hoisted(() => ({ count: 0 }));
vi.mock('../src/utils/streamTokens.js', async (importOriginal) => {
  const real = await importOriginal();
  return {
    ...real,
    signStreamToken: (args) => {
      signSpy.count += 1;
      return real.signStreamToken(args);
    },
  };
});

const { ORPHAN_SCAN_JOB, applyStreamNotice, deleteOrphanStreamVideos, deleteStreamVideosQuietly, refreshVideoState, videoPlayback } = await import(
  '../src/services/stream/videos.js'
);

const { privateKey } = crypto.generateKeyPairSync('rsa', { modulusLength: 2048 });
beforeEach(() => {
  vi.stubEnv('MUX_TOKEN_ID', 'tid');
  vi.stubEnv('MUX_TOKEN_SECRET', 'tsecret');
  vi.stubEnv('MUX_SIGNING_KEY_ID', 'kid');
  vi.stubEnv('MUX_SIGNING_KEY_PRIVATE', Buffer.from(privateKey.export({ type: 'pkcs8', format: 'pem' })).toString('base64'));
  fake.known = new Set();
  fake.updated = [];
  fake.places = new Map();
  fake.deleteAsset.mockReset().mockResolvedValue(true);
  fake.listAssets.mockReset();
  fake.getAsset.mockReset();
});
afterEach(() => vi.unstubAllEnvs());

describe('videoPlayback', () => {
  it('is null without a playback id or without Mux', () => {
    expect(videoPlayback({ streamUid: 'as-1' })).toBeNull();
    vi.stubEnv('MUX_SIGNING_KEY_ID', '');
    expect(videoPlayback({ streamPlaybackId: 'pb-1' })).toBeNull();
  });

  it('signs each kind of link once an hour and reuses it', () => {
    const now = new Date('2027-03-01T10:20:00Z');
    signSpy.count = 0;
    const first = videoPlayback({ streamPlaybackId: 'pb-reuse' }, now);
    const again = videoPlayback({ streamPlaybackId: 'pb-reuse' }, new Date('2027-03-01T10:50:00Z'));
    expect(again.hls).toBe(first.hls);
    expect(again.thumbnail(400)).toBe(first.thumbnail(400));
    expect(signSpy.count).toBe(2);
    expect(first.thumbnail(1080)).not.toBe(first.thumbnail(400));
    expect(signSpy.count).toBe(3);
    // The next hour gets new ones
    expect(videoPlayback({ streamPlaybackId: 'pb-reuse' }, new Date('2027-03-01T11:05:00Z')).hls).not.toBe(first.hls);
  });
});

describe('notices and checks', () => {
  it('follow only the notices that carry a video, deleting one too long', async () => {
    expect(await applyStreamNotice({ type: 'video.upload.created', data: { id: 'up-1' } })).toEqual({ count: 0 });
    expect(await applyStreamNotice({ type: 'video.asset.track.ready', data: { id: 'tr-1' } })).toEqual({ count: 0 });
    await applyStreamNotice({ type: 'video.asset.ready', data: { id: 'as-1', status: 'ready', duration: 29.4 } });
    expect(fake.updated).toEqual([{ id: 'as-1', data: { videoState: 'READY', durationS: 30 } }]);
    expect(fake.deleteAsset).not.toHaveBeenCalled();
    await applyStreamNotice({ type: 'video.asset.ready', data: { id: 'as-2', status: 'ready', duration: 900 } });
    expect(fake.updated[1]).toEqual({ id: 'as-2', data: { videoState: 'FAILED', durationS: 600 } });
    expect(fake.deleteAsset).toHaveBeenCalledWith('as-2');
  });

  it('ask Mux about a video still processing, keeping the old state when Mux fails', async () => {
    fake.getAsset.mockResolvedValueOnce({ id: 'as-1', status: 'ready', duration: 12 });
    expect(await refreshVideoState({ streamUid: 'as-1', videoState: 'PROCESSING' })).toBe('READY');
    fake.getAsset.mockRejectedValueOnce(new Error('down'));
    vi.spyOn(console, 'error').mockImplementation(() => {});
    expect(await refreshVideoState({ streamUid: 'as-1', videoState: 'PROCESSING' })).toBe('PROCESSING');
    expect(await refreshVideoState({ streamUid: 'as-1', videoState: 'READY' })).toBe('READY');
    expect(fake.getAsset).toHaveBeenCalledTimes(2);
  });
});

describe('deleteOrphanStreamVideos', () => {
  const now = new Date('2027-03-01T12:00:00Z');
  const at = (hoursAgo) => String(Math.floor((now.getTime() - hoursAgo * 3600 * 1000) / 1000));

  it('pages through every video, deleting the old ones no row points at, then starts from the top next time', async () => {
    fake.known = new Set(['saved-old']);
    fake.listAssets
      .mockResolvedValueOnce({ assets: [{ id: 'new', created_at: at(1) }, { id: 'saved-old', created_at: at(8) }], nextCursor: 'c2' })
      .mockResolvedValueOnce({ assets: [{ id: 'orphan', created_at: at(30) }], nextCursor: null });
    expect(await deleteOrphanStreamVideos({ now })).toEqual({ checked: 2, deleted: 1, count: 1, complete: true });
    expect(fake.listAssets.mock.calls).toEqual([[{ cursor: null }], [{ cursor: 'c2' }]]);
    expect(fake.deleteAsset.mock.calls).toEqual([['orphan']]);
    expect(fake.places.get(ORPHAN_SCAN_JOB)).toBeNull();
  });

  it('carries on where the last run stopped, and keeps its place when out of time', async () => {
    fake.places.set(ORPHAN_SCAN_JOB, 'c7');
    fake.listAssets.mockResolvedValueOnce({ assets: [{ id: 'orphan', created_at: at(30) }], nextCursor: 'c8' });
    // No time for a second page: the next run starts at it
    const realNow = Date.now;
    fake.deleteAsset.mockImplementation(async () => {
      Date.now = () => realNow() + 1000;
      return true;
    });
    try {
      expect(await deleteOrphanStreamVideos({ now, budgetMs: 50 })).toEqual({ checked: 1, deleted: 1, count: 1, complete: false });
    } finally {
      Date.now = realNow;
    }
    expect(fake.listAssets.mock.calls).toEqual([[{ cursor: 'c7' }]]);
    expect(fake.places.get(ORPHAN_SCAN_JOB)).toBe('c8');
  });

  it('reads a page again when time runs out part-way through it', async () => {
    fake.places.set(ORPHAN_SCAN_JOB, 'c3');
    fake.listAssets.mockResolvedValueOnce({ assets: [{ id: 'a', created_at: at(30) }, { id: 'b', created_at: at(30) }], nextCursor: 'c4' });
    const realNow = Date.now;
    fake.deleteAsset.mockImplementation(async () => {
      Date.now = () => realNow() + 1000;
      return true;
    });
    try {
      expect(await deleteOrphanStreamVideos({ now, budgetMs: 50 })).toMatchObject({ deleted: 1, complete: false });
    } finally {
      Date.now = realNow;
    }
    expect(fake.places.get(ORPHAN_SCAN_JOB)).toBe('c3');
  });

  it('starts from the top when Mux won’t take the kept place', async () => {
    fake.places.set(ORPHAN_SCAN_JOB, 'stale');
    fake.listAssets.mockRejectedValueOnce(new Error('Mux GET /video/v1/assets failed (400)')).mockResolvedValueOnce({ assets: [], nextCursor: null });
    expect(await deleteOrphanStreamVideos({ now })).toMatchObject({ checked: 0, complete: true });
    expect(fake.listAssets.mock.calls).toEqual([[{ cursor: 'stale' }], [{ cursor: null }]]);
  });

  it('fails when Mux can’t list from the top, keeping no place', async () => {
    fake.listAssets.mockRejectedValue(new Error('Mux GET /video/v1/assets failed (500)'));
    await expect(deleteOrphanStreamVideos({ now })).rejects.toThrow('(500)');
    expect(fake.listAssets).toHaveBeenCalledTimes(1);
    expect(fake.places.get(ORPHAN_SCAN_JOB)).toBeNull();
  });

  it('stops when out of time, and is null without Mux', async () => {
    fake.listAssets.mockResolvedValue({ assets: [{ id: 'orphan', created_at: at(30) }], nextCursor: 'more' });
    expect(await deleteOrphanStreamVideos({ now, budgetMs: 0 })).toEqual({ checked: 0, deleted: 0, count: 0, complete: false });
    expect(fake.listAssets).not.toHaveBeenCalled();
    vi.stubEnv('MUX_TOKEN_ID', '');
    expect(await deleteOrphanStreamVideos({ now })).toBeNull();
  });
});

describe('deleteStreamVideosQuietly', () => {
  it('deletes each video once, counting the ones that went, and never throws', async () => {
    vi.spyOn(console, 'error').mockImplementation(() => {});
    fake.deleteAsset.mockImplementation(async (id) => {
      if (id === 'broken') throw new Error('Mux DELETE failed (500)');
      return true;
    });
    expect(await deleteStreamVideosQuietly(['a', 'b', 'a', null, 'broken'])).toBe(2);
    expect(fake.deleteAsset.mock.calls.map(([id]) => id).sort()).toEqual(['a', 'b', 'broken']);
  });

  it('does nothing with no videos or without Mux', async () => {
    expect(await deleteStreamVideosQuietly([])).toBe(0);
    vi.stubEnv('MUX_TOKEN_ID', '');
    expect(await deleteStreamVideosQuietly(['a'])).toBe(0);
    expect(fake.deleteAsset).not.toHaveBeenCalled();
  });
});
