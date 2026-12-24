# Site audit 3, 23 December 2026

A third full pass, a day after [audit 2](audit2.md), to check its fixes held and find anything new: bugs, security, APIs and routes, speed, SEO, design and accessibility, plus **parts with no tests**, which now have them. Each issue says **where** it is, **what** is wrong, the **fix**, and any **question** that needs your answer.

**How it was checked:**
- ESLint on both sides, the project's own check scripts and `npm audit` on both sides.
- All 299 API routes listed with their sign-in, verified-email and rate-limit checks, and compared both ways with every call the site makes.
- The server's code checked against the rules in CLAUDE.md, and every change since audit 2 read.
- A production build (sizes of the first download and the pictures), and the latest CI run on `dev`.
- An automated browser check of 27 pages, at phone and desktop size in light and dark mode (104 page visits): sideways scrolling, one `<main>` and one `<h1>`, unnamed buttons and links, pictures without alt text, unlabelled fields, tap-target sizes and console errors.
- For tests: every source file traced through the imports of every test, every module that tests only ever replace with a stand-in, and every API route matched against the requests in the server's integration tests.

**Severity:** **High** = fix before launch. **Medium** = fix soon. **Low** = tidy-up or polish.

---

## Summary

| ID | Severity | Area | Issue | Status |
| --- | --- | --- | --- | --- |
| B1 | High | Bugs | CI on `dev` fails: an e2e test uses the Lake District as its example of a model not yet remade, and it has been remade | Fixed; passes locally, CI with the next push |
| B2 | Low | Bugs | Eight landmark model cards ended in the middle of a sentence | Fixed, with tests |
| B3 | Low | Bugs | The Printful client asked again at once, not after a second, when Printful's "too many requests" named no wait | Fixed, with tests |
| S1 | Low | Security | `npm audit` reports 25 issues (1 critical) in the client, all in build and test tools, none in the site | All 25 fixed, with the jsdom 31 and Lighthouse CLI 0.18 upgrades; 2 moderate ones published since, in a build tool, left until the plugin moves |
| D1 | Low | Accessibility | Links that open a new tab don't all say so to screen readers | Fixed, with tests and a house-rules check |
| T1 | — | Tests | Ten parts had no test of their own: the Printful and Stream clients, three API routes, four client parts and the facts tool's sentence rule | Tests added |

---

## Bugs

### B1. CI on `dev` fails on a landmark model test (High, fixed)

- **Where:**
  - `client/tests/e2e-app/countryMap.spec.js:213-227`, "the models remade in the high-quality look are drawn as dioramas, each base the same width"
  - CI run on `dev`, 23 Dec 08:47: "Client end-to-end tests (part 1 of 3)", 1 failed, 535 passed
- **What:** the test needs one United Kingdom model still in the old look, and it uses the Lake District (`lake-district`, line 219). The Lake District has since been remade in the high-quality look, so the check at line 222 (`not.toHaveAttribute('data-landmark-model-hq')`) fails. The 9 commits on `dev` not yet pushed don't change the test, so the next push fails the same way. Any merge to `master` waits on it.
- **Fixed (23 Dec 2026, at your word):** every United Kingdom model has been remade since, so the HQ test no longer looks for an old one. A new test, "a model not remade yet is still drawn in the toon look", picks one at run time from `LANDMARK_MODELS`: the first not `hq`, shown on the map, in a country with its own country map (Ala Archa in Kyrgyzstan today), and skips itself once every model is remade.
- **Tests:** both pass on desktop and phone (`client/tests/e2e-app/countryMap.spec.js`). CI on `dev` turns green with the next push.
- **Question:** none.

### B2. Eight landmark model cards ended in the middle of a sentence (Low, fixed)

- **Where:**
  - `client/src/utils/map/landmarkModelFacts.js` (generated)
  - its tool, `images/src/tools/model-facts.mjs` `shortText`
