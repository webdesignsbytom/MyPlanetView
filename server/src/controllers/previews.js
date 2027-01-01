// Link previews (docs/API.md "Link previews"): the page a link-preview bot is answered, and its
// picture. Reads only, so nothing is logged. The site's host sends only the bots here (the
// .htaccess rule and link-preview.php the client's build writes).
import { DOMAINS } from '../utils/responses/responses.js';
import { PREVIEW_KINDS, parsePreviewPath, previewImageToken, previewTokenMatches } from '../utils/linkPreviews.js';
import { isUuid } from '../utils/travelValidation.js';
import { loadPreview, previewPageFor, versionOf } from '../services/previews/linkPreviews.js';
import { previewPng } from '../services/previews/previewImage.js';
import { handler } from './helpers/travel.js';

const D = DOMAINS.sharing;
// A preview changes when its link does (a map's link turned off, a challenge's new member):
// sites keep it five minutes; a picture a day, by an address that changes with what it shows
const PAGE_CACHE = 'public, max-age=300, s-maxage=300';
const PICTURE_CACHE = 'public, max-age=3600, s-maxage=86400';

const noPreview = (res) => res.status(404).type('text/plain').send('No preview for this address.');

/**
 * Whether a preview's request counts against the lookup limit: only a link that opens nothing
 * (a guessed code). Known links never count, as every chat app's previews come from a few
 * addresses. The preview found is kept for the handler (`req.linkPreview`).
 */
export async function previewMatchesNothing(req) {
  const parsed = parsePreviewPath(req.query.path);
  if (!parsed) return true;
  req.linkPreview = await loadPreview({ kind: parsed.kind, code: parsed.code });
  return !req.linkPreview;
}

/** GET /previews/page?path=/shared/<code> (anyone): the app shell with the link's own head. */
export const previewPageHandler = handler(D, 'Link preview', async (req, res) => {
  const parsed = parsePreviewPath(req.query.path);
  const html = parsed ? await previewPageFor(parsed, req.linkPreview) : null;
  if (!html) return noPreview(res);
  res.set('Cache-Control', PAGE_CACHE);
  // The site's own app shell, under the site's own policy: not the API's, which allows nothing
  // (utils/constants/apiCsp.js)
  res.removeHeader('Content-Security-Policy');
  return res.type('html').send(html);
});

/** GET /previews/image/:kind/:file (`<id>.png?v=&t=`, signed by the page): the picture. */
export const previewImageHandler = handler(D, 'Link preview picture', async (req, res) => {
  const { kind } = req.params;
  const id = String(req.params.file || '').replace(/\.png$/i, '');
  const version = typeof req.query.v === 'string' ? req.query.v : '';
  if (!PREVIEW_KINDS.includes(kind) || !isUuid(id) || !version) return noPreview(res);
  if (!previewTokenMatches(req.query.t, previewImageToken({ kind, id, version }, process.env.BETTER_AUTH_SECRET))) return noPreview(res);
  const preview = await loadPreview({ kind, id });
  // The link was turned off or the thing deleted since the page was read
  if (!preview || preview.kind !== kind) return noPreview(res);
  const png = await previewPng(preview, versionOf(preview));
  res.set('Cache-Control', PICTURE_CACHE);
  return res.type('png').send(png);
});
