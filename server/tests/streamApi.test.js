// Mux's API client (services/stream/streamApi.js) with a fake fetch: the address and
// token each call sends, the direct upload's settings and the hosts it accepts, and how
// failures and missing uploads or videos are answered. The integration tests replace the
// whole module, so this is the one test of its requests.
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

vi.mock('../src/services/stream/streamConfig.js', () => ({ streamConfig: () => ({ tokenId: 'tid', tokenSecret: 'tsecret' }) }));

const { createDirectUpload, createSigningKey, deleteAsset, getAsset, getUpload, listAssets, uploadFile } = await import(
  '../src/services/stream/streamApi.js'
);

const BASE = 'https://api.mux.com';
const AUTH = `Basic ${Buffer.from('tid:tsecret').toString('base64')}`;
const answer = (status, body) => new Response(body == null ? null : JSON.stringify(body), { status });
const ok = (data, extra = {}) => answer(200, { data, ...extra });
const UPLOAD_URL = 'https://storage.googleapis.com/video-storage-uploads/abc?upload_id=xyz';

let fetchMock;
beforeEach(() => {
  fetchMock = vi.fn();
  vi.stubGlobal('fetch', fetchMock);
});
afterEach(() => vi.unstubAllGlobals());

const sent = (n = 0) => {
  const [url, options] = fetchMock.mock.calls[n];
  return { url, ...options, json: options?.body && typeof options.body === 'string' ? JSON.parse(options.body) : null };
};

describe('a direct upload', () => {
  const start = () => createDirectUpload({ passthrough: 'photo-1', corsOrigin: 'https://myplanetview.me', timeoutS: 21600 });

  it('asks Mux for a signed, 1080p, basic-quality upload from the site, carrying the photo id', async () => {
    fetchMock.mockResolvedValueOnce(ok({ id: 'up-1', url: UPLOAD_URL, status: 'waiting' }));
    expect(await start()).toEqual({ uploadId: 'up-1', uploadUrl: UPLOAD_URL });
    const req = sent();
    expect(req).toMatchObject({ url: `${BASE}/video/v1/uploads`, method: 'POST' });
    expect(req.headers).toMatchObject({ Authorization: AUTH, 'Content-Type': 'application/json' });
    expect(req.json).toEqual({
      cors_origin: 'https://myplanetview.me',
      timeout: 21600,
      new_asset_settings: { playback_policies: ['signed'], video_quality: 'basic', max_resolution_tier: '1080p', passthrough: 'photo-1' },
    });
  });

  it('accepts a Mux host too', async () => {
    fetchMock.mockResolvedValueOnce(ok({ id: 'up-1', url: 'https://direct-uploads.mux.com/abc' }));
    expect((await start()).uploadUrl).toBe('https://direct-uploads.mux.com/abc');
  });

  it('refuses a host the site’s security policy would block, or a plain http one, naming it', async () => {
    fetchMock.mockResolvedValueOnce(ok({ id: 'up-1', url: 'https://uploads.elsewhere.test/abc' }));
    await expect(start()).rejects.toThrow(/uploads\.elsewhere\.test/);
    fetchMock.mockResolvedValueOnce(ok({ id: 'up-1', url: 'http://storage.googleapis.com/abc' }));
    await expect(start()).rejects.toThrow(/CSP/);
  });

  it('fails when Mux refuses or leaves out the upload’s address or id', async () => {
    fetchMock.mockResolvedValueOnce(answer(401, { error: { type: 'unauthorized' } }));
    await expect(start()).rejects.toMatchObject({ name: 'StreamApiError', muxStatus: 401 });
    fetchMock.mockResolvedValueOnce(ok({ id: 'up-1' }));
    await expect(start()).rejects.toThrow(/no upload/);
  });

  // 2 Jan 2027, the browser test run's finding 50: a 4xx `status` is passed on to the browser with
  // its message (controllers' handler()), so Mux's 400 reached the upload box as its own words
  it('keeps Mux’s status as its own, never as a status the browser would be given', async () => {
    fetchMock.mockResolvedValueOnce(answer(400, { error: { type: 'invalid_parameters' } }));
    const err = await start().catch((e) => e);
    expect(err).toMatchObject({ name: 'StreamApiError', muxStatus: 400, message: 'Mux POST /video/v1/uploads failed (400)' });
    expect(err.status).toBeUndefined();
  });

  // 2 Jan 2027, the browser test run's finding 49: Mux's reason was thrown away, so no one could
  // tell its account was full
  it('keeps Mux’s own reason, its error’s type and words, without an id in them', async () => {
    fetchMock.mockResolvedValueOnce(
      answer(400, { error: { type: 'invalid_parameters', messages: ['Free plan limit reached for environment a4nOgmxGWg6gULfcBbAa00gXyfcwPnAF.'] } })
    );
    expect(await start().catch((e) => e)).toMatchObject({ muxStatus: 400, muxReason: 'invalid_parameters: Free plan limit reached for environment [id].' });
    fetchMock.mockResolvedValueOnce(answer(500, null));
    expect(await getUpload('up-1').catch((e) => e)).toMatchObject({ muxStatus: 500, muxReason: null });
  });

  it('fails with no status when Mux doesn’t answer at all, saying why', async () => {
    fetchMock.mockRejectedValueOnce(Object.assign(new TypeError('fetch failed'), { cause: { code: 'ECONNREFUSED' } }));
    const err = await start().catch((e) => e);
    expect(err).toMatchObject({ name: 'StreamApiError', muxStatus: null, muxReason: 'fetch failed (ECONNREFUSED)', message: 'Mux POST /video/v1/uploads got no answer' });
  });

  it('reads an upload, null when Mux has none', async () => {
    fetchMock.mockResolvedValueOnce(ok({ id: 'up 1', status: 'asset_created', asset_id: 'as-1' }));
    expect(await getUpload('up 1')).toMatchObject({ asset_id: 'as-1' });
    expect(sent().url).toBe(`${BASE}/video/v1/uploads/up%201`);
    fetchMock.mockResolvedValueOnce(answer(404, { error: {} }));
    expect(await getUpload('gone')).toBeNull();
  });
});