- **What:** the tool cuts an article's start into sentences at every full stop before a capital letter. So it could stop after an abbreviation, or on a line that leads into a list, and the card ended mid-sentence:
  - Speyer Cathedral: "The cathedral, which is dedicated to St."
  - Taos Pueblo: "…and is the only U.S."
  - St Peter's: "…to replace the ageing Old St."
  - Maison Carrée: "…Église de la Madeleine in Paris, St."
  - Warsaw: "…city walls, St."
  - Philippi: "…within the modern city of Kavala, in turn a"
  - Troodos: "…the oldest surviving katholikon in Cyprus"
  - Tre Cime di Lavaredo: "The three peaks, from east to west, are: Cima Piccola / Kleine Zinne ("little peak")"

  The landmark facts tool already dropped an unfinished last sentence (`wholeSentences`); the model facts tool never did.
- **Fixed:**
  - `wholeSentences` moved into `model-facts.mjs`, run on every model's text, and imported by `landmark-facts.mjs` instead of its own copy.
  - A sentence must now end in `.`, `!`, `?` or `…`, then any closing quotes or brackets. A bare closing bracket no longer counts, which is how the Tre Cime line got through.
  - The eight entries corrected in the generated file: the same step applied to the text it already held, so it matches what the tool now writes without fetching from Wikipedia again. No other entry changed.
- **Tests:**
  - `client/tests/unit/utils/map/landmarkModelFacts.test.js` checks every entry is a real model's, in the shape the card reads, in whole sentences.
  - `client/tests/unit/scripts/modelFactsText.test.js` checks the tool's sentence rule.

### B3. The Printful client asked again at once when Printful named no wait (Low, fixed)

- **Where:** `server/src/services/shop/printfulApi.js` `retryAfterMs`
- **What:** past Printful's limit (120 calls a minute), a GET waits as long as Printful's `Retry-After` says, and one second when it says nothing. A missing header is `null`, which `Number()` reads as 0, so the client asked again straight away, twice, and most likely hit the limit again each time.
- **Fixed:** no header, or an empty one, now waits one second.
- **Tests:** `server/tests/printfulApi.test.js`, "waits one second when Printful names no wait".

---

## Security

### S1. `npm audit` issues in the client's build and test tools (Low)

- **Where:** `client/package-lock.json`. 25 issues: 2 low, 5 moderate, 17 high, 1 critical.
- **What:** all of them are in tools that never reach the site (`npm audit --omit=dev` finds none):
  - `@lhci/cli` and `lighthouse`, through `proxy-agent` → `basic-ftp`, `extract-zip` and others (most of the high ones)
  - ESLint → `cross-spawn` (the critical one)
  - jsdom, used by the unit tests → `parse5`
  - `beasties`, which inlines the critical CSS at build time → `css-what`, `domutils`. It reads only the site's own built HTML.

  Audit 2 checked only the server's `npm audit`; the server still has 0.
- **Fixed (23 Dec 2026, at your word):** `npm audit fix` (no `--force`), lock file only: `cross-spawn` 7.1.2 (the critical one), `css-what` 8.1.0, `domutils` 4.1.2 and their neighbours. 25 → 20 issues (2 low, 3 moderate, 15 high). ESLint, the unit tests and the CSS inliner checked after it.
- **Fixed too (23 Dec 2026, at your word):** jsdom 26 → 31.3.0, which clears `parse5` (now 8.1.1). 20 → 18 issues. What it changed for the unit tests:
  - jsdom 31 writes styles back as a browser does (`16 / 9`, `minmax(0px, 1fr)`, `translate(72px)`, `center top`, a scale to six figures, `path("…")`): eight tests now expect that.
  - It calls a span inline, as a browser does, and the tests' name library then drops a space that starts or ends a hidden span ("Createyour first adventure"). A browser keeps it, so the site is unchanged; four lookups in the bucket list's tests take the name with or without that space.
  - It has no `AnimationEvent`, and its style now knows `WebkitAnimation`, so React listened for `webkitAnimationEnd` and a test's `animationend` went unheard. Vitest 4 also can't read a jsdom 31 file's bytes, so `URL.createObjectURL` threw on a picked photo. `client/tests/unit/jsdomGaps.js` (loaded first by `setup.js`) gives the tests both, as a browser has them; the second switches itself off once Vitest reads jsdom's files itself. It also gives elements the `scrollTo` every browser has and jsdom never had, which the trip form's scroll to its add-a-stop form called. Tested in `jsdomGaps.test.jsx`.
