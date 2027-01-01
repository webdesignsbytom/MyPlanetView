// What the pre-render says when a page's call to the API goes wrong (26 Dec 2026, the user's
// wish: "1 API request(s) failed" named neither the call nor the error). Pure, so it's tested
// (tests/unit/scripts/prerenderApiProblems.test.js); scripts/prerender.mjs gathers them.

/** "GET /api/offers": the call by its path, never its query (no code or token in the build's log). */
export function apiCallName(method, url) {
  let path = url;
  try {
    path = new URL(url).pathname;
  } catch {
    path = String(url).split(/[?#]/)[0];
  }
  return `${method} ${path}`;
}

/** An answer of 400 or more: "GET /api/offers: 503 Service Unavailable". */
export function apiStatusProblem(method, url, status, statusText = '') {
  return `${apiCallName(method, url)}: ${status}${statusText ? ` ${statusText}` : ''}`;
}

/**
 * A call that got no answer: "GET /api/offers: getaddrinfo ENOTFOUND api.example.com". `reason`
 * is why the build's own fetch of it failed (its first line: Playwright adds a call log), else
 * the browser's error ("net::ERR_ABORTED" when the page moved on before the answer came).
 */
export function apiFailureProblem(method, url, reason) {
  const words = String(reason || '')
    .split('\n')[0]
    .replace(/^apiRequestContext\.fetch:\s*/, '')
    .trim();
  return `${apiCallName(method, url)}: ${words || 'no answer'}`;
}

/** The page's note: "1 API request failed, check the saved page: GET /api/offers: 503"; null with none. */
export function apiProblemsNote(problems) {
  if (!problems.length) return null;
  const count = problems.length === 1 ? '1 API request failed' : `${problems.length} API requests failed`;
  return `${count}, check the saved page: ${problems.join('; ')}`;
}
