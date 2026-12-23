// Cloudflare Stream's API client (services/stream/streamApi.js) with a fake fetch: the address
// and token each call sends, the direct upload's tus headers and the hosts it accepts, and how
// failures and missing videos are answered. The integration tests replace the whole module, so
// this is the one test of its requests.
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

vi.mock('../src/services/stream/streamConfig.js', () => ({ streamConfig: () => ({ accountId: 'acct-1', apiToken: 'cf-token' }) }));

const { createDirectUpload, createSigningKey, deleteVideo, getVideo, listVideos, setWebhook, updateVideo, uploadFile } = await import(
  '../src/services/stream/streamApi.js'
);

const BASE = 'https://api.cloudflare.com/client/v4/accounts/acct-1/stream';
const answer = (status, body, headers = {}) => new Response(body == null ? null : JSON.stringify(body), { status, headers });
const ok = (result) => answer(200, { success: true, result });

let fetchMock;
beforeEach(() => {
  fetchMock = vi.fn();
  vi.stubGlobal('fetch', fetchMock);
});
afterEach(() => vi.unstubAllGlobals());

const sent = (n = 0) => {
  const [url, options] = fetchMock.mock.calls[n];
  return { url, ...options };
};

/** Upload-Metadata back into its keys: a value is base64, a key alone a flag. */
const readMetadata = (header) =>
  Object.fromEntries(
    header.split(',').map((pair) => {
      const [key, value] = pair.split(' ');
      return [key, value === undefined ? true : Buffer.from(value, 'base64').toString()];
    }),
  );

describe('a direct upload', () => {
  const upload = { bytes: 12345678, maxDurationSeconds: 120, name: 'Café day.mp4', expiresAt: new Date('2026-12-23T12:00:00Z') };
  const accepted = (location = 'https://upload.videodelivery.net/tus/abc123', headers = {}) =>
    answer(201, null, { location, 'stream-media-id': 'abc123', ...headers });

  it('asks Stream for a tus upload with the length, the name, the cap, signed playback and an expiry', async () => {
    fetchMock.mockResolvedValueOnce(accepted());
    expect(await createDirectUpload(upload)).toEqual({ uid: 'abc123', uploadUrl: 'https://upload.videodelivery.net/tus/abc123' });
    const call = sent();
    expect(call.url).toBe(`${BASE}?direct_user=true`);
    expect(call.method).toBe('POST');
    expect(call.headers).toMatchObject({ Authorization: 'Bearer cf-token', 'Tus-Resumable': '1.0.0', 'Upload-Length': '12345678' });
    expect(readMetadata(call.headers['Upload-Metadata'])).toEqual({
      name: 'Café day.mp4',
      maxdurationseconds: '120',
      requiresignedurls: true,
      expiry: '2026-12-23T12:00:00.000Z',
    });
  });

  it('accepts a Cloudflare Stream customer host too', async () => {
    fetchMock.mockResolvedValueOnce(accepted('https://customer-x1y2.cloudflarestream.com/tus/abc123'));
    expect((await createDirectUpload(upload)).uploadUrl).toBe('https://customer-x1y2.cloudflarestream.com/tus/abc123');
  });

  it('refuses a host the site’s security policy would block, or a plain http one, naming it', async () => {
    fetchMock.mockResolvedValueOnce(accepted('https://uploads.example.com/tus/abc123'));
    await expect(createDirectUpload(upload)).rejects.toMatchObject({ name: 'StreamApiError', status: 502, message: expect.stringContaining('uploads.example.com') });
    fetchMock.mockResolvedValueOnce(accepted('http://upload.videodelivery.net/tus/abc123'));
    await expect(createDirectUpload(upload)).rejects.toMatchObject({ status: 502, message: expect.stringContaining('none') });
    fetchMock.mockResolvedValueOnce(accepted('not a url'));
    await expect(createDirectUpload(upload)).rejects.toMatchObject({ status: 502 });
  });

  it('fails when Stream refuses or leaves out the upload’s address or id', async () => {
    fetchMock.mockResolvedValueOnce(answer(400, { success: false }));
    await expect(createDirectUpload(upload)).rejects.toMatchObject({ status: 400 });
    fetchMock.mockResolvedValueOnce(answer(201, null, { 'stream-media-id': 'abc123' }));
    await expect(createDirectUpload(upload)).rejects.toMatchObject({ status: 201 });
    fetchMock.mockResolvedValueOnce(answer(201, null, { location: 'https://upload.videodelivery.net/tus/abc123' }));
    await expect(createDirectUpload(upload)).rejects.toThrow('Stream direct upload failed (201)');
  });
});

