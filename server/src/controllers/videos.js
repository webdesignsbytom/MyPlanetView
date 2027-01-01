// First Class videos, kept in Mux (docs/API.md "Videos"): starting an upload (the browser
// sends the file straight to Mux, resumably), saving it as a video on the map, and Mux's
// notices. Mux converts every video, so every browser plays it.
import crypto from 'node:crypto';
import { DOMAINS, EVENT_MESSAGES, sendDataResponse, sendMessageResponse } from '../utils/responses/responses.js';
import { logEvent } from '../utils/events/logEvent.js';
import { createPhotoEvent } from '../event/travelUtils.js';
import { canEdit } from '../utils/access.js';
import { CAPTION_MAX, isUuid, parseDateTime } from '../utils/travelValidation.js';
import { photoDay } from '../utils/photoDay.js';
import { sanitizeText } from '../utils/sanitize.js';
import { VIDEO_MAX_SECONDS } from '../utils/constants/plans.js';
import { VIDEO_CONTENT_TYPES, VIDEO_MAX_BYTES } from '../utils/constants/mediaConstants.js';
import {
  LOCKED_MAP_MESSAGE,
  VIDEO_MESSAGES,
  checkVideoAllowed,
  checkVideoCap,
  countryCapDetails,
  limitDetails,
} from '../utils/planLimits.js';
import {
  readUploadTicket,
  signUploadTicket,
  signedPlaybackIdOf,
  verifyStreamWebhook,
  videoSizeOf,
  videoStateFrom,
  videoTooLong,
} from '../utils/streamTokens.js';
import { STREAM_NOT_SET_UP, streamConfig, streamEnabled } from '../services/stream/streamConfig.js';
import { createDirectUpload, deleteAsset, getAsset, getUpload } from '../services/stream/streamApi.js';
import { FRONTEND_ORIGINS } from '../utils/config.js';
import { VIDEO_UPLOAD_HOURS, applyStreamNotice } from '../services/stream/videos.js';
import { loadMapPlan } from '../services/travel/plans.js';
import { countPhotosInCountry, createPhotoInDB, findPhotoById, findPhotoDetail } from '../domain/photos.js';
import { countryNameOf, parseOptionalCountry } from './helpers/countries.js';
import { placeOnMap } from '../utils/ukNations.js';
import { badRequest, conflict, denyUnless, forbidden, handler, loadUploadTarget, notFound, reply } from './helpers/travel.js';
import { ServiceErrorEvent } from '../event/errorUtils.js';
import { reportMuxRefusal } from '../services/system/muxAlerts.js';
import { runAfterResponse } from '../utils/background.js';
import { photoDetailView } from './helpers/views.js';
import { HOUR_MS } from '../utils/time.js';
import { signingSecret } from '../utils/signingSecret.js';

const D = DOMAINS.photos;

export const VIDEO_UPLOAD_MESSAGES = Object.freeze({
  invalid: 'Send the video’s size in bytes (up to 500 MB), its type (MP4 or MOV) and its length in seconds (up to 3 minutes).',
  ticket: 'That upload has expired or wasn’t started here. Start it again.',
  notArrived: 'The video hasn’t finished uploading yet.',
  failed: 'That video couldn’t be read. Try another file.',
  // Mux failed or refused (2 Jan 2027, the browser test run's finding 50: the upload box showed
  // "Mux POST /video/v1/uploads failed (400)"): Mux's own words go in the log only
  unavailable: 'That video couldn’t be uploaded. Please try again later.',
});

const ticketSecret = () => signingSecret('');
const isDuration = (value) => Number.isInteger(value) && value >= 1 && value <= VIDEO_MAX_SECONDS;
// Mux takes the upload from one origin only: the page's own, when it's one of the site's
const uploadOrigin = (req) => {
  const origin = req.get('Origin');
  return origin && FRONTEND_ORIGINS.includes(origin) ? origin : (FRONTEND_ORIGINS[0] ?? '*');
};

/** The map (or trip) and the owner's plan, as a photo upload checks them; null when a reply was sent. */
async function videoTarget(req, res, mapId, tripId) {
  if (tripId && !isUuid(tripId)) {
    notFound(req, res, D, EVENT_MESSAGES.tripNotFound);
    return null;
  }
  const { map, role } = await loadUploadTarget(req, mapId, tripId);
  if (denyUnless(req, res, D, role, canEdit, EVENT_MESSAGES.mapNotFound)) return null;
  const mapPlan = await loadMapPlan(map.id);
  if (!mapPlan) {
    notFound(req, res, D, EVENT_MESSAGES.mapNotFound);
    return null;
  }
  if (mapPlan.locked) {
    forbidden(req, res, D, LOCKED_MAP_MESSAGE);
    return null;
  }
  const notAllowed = checkVideoAllowed(mapPlan.plan);
  if (notAllowed) {
    forbidden(req, res, D, notAllowed, limitDetails('videos'));
    return null;
  }
  return { map, mapPlan };
}

// Mux makes the video a moment after the file's last piece arrives, and the browser saves
// at once: a save asks again a few times before saying the upload hasn't finished
const UPLOAD_CHECKS = 5;
const UPLOAD_CHECK_MS = 750;
const pause = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

