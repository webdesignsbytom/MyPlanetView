// A tab still open on an older build asks for that build's files by their old names (each is
// named by its hash, assets/c-<hash>.js); once a new build is uploaded they may be gone, and the
// next page opened can't load its code. Vite says so with a `vite:preloadError` event (a page's
// code, or a file it needs, didn't load), and the page reloads once, which fetches the new build
// (31 Dec 2026, the audit's OPS-2). Once only: another failure within a minute is a real fault
// (a broken upload), which shows the error screen as before. Offline, the error screen's own
// "back online" reload does it (AppErrorScreen).
const RELOADED_AT = 'mpv:staleBuildReloadAt';
export const STALE_RELOAD_GAP_MS = 60_000;

/** Reload once for a page whose code didn't load. -> whether it reloaded. */
export function reloadForStaleBuild({
  storage = window.sessionStorage,
  reload = () => window.location.reload(),
  online = navigator.onLine !== false,
  now = Date.now(),
} = {}) {
  if (!online) return false;
  try {
    const last = Number(storage.getItem(RELOADED_AT)) || 0;
    if (now - last < STALE_RELOAD_GAP_MS) return false;
    storage.setItem(RELOADED_AT, String(now));
  } catch {
    // Storage blocked: no way to tell a second reload from the first, so none
    return false;
  }
  reload();
  return true;
}

/** Reload once whenever Vite can't load a page's code (main.jsx; `options` as reloadForStaleBuild's). */
export function listenForStaleBuild(target = window, options = {}) {
  target.addEventListener('vite:preloadError', () => reloadForStaleBuild(options));
}
