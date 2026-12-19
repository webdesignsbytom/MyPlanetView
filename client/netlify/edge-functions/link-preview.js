// Link previews on the Netlify site (docs/API.md "Link previews"; 29 Nov 2026): a chat app's or
// social site's preview bot opening a share link gets the API's page for it, the app shell with
// the link's own title, words and picture. Netlify's _redirects can't tell a bot from a person,
// so this edge function does; everyone else, and any failure, gets the site as ever. The API is
// asked at this site's own /api, which _redirects passes on (scripts/prerender.mjs). Apache's
// twin is the .htaccess rule and link-preview.php.
import { isLinkPreviewBot, isLinkPreviewPath, previewPageAddress } from '../../src/utils/seo/linkPreviewBots.js';

const TIMEOUT_MS = 5000;

export default async function linkPreview(request, context) {
  const url = new URL(request.url);
  if (request.method !== 'GET' || !isLinkPreviewPath(url.pathname) || !isLinkPreviewBot(request.headers.get('user-agent'))) return context.next();
  try {
    const answer = await fetch(previewPageAddress(url.origin, url.pathname), { signal: AbortSignal.timeout(TIMEOUT_MS) });
    if (!answer.ok) return context.next();
    return new Response(await answer.text(), {
      status: 200,
      headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'public, max-age=300', 'x-robots-tag': 'noindex' },
    });
  } catch {
    return context.next();
  }
}

// The pages with a preview, as LINK_PREVIEW_PREFIXES (a test keeps the two the same). Written
// out, as Netlify reads this when it deploys
export const config = { path: ['/shared/*', '/challenges/join/*', '/travel-showdown/join/*', '/show/*', '/postcard/*', '/guess/*'] };
