// Link previews (docs/FEATURE-PLAN.md "Sharing links: one share dialog and link previews"; docs/API.md
// "Link previews"; 29 Nov 2026, the user's wish). A chat app or social site sent a share link
// fetches the page and reads its og: and twitter: tags; it never runs the page's code, and our
// share pages are drawn in the browser, so every one showed the site's own title and picture.
// The site's host sends only those bots here (client/netlify/edge-functions/link-preview.js,
// the .htaccess rule and link-preview.php the build writes), and the API answers the app shell
// with that link's own tags. Pure and tested (tests/linkPreviews.test.js).
import crypto from 'node:crypto';
import { normaliseShareCode } from './shareCodes.js';
import { BusinessName } from './constants/siteConstants.js';

// The links with a preview, each its page's address and the kind of thing it opens. Never
// invites, gifts, unsubscribe or reset links: their tokens stay out of previews.
const PREVIEW_PATHS = Object.freeze([
  [/^\/shared\/([^/]+)\/?$/, 'shared'],
  [/^\/challenges\/join\/([^/]+)\/?$/, 'challenge'],
  [/^\/travel-showdown\/join\/([^/]+)\/?$/, 'vs'],
  [/^\/show\/([^/]+)\/?$/, 'show'],
  [/^\/postcard\/([^/]+)\/?$/, 'postcard'],
  [/^\/guess\/([^/]+)\/?$/, 'guess'],
]);

/** What a preview can show (a map's and a trip's share link are both "shared"). */
export const PREVIEW_KINDS = Object.freeze(['map', 'trip', 'challenge', 'vs', 'show', 'postcard', 'guess']);

/** The picture's size, the one every site shows best. */
export const PREVIEW_IMAGE = Object.freeze({ width: 1200, height: 630 });

/**
 * A page's address -> `{ path, code, kind }` (`kind` one of PREVIEW_PATHS' own, the code
 * normalised), or null for any other page or a code that can't be one.
 */