- **Fixed last (24 Dec 2026, at your word):** `@lhci/cli` 0.15.1 → 0.18.0 (Lighthouse 12 → 13.9.0), which clears the Lighthouse chain (`basic-ftp`, `extract-zip`, `tmp`, `uuid`, `zod`). `lighthouserc.cjs` needed no change: it asserts only the four category scores, which Lighthouse 13 keeps. Checked with `lhci healthcheck` and one run of the about page on the mock dev server with the site's own assertions.
- **Left:** 2 moderate issues published since the audit, both one advisory in `postcss-selector-parser` (slow parsing of a crafted CSS selector; fixed in 6.1.6). It comes in through `@tailwindcss/typography`, whose newest release (0.5.20) pins the parser at exactly 6.0.10, so `npm audit fix` can only offer to downgrade the plugin. It runs at build time on the site's own CSS only, so nothing a visitor sends ever reaches it. An npm `overrides` entry could lift the parser to 6.1.6 under the plugin.
- **Decided (24 Dec 2026, left to Claude):** no override. It would only quiet the report: the site never runs the parser, the build feeds it only the site's own CSS, and CI doesn't run `npm audit`. Left until the plugin moves to a fixed parser.

---

## Design and accessibility

### D1. Links that open a new tab don't all say so (Low, fixed)

- **Where:** links with `target="_blank"` and no "(opens in a new tab)" for screen readers:
  - `components/contact/admin/ContactFormItem.jsx`
  - `components/countries/GuidePhoto.jsx`
  - `components/footer/FooterCopyrightSection.jsx`
  - `components/map/celebration/LandmarkPhotoPrint.jsx`
  - `components/map/LandmarkCard.jsx`
  - `components/oneShots/OneShotHero.jsx`
  - `components/photos/VideoPlayer.jsx`
  - `components/postcards/PostcardPictureFields.jsx`
  - `components/shows/ShowMakerDialog.jsx`
  - `components/socialMedia/SocialMediaPin.jsx`
  - `components/trips/PlanTripCover.jsx`
  - `components/trips/PlanTripHero.jsx`
  - `pages/credits/CreditsPage.jsx`

  Some places mix the two: on the wonders page (`components/wonders/WonderEntry.jsx:186-199`), "Read more on Wikipedia" says it, while the article and licence links beside it don't.
- **What:** a screen-reader user isn't told they're leaving the page; WCAG 3.2.5 advises saying so. Sighted visitors are not affected.
- **Fixed (23 Dec 2026, at your word):**
  - `client/src/components/common/NewTabHint.jsx`, an `sr-only` " (opens in a new tab)" (the words in `utils/layout/newTab.js`), in all 30 such links across 20 files. `SocialMediaPin`'s own label says it too when it is given none. Links whose label already said it (the offers, the map's icon buttons) were left.
  - The house-rules check (`client/scripts/check-house-rules.mjs`, through `scripts/newTabLinks.mjs`) now fails on a `target="_blank"` link whose words or label don't say it. The design labs and the dev tools are left out.
- **Tests:** `client/tests/unit/scripts/newTabLinks.test.js` (the check) and `tests/unit/components/common/NewTabHint.test.jsx`; the unit tests of the changed parts now expect the words. In the e2e tests, the credits page checks each link's name in a real browser ("FeaturedPics (opens in a new tab)"), and the credits and landmark-card checks expect the words.
- **Question:** none.

---

## Tests added (T1)

