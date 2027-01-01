// One answer per API address for the whole pre-render (2 Jan 2027: the build opened some 250
// guides, each asking the live API for its offers, and Vercel's firewall took the burst for an
// attack and challenged the user's connection, so every call got 403). The first page to ask
// for an address fetches it; every later page is given that same answer, whatever its status,
// so a build makes one call per address. Only GETs are shared; anything else goes through each
// time. A call that never got an answer (the network failed) is forgotten, so the next page
// tries again. Pure, so it's tested (tests/unit/scripts/prerenderApiAnswers.test.js);
// scripts/prerender.mjs uses it.

/**
 * `answer(method, url, load)`: `load()` fetches the answer; for a GET it runs once per url and
 * its promise is shared by every caller, the ones waiting on it included.
 */
export function apiAnswers() {
  const answers = new Map();
  return function answer(method, url, load) {
    if (method !== 'GET') return load();
    let answered = answers.get(url);
    if (!answered) {
      answered = load().catch((err) => {
        answers.delete(url);
        throw err;
      });
      answers.set(url, answered);
    }
    return answered;
  };
}