describe('a video', () => {
  it('reads one by its id, null when Mux has no such video', async () => {
    fetchMock.mockResolvedValueOnce(ok({ id: 'as-1', status: 'ready' }));
    expect(await getAsset('as-1')).toEqual({ id: 'as-1', status: 'ready' });
    expect(sent()).toMatchObject({ url: `${BASE}/video/v1/assets/as-1`, method: 'GET', headers: { Authorization: AUTH } });
    fetchMock.mockResolvedValueOnce(answer(404, { error: {} }));
    expect(await getAsset('gone')).toBeNull();
  });

  it('fails on a refusal, without the query in its message', async () => {
    fetchMock.mockResolvedValueOnce(answer(500, null));
    await expect(getAsset('as-1')).rejects.toMatchObject({ muxStatus: 500 });
    fetchMock.mockResolvedValueOnce(answer(429, {}));
    await expect(listAssets({ cursor: 'c1' })).rejects.toThrow(/GET \/video\/v1\/assets failed \(429\)$/);
  });

  it('deletes one, counting a video already gone as deleted', async () => {
    fetchMock.mockResolvedValueOnce(answer(204, null));
    expect(await deleteAsset('as-1')).toBe(true);
    expect(sent()).toMatchObject({ url: `${BASE}/video/v1/assets/as-1`, method: 'DELETE' });
    fetchMock.mockResolvedValueOnce(answer(404, null));
    expect(await deleteAsset('as-1')).toBe(true);
    fetchMock.mockResolvedValueOnce(answer(500, null));
    await expect(deleteAsset('as-1')).rejects.toMatchObject({ muxStatus: 500 });
  });

  it('lists a page of 100 at a time, with the cursor to the next', async () => {
    fetchMock.mockResolvedValueOnce(ok([{ id: 'as-1' }], { next_cursor: 'c2' }));
    expect(await listAssets()).toEqual({ assets: [{ id: 'as-1' }], nextCursor: 'c2' });
    expect(sent().url).toBe(`${BASE}/video/v1/assets?limit=100`);
    fetchMock.mockResolvedValueOnce(ok([], { next_cursor: null }));
    expect(await listAssets({ cursor: 'c2' })).toEqual({ assets: [], nextCursor: null });
    expect(sent(1).url).toBe(`${BASE}/video/v1/assets?limit=100&cursor=c2`);
  });

  it('uploads a whole file for the seed: a direct upload, one PUT, then waits for the video', async () => {
    fetchMock
      .mockResolvedValueOnce(ok({ id: 'up-1', url: UPLOAD_URL }))
      .mockResolvedValueOnce(answer(200, null))
      .mockResolvedValueOnce(ok({ id: 'up-1', status: 'waiting' }))
      .mockResolvedValueOnce(ok({ id: 'up-1', status: 'asset_created', asset_id: 'as-9' }))
      .mockResolvedValueOnce(ok({ id: 'as-9', status: 'preparing' }));
    const buffer = Buffer.from('movie');
    expect(await uploadFile({ buffer, passthrough: 'photo-9', pollMs: 1 })).toEqual({ id: 'as-9', status: 'preparing' });
    expect(sent().json).toMatchObject({ cors_origin: '*', new_asset_settings: { passthrough: 'photo-9' } });
    expect(sent(1)).toMatchObject({ url: UPLOAD_URL, method: 'PUT', body: buffer, headers: { 'Content-Type': 'video/mp4' } });
    expect(sent(4).url).toBe(`${BASE}/video/v1/assets/as-9`);
  });

  it('gives up on a seed upload Mux refused, or never made a video of', async () => {
    fetchMock.mockResolvedValueOnce(ok({ id: 'up-1', url: UPLOAD_URL })).mockResolvedValueOnce(answer(200, null)).mockResolvedValueOnce(ok({ status: 'errored' }));
    await expect(uploadFile({ buffer: Buffer.from('x'), pollMs: 1 })).rejects.toThrow(/errored/);
    fetchMock.mockReset();
    fetchMock.mockResolvedValueOnce(ok({ id: 'up-1', url: UPLOAD_URL })).mockResolvedValueOnce(answer(200, null)).mockResolvedValue(ok({ status: 'waiting' }));
    await expect(uploadFile({ buffer: Buffer.from('x'), waitMs: 5, pollMs: 1 })).rejects.toThrow(/in time/);
  });
});

describe('the one-off set-up', () => {
  it('makes a signing key', async () => {
    fetchMock.mockResolvedValueOnce(answer(201, { data: { id: 'key-1', private_key: 'cGVt' } }));
    expect(await createSigningKey()).toEqual({ id: 'key-1', pem: 'cGVt' });
    expect(sent()).toMatchObject({ url: `${BASE}/system/v1/signing-keys`, method: 'POST' });
  });
});
