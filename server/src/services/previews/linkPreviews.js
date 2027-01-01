// Link previews (docs/API.md "Link previews"; docs/FEATURE-PLAN.md "Sharing links"; 29 Nov 2026,
// the user's wish): what a share link's preview shows, read as someone signed out sees its page,
// and the page a link-preview bot is answered: the site's app shell with the link's own title,
// description and picture (utils/linkPreviews.js). The picture is previewImage.js's.
import { FRONTEND_ORIGINS } from '../../utils/config.js';
import { FrontendUrl } from '../../utils/constants/siteConstants.js';
import { REGION_PARENT } from '../../utils/regionPlaces.js';
import { VS_LIMITS } from '../../utils/vs.js';
import { showablePhotoIds } from '../../utils/photoShows.js';
import { previewHead, previewImagePath, previewPage, previewVersion, previewWords, withPreviewHead } from '../../utils/linkPreviews.js';
import { countryNameOf } from '../../controllers/helpers/countries.js';
import { loadMapStats } from '../../controllers/helpers/views.js';
import { findVisibleShowPhotoIds } from '../../domain/photoShows.js';
import {
  findChallengeForPreview,
  findEntriesForPreview,
  findGuessGameForPreview,
  findPostcardForPreview,
  findSharedForPreview,
  findShowForPreview,
  findVisitedPlaceCodes,
  findVsGroupForPreview,
} from '../../domain/previews.js';
import { MINUTE_MS } from '../../utils/time.js';
import { toDateOnly } from '../../utils/dates.js';

const siteOrigin = () => (FRONTEND_ORIGINS[0] ?? FrontendUrl).replace(/\/+$/, '');
const apiOrigin = () => (process.env.BETTER_AUTH_URL || siteOrigin()).replace(/\/+$/, '');
const firstName = (name) => String(name || '').trim().split(/\s+/)[0] || null;

// A region (Hawaii) is drawn as part of its country, so it colours its country too
const withParents = (codes) => [...new Set(codes.flatMap((code) => (REGION_PARENT[code] ? [code, REGION_PARENT[code]] : [code])))].sort();

async function sharedPreview(lookup) {
  const found = await findSharedForPreview(lookup);
  if (!found) return null;
  const { row } = found;
  if (found.kind === 'map') {
    const [stats, visited] = await Promise.all([loadMapStats(row.id, 'VIEWER'), findVisitedPlaceCodes(row.id)]);
    return {
      kind: 'map',
      id: row.id,
      facts: { kind: 'map', name: row.name, countries: stats.countries, continents: stats.continents, photos: stats.photos },
      highlight: withParents(visited),
    };
  }
  const codes = [...new Set(row.stops.map((stop) => stop.countryCode).filter(Boolean))];
  return {
    kind: 'trip',
    id: row.id,
    facts: { kind: 'trip', title: row.title, startDate: toDateOnly(row.startDate), endDate: toDateOnly(row.endDate), placeNames: await Promise.all(codes.map(countryNameOf)) },
    highlight: withParents(codes),
  };
}

async function groupPreview(kind, lookup) {
  const row = kind === 'challenge' ? await findChallengeForPreview(lookup) : await findVsGroupForPreview(lookup);
  if (!row) return null;
  const { memberCount, starterName } = await findEntriesForPreview(kind, row.id, row.createdById);
  const facts =
    kind === 'challenge'
      ? { kind, title: row.title, startsOn: toDateOnly(row.startsOn), endsOn: toDateOnly(row.endsOn), memberCount, startedBy: firstName(starterName) }
      : { kind, title: row.title, memberCount, memberLimit: VS_LIMITS.members, startedBy: firstName(starterName) };
  return { kind, id: row.id, facts, highlight: [] };
}

async function showPreview(lookup) {
  const row = await findShowForPreview(lookup);
  if (!row) return null;
  // As whoever opens the link counts them: never hidden photos, nor videos not yet ready
  const photoCount = showablePhotoIds(row.photoIds, await findVisibleShowPhotoIds(row.mapId, row.photoIds)).length;
  return { kind: 'show', id: row.id, facts: { kind: 'show', title: row.title, photoCount }, highlight: [] };
}

async function postcardPreview(lookup) {
  const row = await findPostcardForPreview(lookup);
  if (!row) return null;
  return {
    kind: 'postcard',
    id: row.id,
    facts: { kind: 'postcard', placeName: await countryNameOf(row.countryCode), fromName: row.fromName || null },
    highlight: withParents([row.countryCode]),
  };
}

async function guessPreview(lookup) {
  const row = await findGuessGameForPreview(lookup);
  if (!row) return null;
  return { kind: 'guess', id: row.id, facts: { kind: 'guess', title: row.title, rounds: row.photoIds.length, mapName: row.map?.name ?? '' }, highlight: [] };
}

/**
 * A preview, by a link's code (`kind` the link's: shared, challenge, vs, show, postcard, guess)
 * or by its id (`kind` the preview's: map, trip, challenge…): `{ kind, id, facts, highlight }`,
 * or null when there's nothing to show (no such link, or a map or trip whose link is off).
 */
export async function loadPreview({ kind, code = null, id = null }) {
  const lookup = code ? { code } : { id, kind };
  switch (kind) {
    case 'shared':
    case 'map':
    case 'trip':
      return sharedPreview(lookup);
    case 'challenge':
    case 'vs':
      return groupPreview(kind, lookup);
    case 'show':
      return showPreview(lookup);
    case 'postcard':
      return postcardPreview(lookup);
    case 'guess':
      return guessPreview(lookup);
    default:
      return null;
  }
}

/** A preview's version: what its picture shows (utils/linkPreviews.js previewVersion). */
export const versionOf = (preview) => previewVersion({ facts: preview.facts, highlight: preview.highlight });

// The site's app shell, read from the site and kept ten minutes, so a person sent the
// preview by mistake still gets the working page; without it, a page of the preview's own
const SHELL_TTL_MS = 10 * MINUTE_MS;
const SHELL_TIMEOUT_MS = 2500;
let shell = { at: 0, html: null };

export async function appShell() {
  const now = Date.now();
  if (shell.html && now - shell.at < SHELL_TTL_MS) return shell.html;
  try {
    const response = await fetch(`${siteOrigin()}/app-shell.html`, { signal: AbortSignal.timeout(SHELL_TIMEOUT_MS) });
    const html = response.ok ? await response.text() : null;
    if (html && /<\/head>/i.test(html)) shell = { at: now, html };
  } catch {
    // Not reachable: the last copy, or a page of the preview's own
  }
  return shell.html;
}

/** Forget the app shell read (the tests). */
export const forgetAppShell = () => {
  shell = { at: 0, html: null };
};

/**
 * The page for a link-preview bot: `parsed` utils/linkPreviews.js parsePreviewPath's, `preview`
 * one already loaded (the rate limit's check). -> HTML, or null when there's nothing to show.
 */
export async function previewPageFor(parsed, preview = undefined) {
  const found = preview === undefined ? await loadPreview({ kind: parsed.kind, code: parsed.code }) : preview;
  if (!found) return null;
  const words = previewWords(found.facts);
  const image = `${apiOrigin()}${previewImagePath({ kind: found.kind, id: found.id, version: versionOf(found) }, process.env.BETTER_AUTH_SECRET)}`;
  const url = `${siteOrigin()}${parsed.path}`;
  const head = previewHead({ words, url, image });
  return withPreviewHead(await appShell(), head) ?? previewPage({ head, url, words });
}