/** The upload, once it's no longer waiting for its file (or after the last check); null when Mux has none. */
async function finishedUpload(uploadId) {
  let upload = null;
  for (let check = 1; check <= UPLOAD_CHECKS; check += 1) {
    upload = await getUpload(uploadId);
    if (!upload || upload.status !== 'waiting' || check === UPLOAD_CHECKS) return upload;
    await pause(UPLOAD_CHECK_MS);
  }
  return upload;
}

/**
 * `ask()`'s answer from Mux; when Mux fails, a 502 with the plain `unavailable` message (Mux's own
 * words, its API path, status and reason, kept for the log alone; finding 50) and null. Mux's own
 * refusal is reported after the reply too: the audit log, and a warning to the admins at most once
 * in 6 hours (2 Jan 2027, the browser test run's finding 49: Mux's account was full and nothing
 * told an admin).
 */
async function fromMux(req, res, label, ask) {
  try {
    return await ask();
  } catch (err) {
    const why = err?.muxReason ? `: ${err.muxReason}` : '';
    reply(res, new ServiceErrorEvent(req.user, D, VIDEO_UPLOAD_MESSAGES.unavailable, `${label} failed: ${err?.message}${why}`));
    runAfterResponse(reportMuxRefusal(label, err));
    return null;
  }
}

const videoLimits = async (planId, countryCode) => ({
  planId,
  kind: 'VIDEO',
  countryName: countryCode ? await countryNameOf(countryCode) : null,
});

// POST /maps/:mapId/videos/upload { bytes, contentType, durationS, tripId?, countryCode? }
// -> { photoId, uploadUrl, ticket, expiresAt }: the browser sends the file to `uploadUrl`
// (in pieces, resumable, no credentials), then saves it with the ticket
export const startVideoUploadHandler = handler(D, 'Start video upload', async (req, res) => {
  if (!streamEnabled()) return sendMessageResponse(res, 503, STREAM_NOT_SET_UP);
  const body = req.body || {};
  const tripId = body.tripId || null;
  const target = await videoTarget(req, res, req.params.mapId, tripId);
  if (!target) return undefined;

  if (
    !Number.isSafeInteger(body.bytes) ||
    body.bytes <= 0 ||
    !VIDEO_CONTENT_TYPES.includes(body.contentType) ||
    !isDuration(body.durationS)
  ) {
    if (Number.isSafeInteger(body.bytes) && body.bytes > VIDEO_MAX_BYTES) return sendMessageResponse(res, 413, EVENT_MESSAGES.photoTooLarge);
    if (body.durationS !== undefined && Number.isInteger(body.durationS) && body.durationS > VIDEO_MAX_SECONDS) {
      return badRequest(req, res, D, VIDEO_MESSAGES.duration);
    }
    return badRequest(req, res, D, VIDEO_UPLOAD_MESSAGES.invalid);
  }
  if (body.bytes > VIDEO_MAX_BYTES) return sendMessageResponse(res, 413, EVENT_MESSAGES.photoTooLarge);

  const hint = await parseOptionalCountry(body.countryCode);
  if (!hint.ok) return badRequest(req, res, D, EVENT_MESSAGES.countryNotFound);
  if (hint.value) {
    const count = await countPhotosInCountry(target.map.id, placeOnMap(hint.value, target.map.splitUk), undefined, 'VIDEO');
    const full = checkVideoCap({ count, ...(await videoLimits(target.mapPlan.plan, hint.value)) });
    if (full) return conflict(req, res, D, full, countryCapDetails({ count, planId: target.mapPlan.plan, kind: 'VIDEO' }));
  }

  const photoId = crypto.randomUUID();
  const expiresAt = new Date(Date.now() + VIDEO_UPLOAD_HOURS * HOUR_MS);
  // Mux's video carries the photo id, for anyone looking at the account
  const upload = await fromMux(req, res, 'Start video upload', () =>
    createDirectUpload({
      passthrough: photoId,
      corsOrigin: uploadOrigin(req),
      timeoutS: VIDEO_UPLOAD_HOURS * 60 * 60,
    })
  );
  if (!upload) return undefined;
  const { uploadId, uploadUrl } = upload;
  const ticket = signUploadTicket(
    { photoId, uploadId, mapId: target.map.id, tripId, userId: req.user.id, bytes: body.bytes, durationS: body.durationS },
    { secret: ticketSecret(), expiresAt }
  );
  return sendDataResponse(res, 200, { photoId, uploadUrl, ticket, expiresAt });
});

