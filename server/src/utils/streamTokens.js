// Mux video, the parts that need no network (docs/API.md "Videos"): signed playback and
// thumbnail tokens made locally with the environment's signing key (no API call per view),
// the playback and thumbnail URLs, checking a webhook's signature, a video's state, and the
// upload ticket that ties a finished upload to the map it was started for. Pure.
import crypto from 'node:crypto';
import { VIDEO_MAX_SECONDS } from './constants/plans.js';

const base64url = (input) => Buffer.from(input).toString('base64url');

/**
 * A signed token for one video, valid until `expiresAt` (a Date): an RS256 JWT with the
 * signing key's id as `kid`, the playback id as `sub` and `aud` naming what it opens ('v'
 * the video, 't' a thumbnail). A thumbnail's options (`claims`: time, height) go in the
 * token, as a signed link takes none in its query.
 */
export function signStreamToken({ playbackId, keyId, pemBase64, expiresAt, audience = 'v', claims = {} }) {
  const header = { alg: 'RS256', typ: 'JWT', kid: keyId };
  const payload = { sub: playbackId, aud: audience, exp: Math.floor(expiresAt.getTime() / 1000), kid: keyId, ...claims };
  const body = `${base64url(JSON.stringify(header))}.${base64url(JSON.stringify(payload))}`;
  const pem = Buffer.from(pemBase64, 'base64').toString('utf8');
  const signature = crypto.createSign('RSA-SHA256').update(body).sign(pem);
  return `${body}.${signature.toString('base64url')}`;
}

/**
 * A video's playback and thumbnail URLs, each with its own token from `sign(audience,
 * claims)`; the playback one is signed only when read.
 */
export function streamUrls({ playbackId, sign }) {
  const id = encodeURIComponent(playbackId);
  return {
    get hls() {
      return `https://stream.mux.com/${id}.m3u8?token=${sign('v')}`;
    },
    thumbnail: (height) => `https://image.mux.com/${id}/thumbnail.jpg?token=${sign('t', { time: 1, height })}`,
  };
}

/**
 * Mux's webhook header, `Mux-Signature: t=<unix>,v1=<hex>`, where v1 is the HMAC-SHA256 of
 * `<t>.<raw body>` with the webhook's signing secret. Notices older than 5 minutes are
 * refused (a replayed one). -> true or false
 */
export function verifyStreamWebhook({ header, body, secret, now = Date.now(), toleranceS = 300 }) {
  if (typeof header !== 'string' || !secret) return false;
  const parts = Object.fromEntries(header.split(',').map((p) => p.trim().split('=')));
  const time = Number(parts.t);
  if (!Number.isFinite(time) || !/^[0-9a-f]{64}$/.test(parts.v1 ?? '')) return false;
  if (Math.abs(now / 1000 - time) > toleranceS) return false;
  const expected = crypto.createHmac('sha256', secret).update(`${parts.t}.${body}`).digest();
  const given = Buffer.from(parts.v1, 'hex');
  return given.length === expected.length && crypto.timingSafeEqual(given, expected);
}

// Mux takes a video of any length: one it measures as over the limit (1 s over, for
// rounding) has failed, as the browser's reading of the length is trusted until then
export const videoTooLong = (video) => Number(video?.duration) > VIDEO_MAX_SECONDS + 1;

/** Our state for a Mux video: READY when it plays, FAILED on an error or when too long, else PROCESSING. */
export function videoStateFrom(video) {
  if (video?.status === 'errored' || videoTooLong(video)) return 'FAILED';
  if (video?.status === 'ready') return 'READY';
  return 'PROCESSING';
}

/** The video's signed playback id (the one its links use), or null. */
export const signedPlaybackIdOf = (video) =>
  (Array.isArray(video?.playback_ids) ? video.playback_ids : []).find((p) => p?.policy === 'signed')?.id ?? null;

/** The video's width and height, from its video track, or null. */
export function videoSizeOf(video) {
  const track = (Array.isArray(video?.tracks) ? video.tracks : []).find((t) => t?.type === 'video');
  const width = Number(track?.max_width);
  const height = Number(track?.max_height);
  return width > 0 && height > 0 ? { width, height } : null;
}

// ── Upload tickets ───────────────────────────────────────────────────────────
// Starting an upload answers a ticket naming the video, the map, the person and the
// photo id it will have; saving needs it back, so a finished upload can only be saved
// where it was started, by whoever started it, before it expires.

const ticketMac = (payload, secret) => crypto.createHmac('sha256', `video-ticket:${secret}`).update(payload).digest('base64url');

export function signUploadTicket(fields, { secret, expiresAt }) {
  const payload = base64url(JSON.stringify({ ...fields, exp: expiresAt.getTime() }));
  return `${payload}.${ticketMac(payload, secret)}`;
}

/** -> the ticket's fields, or null when it's forged, broken or expired. */
export function readUploadTicket(ticket, { secret, now = Date.now() }) {
  if (typeof ticket !== 'string' || !secret) return null;
  const [payload, mac] = ticket.split('.');
  if (!payload || !mac) return null;
  const expected = Buffer.from(ticketMac(payload, secret));
  const given = Buffer.from(mac);
  if (given.length !== expected.length || !crypto.timingSafeEqual(given, expected)) return null;
  let fields;
  try {
    fields = JSON.parse(Buffer.from(payload, 'base64url').toString('utf8'));
  } catch {
    return null;
  }
  if (!Number.isFinite(fields?.exp) || fields.exp < now) return null;
  return fields;
}
