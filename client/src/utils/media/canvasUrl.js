// A public file a canvas reads (a poster, a landmark's or a One Shot's photo) is asked for under
// its own address with a mark, so a copy the browser cached for an <img> without CORS is never the
// one it reuses (which would taint the canvas). A signed link (X-Amz-) and a relative one (the dev
// server's /local-media) are left as they are.
export const forCanvas = (url) => (url && /^https?:\/\//i.test(url) && !/X-Amz-/i.test(url) ? `${url}${url.includes('?') ? '&' : '?'}canvas=1` : url);
