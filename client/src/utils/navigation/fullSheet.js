// The site's two Tailwind stylesheets (31 Dec 2026, the audit's SPD-3). A build makes the public pages'
// one from just the files those pages load (about 40% lighter), and the full one, every class the
// site uses. The pre-rendered pages link the public one and the app shell (browser-only pages) the
// full one (scripts/lib/siteSheets.mjs). An app page opened from a public page adds the full one here
// before it's drawn (lazyPages.js), right after the public one, so every rule keeps the full sheet's
// order. The dev server and the tests have main.css as their one sheet, and this does nothing there.
const loading = new WeakMap();

/** Resolves once the full stylesheet is on the page (adding it if it isn't) */
export function ensureFullSheet(doc = document) {
  const href = doc.documentElement.dataset.fullSheet;
  if (!href) return Promise.resolve();
  if (!loading.has(doc)) {
    // The app shell links it already
    if (doc.querySelector('link[data-site-sheet="full"]')) return Promise.resolve();
    loading.set(doc, addFullSheet(doc, href));
  }
  return loading.get(doc);
}

function addFullSheet(doc, href) {
  return new Promise((resolve, reject) => {
    const link = doc.createElement('link');
    link.rel = 'stylesheet';
    // As Vite's own links, so the browser can reuse what it has fetched
    link.setAttribute('crossorigin', '');
    link.href = href;
    link.dataset.siteSheet = 'full';
    link.addEventListener('load', () => resolve());
    link.addEventListener('error', () => {
      // Tried again by the next page that needs it
      link.remove();
      loading.delete(doc);
      // A tab left open on an older build asks for a sheet that's gone once a new build is up: the
      // page reloads once, as when a page's code is gone (utils/pwa/reloadOnStaleBuild.js)
      const error = new Error(`Unable to load the stylesheet ${href}`);
      const event = new Event('vite:preloadError', { cancelable: true });
      event.payload = error;
      doc.defaultView?.dispatchEvent(event);
      if (event.defaultPrevented) resolve();
      else reject(error);
    });
    const publicSheet = doc.querySelector('link[data-site-sheet="public"]');
    if (publicSheet) publicSheet.after(link);
    else doc.head.append(link);
  });
}