// POST /maps/:mapId/videos { ticket, countryCode?, caption?, takenAt? } -> 201 { photo, newPlace }:
// the upload, checked with Mux, saved as a video (PROCESSING until Mux has converted it)
export const saveVideoHandler = handler(D, 'Save video', async (req, res) => {
  if (!streamEnabled()) return sendMessageResponse(res, 503, STREAM_NOT_SET_UP);
  const body = req.body || {};
  const ticket = readUploadTicket(body.ticket, { secret: ticketSecret() });
  if (!ticket || ticket.mapId !== req.params.mapId || ticket.userId !== req.user.id) {
    return badRequest(req, res, D, VIDEO_UPLOAD_MESSAGES.ticket);
  }
  const target = await videoTarget(req, res, ticket.mapId, ticket.tripId);
  if (!target) return undefined;
  if (await findPhotoById(ticket.photoId)) return conflict(req, res, D, EVENT_MESSAGES.photoAlreadySaved);

  const country = await parseOptionalCountry(body.countryCode);
  if (!country.ok) return badRequest(req, res, D, EVENT_MESSAGES.countryNotFound);
  const takenAt = parseDateTime(body.takenAt);
  if (!takenAt.ok) return badRequest(req, res, D, EVENT_MESSAGES.invalidDate);

  // The upload, and its video once Mux has made one (an upload that failed, was cancelled or timed
  // out has none)
  const muxAnswer = await fromMux(req, res, 'Save video', async () => {
    const found = await finishedUpload(ticket.uploadId);
    return { upload: found, video: found?.asset_id ? await getAsset(found.asset_id) : null };
  });
  if (!muxAnswer) return undefined;
  const { upload, video } = muxAnswer;
  if (!upload) return badRequest(req, res, D, VIDEO_UPLOAD_MESSAGES.notArrived);
  // Mux hasn't taken the file yet: 409 with `waiting`, so the browser asks again with the same
  // ticket, not sending the whole video again (1 Jan 2027)
  if (upload.status === 'waiting') return conflict(req, res, D, VIDEO_UPLOAD_MESSAGES.notArrived, { waiting: true });
  if (!video) return badRequest(req, res, D, VIDEO_UPLOAD_MESSAGES.failed);
  const playbackId = signedPlaybackIdOf(video);
  if (videoTooLong(video) || videoStateFrom(video) === 'FAILED' || !playbackId) {
    await deleteAsset(video.id).catch(() => {});
    return badRequest(req, res, D, videoTooLong(video) ? VIDEO_MESSAGES.duration : VIDEO_UPLOAD_MESSAGES.failed);
  }

  // As the map keeps places: a UK nation is the UK on a map that doesn't split it
  const countryCode = country.value ? placeOnMap(country.value, target.map.splitUk) : null;
  const size = videoSizeOf(video);
  const saved = await createPhotoInDB({
    photo: {
      id: ticket.photoId,
      mapId: target.map.id,
      uploaderId: req.user.id,
      tripId: ticket.tripId ?? null,
      kind: 'VIDEO',
      durationS: Number(video.duration) > 0 ? Math.min(600, Math.ceil(Number(video.duration))) : ticket.durationS,
      streamUid: video.id,
      streamPlaybackId: playbackId,
      videoState: videoStateFrom(video),
      // Mux says nothing of a video's size: the upload's counts
      videoBytes: ticket.bytes,
      countryCode,
      caption: sanitizeText(body.caption, { maxLength: CAPTION_MAX }),
      takenAt: takenAt.value ?? null,
      latitude: null,
      longitude: null,
      width: size?.width ?? 1920,
      height: size?.height ?? 1080,
    },
    variants: [],
    landmarkMatches: [],
    // The country's 20 videos and the storage safety net, inside the save's transaction
    limits: await videoLimits(target.mapPlan.plan, countryCode),
    // Its country's first visit, the day it was recorded where that's earlier (an MP4's time is UTC)
    firstVisitDay: photoDay({ takenAt: takenAt.value ?? null }),
  });
  if (saved.refused) {
    // Unless the same ticket, saved twice at once, was saved by the other request (which
    // filled the cap this one was refused at): that video is in use
    if (!(await findPhotoById(ticket.photoId))) await deleteAsset(video.id).catch(() => {});
    return conflict(req, res, D, saved.refused, saved.limit);
  }
  logEvent(createPhotoEvent({ user: req.user, action: 'Create Success', id: ticket.photoId, detail: `map=${target.map.id} kind=VIDEO`, statusCode: 201 }));
  return sendDataResponse(res, 201, { photo: await photoDetailView(await findPhotoDetail(ticket.photoId), 'OWNER'), newPlace: saved.newPlace ?? null });
});

// POST /api/videos/stream-webhook (raw body, mounted before the JSON parser): Mux's notice
// that a video is ready, or failed. Checked with the webhook's signing secret.
export const streamWebhookHandler = async (req, res) => {
  const { webhookSecret } = streamConfig();
  if (!webhookSecret) return res.status(503).json({ status: 'error', message: STREAM_NOT_SET_UP });
  const raw = Buffer.isBuffer(req.body) ? req.body.toString('utf8') : '';
  if (!verifyStreamWebhook({ header: req.get('Mux-Signature'), body: raw, secret: webhookSecret })) {
    return res.status(400).json({ status: 'fail', message: 'Bad signature.' });
  }
  try {
    const result = await applyStreamNotice(JSON.parse(raw));
    return res.json({ received: true, updated: result.count });
  } catch (err) {
    console.error('[stream] webhook failed:', err.message);
    return res.status(500).json({ status: 'error', message: 'Webhook failed.' });
  }
};