describe('a video', () => {
  it('reads one by its id, null when Stream has no such video', async () => {
    fetchMock.mockResolvedValueOnce(ok({ uid: 'v/1', readyToStream: true }));
    expect(await getVideo('v/1')).toEqual({ uid: 'v/1', readyToStream: true });
    expect(sent()).toMatchObject({ url: `${BASE}/v%2F1`, method: 'GET', headers: { Authorization: 'Bearer cf-token' } });

    fetchMock.mockResolvedValueOnce(answer(404, { success: false }));
    expect(await getVideo('gone')).toBeNull();
  });

  it('fails on a refusal, or an answer that says it didn’t work', async () => {
    fetchMock.mockResolvedValueOnce(answer(500, { success: false }));
    await expect(getVideo('v1')).rejects.toMatchObject({ name: 'StreamApiError', status: 500, message: 'Stream GET /v1 failed (500)' });
    fetchMock.mockResolvedValueOnce(answer(200, { success: false, errors: [{ message: 'nope' }] }));
    await expect(getVideo('v1')).rejects.toMatchObject({ status: 200 });
    fetchMock.mockResolvedValueOnce(new Response('not json', { status: 502 }));
    await expect(getVideo('v1')).rejects.toMatchObject({ status: 502 });
  });

  it('sets its meta and keeps it needing signed links', async () => {
    fetchMock.mockResolvedValueOnce(ok({ uid: 'v1' }));
    await updateVideo('v1', { meta: { mapId: 'm1' } });
    const call = sent();
    expect(call).toMatchObject({ url: `${BASE}/v1`, method: 'POST', headers: { Authorization: 'Bearer cf-token', 'Content-Type': 'application/json' } });
    expect(JSON.parse(call.body)).toEqual({ meta: { mapId: 'm1' }, requireSignedURLs: true });
  });

  it('deletes one, counting a video already gone as deleted', async () => {
    fetchMock.mockResolvedValueOnce(answer(200, { success: true }));
    expect(await deleteVideo('v1')).toBe(true);
    expect(sent()).toMatchObject({ url: `${BASE}/v1`, method: 'DELETE' });
    fetchMock.mockResolvedValueOnce(answer(404, null));
    expect(await deleteVideo('v1')).toBe(true);
    fetchMock.mockResolvedValueOnce(answer(503, null));
    await expect(deleteVideo('v1')).rejects.toMatchObject({ status: 503, message: 'Stream DELETE failed (503)' });
  });

  it('lists the videos made before a time, newest first, and none when Stream sends none', async () => {
    fetchMock.mockResolvedValueOnce(ok([{ uid: 'a' }, { uid: 'b' }]));
    expect(await listVideos({ before: new Date('2026-12-01T00:00:00Z') })).toEqual([{ uid: 'a' }, { uid: 'b' }]);
    expect(sent().url).toBe(`${BASE}?asc=false&before=2026-12-01T00%3A00%3A00.000Z`);
    fetchMock.mockResolvedValueOnce(ok(null));
    expect(await listVideos({ before: new Date() })).toEqual([]);
  });

  it('uploads a whole file as a form, for the seed', async () => {
    fetchMock.mockResolvedValueOnce(ok({ uid: 'seeded' }));
    expect(await uploadFile({ buffer: Buffer.from('fake video'), name: 'sea.mp4' })).toEqual({ uid: 'seeded' });
    const call = sent();
    expect(call).toMatchObject({ url: BASE, method: 'POST' });
    const file = call.body.get('file');
    expect(file.name).toBe('sea.mp4');
    expect(file.type).toBe('video/mp4');
    expect(await file.text()).toBe('fake video');
  });
});

describe('the one-off set-up', () => {
  it('makes a signing key', async () => {
    fetchMock.mockResolvedValueOnce(ok({ id: 'key-1', pem: 'cGVt' }));
    expect(await createSigningKey()).toEqual({ id: 'key-1', pem: 'cGVt' });
    expect(sent()).toMatchObject({ url: `${BASE}/keys`, method: 'POST' });
  });

  it('sets where Stream sends its notices', async () => {
    fetchMock.mockResolvedValueOnce(ok({ notificationUrl: 'https://api.example.test/hook', secret: 's' }));
    await setWebhook('https://api.example.test/hook');
    const call = sent();
    expect(call).toMatchObject({ url: `${BASE}/webhook`, method: 'PUT', headers: { 'Content-Type': 'application/json' } });
    expect(JSON.parse(call.body)).toEqual({ notificationUrl: 'https://api.example.test/hook' });
  });
});
