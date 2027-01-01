// The API's Content-Security-Policy (31 Dec 2026, the audit's SEC-6; it sent none before). Its
// replies are JSON, so nothing may load, run or frame them. The two pages it shows people, the
// status page and the 404 page (src/views/), set PAGE_CSP for their inline styles and Google's
// font. The link preview page (controllers/previews.js) sets none: it is the site's own app
// shell, under the site's own policy (client/public/.htaccess).
export const API_CSP_DIRECTIVES = Object.freeze({
  'default-src': ["'none'"],
  'base-uri': ["'none'"],
  'form-action': ["'none'"],
  'frame-ancestors': ["'none'"],
});

export const PAGE_CSP = [
  "default-src 'none'",
  "style-src 'unsafe-inline' https://fonts.googleapis.com",
  'font-src https://fonts.gstatic.com',
  "img-src 'self' data:",
  "base-uri 'none'",
  "form-action 'none'",
  "frame-ancestors 'none'",
].join('; ');
