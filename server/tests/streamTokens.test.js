import crypto from 'node:crypto';
import { describe, it, expect, vi } from 'vitest';
import {
  readUploadTicket,
  signStreamToken,
  signUploadTicket,
  streamUrls,
  signedPlaybackIdOf,
  verifyStreamWebhook,
  videoSizeOf,
  videoStateFrom,
  videoTooLong,
} from '../src/utils/streamTokens.js';

const { privateKey, publicKey } = crypto.generateKeyPairSync('rsa', { modulusLength: 2048 });
const pemBase64 = Buffer.from(privateKey.export({ type: 'pkcs8', format: 'pem' })).toString('base64');

describe('Mux playback tokens', () => {
  const expiresAt = new Date('2027-01-01T02:00:00Z');
  const parts = (token) => token.split('.').map((part, i) => (i < 2 ? JSON.parse(Buffer.from(part, 'base64url')) : part));

  it('are RS256 JWTs for one playback id, checkable with the signing key', () => {
    const token = signStreamToken({ playbackId: 'pb123', keyId: 'key-1', pemBase64, expiresAt });
    const [header, payload] = parts(token);
    expect(header).toEqual({ alg: 'RS256', typ: 'JWT', kid: 'key-1' });
    expect(payload).toEqual({ sub: 'pb123', aud: 'v', exp: expiresAt.getTime() / 1000, kid: 'key-1' });
    const [h, p, signature] = token.split('.');
    expect(crypto.createVerify('RSA-SHA256').update(`${h}.${p}`).verify(publicKey, Buffer.from(signature, 'base64url'))).toBe(true);
  });

  it('carry a thumbnail’s options inside, as a signed link takes none in its query', () => {
    const token = signStreamToken({ playbackId: 'pb123', keyId: 'key-1', pemBase64, expiresAt, audience: 't', claims: { time: 1, height: 400 } });
    expect(parts(token)[1]).toMatchObject({ sub: 'pb123', aud: 't', time: 1, height: 400 });
  });

  it('make the playback link only when it’s read, and a thumbnail link per size', () => {
    const sign = vi.fn((audience, claims) => `${audience}${claims?.height ?? ''}`);
    const urls = streamUrls({ playbackId: 'pb123', sign });
    expect(sign).not.toHaveBeenCalled();
    expect(urls.hls).toBe('https://stream.mux.com/pb123.m3u8?token=v');
    expect(urls.thumbnail(400)).toBe('https://image.mux.com/pb123/thumbnail.jpg?token=t400');
    expect(sign).toHaveBeenLastCalledWith('t', { time: 1, height: 400 });
  });
});

describe('Mux webhooks', () => {
  const secret = 'shh';
  const sign = (body, time) => `t=${time},v1=${crypto.createHmac('sha256', secret).update(`${time}.${body}`).digest('hex')}`;
  const now = 1_800_000_000_000;

  it('take a fresh notice with the right signature only', () => {
    const body = '{"type":"video.asset.ready"}';
    const time = now / 1000;
    expect(verifyStreamWebhook({ header: sign(body, time), body, secret, now })).toBe(true);
    expect(verifyStreamWebhook({ header: sign(body, time), body: '{"type":"other"}', secret, now })).toBe(false);
    expect(verifyStreamWebhook({ header: sign(body, time - 600), body, secret, now })).toBe(false);
    expect(verifyStreamWebhook({ header: 'nonsense', body, secret, now })).toBe(false);
    expect(verifyStreamWebhook({ header: sign(body, time), body, secret: '', now })).toBe(false);
  });
});

describe('Mux videos', () => {
  it('give a video’s state: failed on an error or when too long', () => {
    expect(videoStateFrom({ status: 'ready', duration: 90 })).toBe('READY');
    expect(videoStateFrom({ status: 'errored' })).toBe('FAILED');
    expect(videoStateFrom({ status: 'preparing' })).toBe('PROCESSING');
    expect(videoStateFrom({ status: 'ready', duration: 181 })).toBe('READY');
    expect(videoStateFrom({ status: 'ready', duration: 181.5 })).toBe('FAILED');
    expect(videoTooLong({ duration: 240 })).toBe(true);
    expect(videoTooLong({})).toBe(false);
  });

  it('find the signed playback id and the picture’s size', () => {
    expect(signedPlaybackIdOf({ playback_ids: [{ id: 'pub', policy: 'public' }, { id: 'sig', policy: 'signed' }] })).toBe('sig');
    expect(signedPlaybackIdOf({ playback_ids: [{ id: 'pub', policy: 'public' }] })).toBeNull();
    expect(signedPlaybackIdOf({})).toBeNull();
    expect(videoSizeOf({ tracks: [{ type: 'audio' }, { type: 'video', max_width: 1280, max_height: 720 }] })).toEqual({ width: 1280, height: 720 });
    expect(videoSizeOf({ tracks: [] })).toBeNull();
  });
});

describe('upload tickets', () => {
  const secret = 'ticket-secret';
  const fields = { photoId: 'p', uploadId: 'u', mapId: 'm', userId: 's' };

  it('come back as written until they expire, and never when changed', () => {
    const ticket = signUploadTicket(fields, { secret, expiresAt: new Date(2_000_000_000_000) });
    expect(readUploadTicket(ticket, { secret, now: 1_900_000_000_000 })).toMatchObject(fields);
    expect(readUploadTicket(ticket, { secret, now: 2_100_000_000_000 })).toBeNull();
    expect(readUploadTicket(ticket, { secret: 'other', now: 1_900_000_000_000 })).toBeNull();
    const [payload, mac] = ticket.split('.');
    const forged = Buffer.from(JSON.stringify({ ...fields, mapId: 'other', exp: 2_000_000_000_000 })).toString('base64url');
    expect(readUploadTicket(`${forged}.${mac}`, { secret, now: 1_900_000_000_000 })).toBeNull();
    expect(readUploadTicket(`${payload}`, { secret })).toBeNull();
  });
});