export function parsePreviewPath(input) {
  if (typeof input !== 'string' || input.length > 200) return null;
  const path = input.split(/[?#]/)[0];
  for (const [pattern, kind] of PREVIEW_PATHS) {
    const match = pattern.exec(path);
    if (!match) continue;
    let raw;
    try {
      raw = decodeURIComponent(match[1]);
    } catch {
      return null;
    }
    const code = normaliseShareCode(raw);
    return code ? { path: path.replace(/\/$/, ''), code, kind } : null;
  }
  return null;
}

const plural = (n, one, many = `${one}s`) => `${Number(n || 0).toLocaleString('en-GB')} ${n === 1 ? one : many}`;
const DAY = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short', timeZone: 'UTC' });
const DAY_YEAR = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' });

/** "1 Jan – 31 Dec 2026", "28 Dec 2025 – 3 Jan 2026", or "" without both days. */
export function dateRangeWords(from, to) {
  const start = from ? new Date(from) : null;
  const end = to ? new Date(to) : null;
  if (!start || !end || Number.isNaN(start.getTime()) || Number.isNaN(end.getTime())) return '';
  const sameYear = start.getUTCFullYear() === end.getUTCFullYear();
  return `${(sameYear ? DAY : DAY_YEAR).format(start)} – ${DAY_YEAR.format(end)}`;
}

/** "France, Italy and 2 more" from place names, or "". */
export function placesWords(names, shown = 3) {
  const list = (names || []).filter(Boolean);
  if (list.length <= shown) return list.length > 1 ? `${list.slice(0, -1).join(', ')} and ${list.at(-1)}` : list[0] || '';
  return `${list.slice(0, shown).join(', ')} and ${list.length - shown} more`;
}

const cut = (text, max) => {
  const clean = String(text || '').replace(/\s+/g, ' ').trim();
  return clean.length > max ? `${clean.slice(0, max - 1).trimEnd()}…` : clean;
};

/**
 * What a preview says, from its facts (services/previews/linkPreviews.js `previewFacts`):
 * `{ title, description, label, detail, imageAlt }` (and `pictureTitle` where the picture's
 * title is shorter than the preview's). `label` and `detail` are the picture's small heading
 * and line under its title. Only what the link's page shows someone signed out.
 */
export function previewWords(facts) {
  switch (facts.kind) {
    case 'map': {
      const counts = [plural(facts.countries, 'country', 'countries'), plural(facts.continents, 'continent')];
      if (facts.photos) counts.push(plural(facts.photos, 'photo'));
      return {
        title: facts.name,
        description: `${counts.join(' · ')}. A travel map on ${BusinessName}.`,
        label: 'Travel map',
        detail: counts.join(' · '),
        imageAlt: `A world map with the places on ${facts.name} coloured in`,
      };
    }
    case 'trip': {
      const detail = [dateRangeWords(facts.startDate, facts.endDate), placesWords(facts.placeNames)].filter(Boolean).join(' · ');
      return {
        title: facts.title,
        description: `${detail ? `${detail}. ` : ''}A trip on ${BusinessName}.`,
        label: 'Trip',
        detail,
        imageAlt: `A world map with the places on ${facts.title} coloured in`,
      };
    }
    case 'challenge': {
      const dates = dateRangeWords(facts.startsOn, facts.endsOn);
      const people = plural(facts.memberCount, 'person', 'people');
      return {
        title: facts.startedBy ? `${facts.startedBy} challenges you: ${facts.title}` : facts.title,
        pictureTitle: facts.title,
        description: `A friends challenge on ${BusinessName}${dates ? `, ${dates}` : ''}. ${people} in the race so far: join and try to win.`,
        label: 'Friends challenge',
        detail: [facts.startedBy ? `Started by ${facts.startedBy}` : null, `${people} in the race`, dates || null].filter(Boolean).join(' · '),
        imageAlt: `A friends challenge: ${facts.title}`,
      };
    }
    case 'vs': {
      const people = `${facts.memberCount} of ${facts.memberLimit} in`;
      return {
        title: facts.startedBy ? `${facts.startedBy} wants to compare travels: ${facts.title}` : facts.title,
        pictureTitle: facts.title,
        description: `Countries, landmarks, flights and more, compared, with gold, silver and bronze for the best. ${people} so far, on ${BusinessName}.`,
        label: 'Vs mode',
        detail: `${people} · compare travels, win medals`,
        imageAlt: `A travel comparison: ${facts.title}`,
      };
    }
    case 'show':
      return {
        title: facts.title,
        description: `A slideshow of ${plural(facts.photoCount, 'photo')} on ${BusinessName}.`,
        label: 'Slideshow',
        detail: plural(facts.photoCount, 'photo'),
        imageAlt: `A slideshow: ${facts.title}`,
      };
    case 'postcard':
      return {
        title: `A postcard from ${facts.placeName}`,
        description: `${facts.fromName ? `From ${facts.fromName}, sent` : 'Sent'} with ${BusinessName}. Open it to turn it over.`,
        label: 'Postcard',
        detail: facts.fromName ? `From ${facts.fromName}` : `From ${facts.placeName}`,
        imageAlt: `A world map with ${facts.placeName} coloured in`,
      };
    case 'guess':
      return {
        title: facts.title,
        description: `Guess where ${plural(facts.rounds, 'photo')} were taken, then see where you rank. A game from ${facts.mapName} on ${BusinessName}.`,
        label: 'Guess where I was',
        detail: `${plural(facts.rounds, 'photo')} to place on the map`,
        imageAlt: `A game: guess where ${plural(facts.rounds, 'photo')} were taken`,
      };
    default:
      return null;
  }
}

/** The picture's own short words, cut to fit: `{ label, title, detail }`. */
export const pictureWords = (words) => ({
  label: cut(words.label, 40).toUpperCase(),
  title: cut(words.pictureTitle ?? words.title, 38),
  detail: cut(words.detail, 76),
});

const escapeHtml = (value) =>
  String(value ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');

/** The head tags for a link's preview: `{ title, description, imageAlt }`, `url`, `image`. */
export function previewHead({ words, url, image }) {
  const title = cut(words.title, 90);
  const description = cut(words.description, 200);
  const tags = [
    `<title>${escapeHtml(`${title} | ${BusinessName}`)}</title>`,
    `<meta name="description" content="${escapeHtml(description)}" />`,
    '<meta name="robots" content="noindex" />',
    '<meta property="og:type" content="website" />',
    `<meta property="og:site_name" content="${escapeHtml(BusinessName)}" />`,
    `<meta property="og:title" content="${escapeHtml(title)}" />`,
    `<meta property="og:description" content="${escapeHtml(description)}" />`,
    `<meta property="og:url" content="${escapeHtml(url)}" />`,
    `<meta property="og:image" content="${escapeHtml(image)}" />`,
    '<meta property="og:image:type" content="image/png" />',
    `<meta property="og:image:width" content="${PREVIEW_IMAGE.width}" />`,
    `<meta property="og:image:height" content="${PREVIEW_IMAGE.height}" />`,
    `<meta property="og:image:alt" content="${escapeHtml(words.imageAlt)}" />`,
    '<meta name="twitter:card" content="summary_large_image" />',
    `<meta name="twitter:title" content="${escapeHtml(title)}" />`,
    `<meta name="twitter:description" content="${escapeHtml(description)}" />`,
    `<meta name="twitter:image" content="${escapeHtml(image)}" />`,
    `<meta name="twitter:image:alt" content="${escapeHtml(words.imageAlt)}" />`,
  ];
  return tags.join('\n  ');
}

/**
 * The app shell with a preview's head in place of its own title, description, robots and
 * og:/twitter: tags (and any canonical link), so someone sent it by mistake still gets the
 * working page. Null when it isn't a page with a head.
 */
export function withPreviewHead(shell, head) {
  if (typeof shell !== 'string' || !/<\/head>/i.test(shell)) return null;
  const stripped = shell
    .replace(/<title\b[^>]*>[\s\S]*?<\/title>/gi, '')
    .replace(/<meta\b[^>]*\b(?:property|name)\s*=\s*["'](?:og:[^"']*|twitter:[^"']*|description|robots)["'][^>]*>/gi, '')
    .replace(/<link\b[^>]*\brel\s*=\s*["']canonical["'][^>]*>/gi, '');
  return stripped.replace(/<\/head>/i, `  ${head}\n</head>`);
}

/** A page of its own, when the app shell can't be read: the head and a link to the page. */
export const previewPage = ({ head, url, words }) =>
  `<!doctype html>\n<html lang="en-GB">\n<head>\n  <meta charset="utf-8" />\n  <meta name="viewport" content="width=device-width, initial-scale=1" />\n  ${head}\n</head>\n<body>\n  <p><a href="${escapeHtml(url)}">${escapeHtml(words.title)}</a></p>\n</body>\n</html>\n`;

/**
 * The picture's version: a short hash of what it shows, so a change makes a new address and
 * no site's copy of the old picture stays (the picture is cached a day by its address).
 */
export const previewVersion = (facts) =>
  crypto.createHash('sha256').update(JSON.stringify(facts)).digest('base64url').slice(0, 12);

/** The picture's address is signed, so nobody can probe ids or make up pictures with it. */
export const previewImageToken = ({ kind, id, version }, secret) =>
  crypto
    .createHmac('sha256', `link-preview:${secret || 'link-preview'}`)
    .update(`${kind}:${id}:${version}`)
    .digest('base64url')
    .slice(0, 32);

/** The picture's path on the API: `/api/previews/image/<kind>/<id>.png?v=&t=`. */
export const previewImagePath = ({ kind, id, version }, secret) =>
  `/api/previews/image/${kind}/${encodeURIComponent(id)}.png?v=${version}&t=${previewImageToken({ kind, id, version }, secret)}`;

/** A token checked in constant time. */
export function previewTokenMatches(given, expected) {
  if (typeof given !== 'string' || given.length !== expected.length) return false;
  return crypto.timingSafeEqual(Buffer.from(given), Buffer.from(expected));
}