Found by tracing every source file through the imports of every test, then looking for modules that tests only ever replace with a stand-in, and for API routes no integration test requests.

- **Server, unit:**
  - `server/tests/printfulApi.test.js` (17 tests): the Printful client with a fake `fetch`. What each call sends (key, store, `confirm` in the address, never the body), how it reads Printful's answers and refusals, the retries past the rate limit (a GET only, never a POST), drafts counted as failures, finding, confirming and cancelling orders. The integration tests replace the whole module, so nothing tested its requests before.
  - `server/tests/streamApi.test.js` (12 tests): the Cloudflare Stream client the same way. The direct upload's tus headers and the upload hosts it accepts (only those the security policy allows), reading, changing, listing and deleting videos, the seed's upload, and the one-off set-up calls.
- **Server, integration** (the three routes no test requested):
  - `POST /api/trips/:id/sharing/reset-link` and `DELETE /api/trips/:id/invites/:inviteId`, in `server/tests/integration/sharing.test.js`. The map's own were tested; the trip's weren't.
  - `GET /api/shared/:code/subdivisions` (a shared map's states), in `server/tests/integration/countryMaps.test.js`.
- **Client, unit:**
  - `tests/unit/components/shows/SavedShowsDialog.test.jsx`: the saved slideshows dialog. Every other test replaced it; e2e already opens it.
  - `tests/unit/hooks/useOneShotPhotos.test.jsx`: Life's One Shots' photo credits chunk. Fetched once, kept, retried after a failure, and not "loading" when it fails.
  - `tests/unit/hooks/useRememberVisitSource.test.jsx`: where a visit started, noted once.
  - `tests/unit/utils/map/landmarkModelFacts.test.js` and `tests/unit/scripts/modelFactsText.test.js` (B2).

Everything else is reached by at least one test. The rest of what the tracing found isn't worth a test:
- the bucket-list card designs, which only the design lab uses
- `utils/travelVideos/mp4Writer.js`, which only passes a library's parts on
- `main.jsx`
- the bucket and Stream set-up scripts that only you run

---

## Checked and found fine

- **Audit 2's fixes held:**
  - The unused events route is gone.
  - An unknown `/api` address answers JSON.
  - "On this day" photo links expire after 30 days, and stop for a hidden photo or a binned map.
  - Bodies are capped at 100 KB, except the two imports.
  - The FAQ's code is no longer in every page's first download.
  - No email address is written to the logs.
  - `/index.html` redirects to `/`.
  - The house-rules check and lint pass.
- **Lint and checks:**
  - ESLint is clean on both sides.
  - Page meta passes (40 indexable pages).
  - The house rules find no literal colours (2,033 files).
  - The ad-blocker name check passes (10,323 addresses).
- **API and routes:**
  - No route has been added since audit 2, and every address the site calls has a route.
  - The writes without a verified-email check are the documented exceptions: admin, account, settings, setting up a map, leaving a challenge or showdown, feedback.
  - The one write anyone may call without signing in (`POST /api/offers/seen`) checks its input and has its own per-address limit.
- **Server rules:**
  - No `_count` in a Prisma select; the uses are all in `groupBy`.
  - No storage client is imported outside `mediaService`.
  - There is no urlencoded parser.
  - No log line carries an email address, code or token.
  - The year recap's new `firstReached` has its queries, its mock handler and its API.md entry.
- **Build:**
  - The home page's first download is about 240 KB compressed: 113 KB entry script, 72 KB shared code, 57 KB styles.
  - No picture in the build is over 0.55 MB.
  - The new hero lab page is development-only, like the other labs.
- **Pages** (104 visits in all four modes):
  - Nothing scrolls sideways.
  - Every page has one `<main id="main-content">` and one `<h1>`.
  - Every picture has alt text, and every field a label.
  - No console errors.
  - The only controls under 24 px are hidden file pickers behind their buttons.
  - The unnamed links the check first reported on Credits and the wonders page were links the browser hadn't drawn yet (`content-visibility: auto`); they have their words.
