# Site audit: what's left to do

One list of everything the site audits found that is still to do: what's left of audit 2 (22 Dec 2026) and audit 3 (23 Dec 2026), whose files are gone (git keeps them), and what audit 4 (26 Dec 2026) found. Everything they found that has since been done is left out. When an item is done, it comes off this list, as in [todo.md](todo.md).

Each item says **where** it is, **what** is wrong, the **fix**, and any **question** that needs your answer. Audit 2's questions were each built with a default ([WAITING-ON-YOU.md](WAITING-ON-YOU.md) section 8); nothing is needed there unless you want one changed.

**Severity:** **High** = fix before launch. **Medium** = fix soon. **Low** = tidy-up or polish.

**How audit 4 was checked (26 Dec 2026):** the test suites (client and server, unit and integration, and the app and models end-to-end suites; `npm run test:e2e`, against the built site, is yours to run); the server's 346 routes against their guards, rate limits, log redaction, the client's calls, the mock handlers and API.md; the privacy policy against what the site sends Google Analytics; a page sweep of 34 pages on a desktop and a phone, in light and dark (sideways scrolling, one main area and one title, unnamed controls, pictures without descriptions, unlabelled fields, targets under 24 px, console errors); a production build's first download and pictures; and every unit test with the clock set to 2 January 2027.

---

## Summary

| ID | Severity | Area | Issue | Found by |
| --- | --- | --- | --- | --- |
| B1 | High | Bugs | CI on `dev` has failed on every run since 24 Dec, and the fixes since aren't on GitHub yet | audits 2 and 3 |
| X1 | Medium | Accessibility | On the FAQ, the Tab key goes into shut answers, onto links nobody can see | audit 4 |
| L1 | Medium | Privacy | The privacy policy doesn't mention the page-speed reports sent to Google Analytics | audit 4 |
| S1 | Low | Security | `npm audit`: 2 moderate issues in a build tool, waiting on the Tailwind typography plugin | audit 3 |
| S2 | Low | Security | The server's `overrides` for the Prisma command-line tool stay until Prisma fixes its own dependencies | audit 2 |
| S3 | Low | Security | `npm audit`: axios, the client's request library, has a moderate advisory; the update is out | audit 4 |
| P1 | Low | Speed | Every page's first download has grown to 263 KB compressed (240 KB on 23 Dec) | audit 4 |
| A1 | Low | Server | Two admin and developer routes nothing uses | audit 4 |
| A2 | Low | Docs | 18 older routes are missing from API.md | audit 4 |
| T1 | Low | Tests | A server integration test failed once in CI on a dropped connection | audit 4 |
| T2 | Low | Tests | The two copies of the file-size constant say a test compares them; none does | audit 4 |
| D1 | Low | Tidy | The home globe's colours file is left over since the globe went | audit 4 |

---

## Bugs

### B1. CI on `dev` fails, and the fixes aren't pushed (High)

- **Where:** GitHub Actions, CI on `dev`. The last run (25 Dec, 21:12 UTC, commit `d8fd42cd`) failed "Client checks and build" and "Server tests"; its three end-to-end parts passed. The runs on 24 and 25 Dec failed on end-to-end tests that have been fixed since.
- **What:** the last run's failures:
  - two client unit tests, both fixed on 26 Dec: `tests/unit/components/common/frames.test.jsx` still expected the old picture logo (the logo became the passport office stamp that morning and has its own test), and `tests/unit/pages/scan/ScanPage.test.jsx` read a button's new words before they were drawn;
  - one server integration test, `tests/integration/sameMoment.test.js` (T1 below): a dropped connection, not a wrong answer.

  `dev` on this computer is 7 commits ahead of GitHub, so CI hasn't run on any of the fixes. `master` has had nothing since 21 Dec, and a merge needs CI to pass.
- **Fix:** push `dev` and watch the run (Claude pushes only when you ask). On 26 Dec the whole local suite passed: client lint, checks, unit tests and build, the app and models end-to-end suites, and the server's lint, unit and integration tests.

---

## Accessibility

### X1. The FAQ's shut answers take the Tab key (Medium)

- **Where:** `client/src/components/faq/FaqItem.jsx`, the answer under each question. A shut answer is only squeezed to no height (`max-h-0 overflow-hidden`).
- **What:** on the FAQ page, pressing Tab from a shut question moves to the link inside its answer ("Import from Polarsteps" under "How is this different from Polarsteps?"), which can't be seen: the place you're at vanishes. Screen readers read the shut answers too. Checked on a desktop and a phone on 26 Dec. No other panel in the code is shut this way.
- **Fix:** mark a shut answer `inert` (React 19 takes it as a prop), which keeps the slide open and shut. A unit test that a shut answer is inert and an open one isn't, and an end-to-end test that Tab from a shut question goes to the next question.

---

## Privacy

### L1. The privacy policy leaves out the page-speed reports (Medium)

- **Where:** `client/src/utils/seo/vitals.js` (since 14 Nov 2026) and the privacy policy's list of what Google Analytics counts, `ANALYTICS_EVENT_WORDS` in `client/src/utils/data/termsData.js`.
- **What:** once someone accepts analytics cookies, each page sends Google Analytics a `web_vital` event: how long the page took to show, how much it shifted while loading, how quickly it answered a tap, and how long the server took to reply. The policy names every other event the site sends but not this one: its test compares the policy's list with `utils/analytics/siteActions.js` only, and `vitals.js` sends its event on its own.
- **Fix:** add a line to `ANALYTICS_EVENT_WORDS` (for example "how quickly each page loads and responds"), move `LEGAL_VERSION` on to 1.26.0 with a note, and have the test check `vitals.js`'s event too.
- **Question:** is that wording right? It's the default if you say nothing.

---

## Security

### S1. `npm audit`: 2 moderate issues in a build tool (Low)

- **Where:** `client/package-lock.json`: `postcss-selector-parser` 6.0.10, brought in by `@tailwindcss/typography`.
- **What:** two advisories about slow parsing of a crafted CSS selector (fixed in 6.1.6). The plugin's newest release, 0.5.20 (still the newest on 26 Dec), pins the parser at exactly 6.0.10, so `npm audit fix` can only offer to downgrade the plugin. It runs at build time on the site's own CSS, so nothing a visitor sends reaches it.
- **Fix:** update the plugin once a release moves past 6.0.10 (the monthly `npm audit` in todo.md). No `overrides` entry: it would only quiet the report (decided 24 Dec 2026).

### S2. The Prisma command-line tool's `overrides` (Low)

- **Where:** `server/package.json`, `overrides`: `effect` and `mysql2`, both inside the Prisma command-line tool, not in code that answers requests.
- **What:** they lift the two to patched versions, so the server's `npm audit` finds 0 issues. Prisma 7.10.1 (the newest 7.x, and the one installed) still needs them. The site stays on Prisma 7: no move to Prisma 8, as it isn't ready yet (your decision, 26 Dec 2026).
- **Fix:** take the overrides out when a Prisma 7 update no longer needs them: after each update, remove them, run `npm audit`, and put back any still needed.

### S3. `npm audit`: axios (Low)

- **Where:** `client/package.json`: `axios` 1.21.1, the request library behind `client/src/api/client.js`.
- **What:** one moderate advisory (GHSA-26pv-57r2-4g6r): with a base address that is only a path, a crafted address could send a request elsewhere. The site's base address is the API's full address (`VITE_API_URL`), so it isn't open to it, but the report stays until the update.
- **Fix:** `npm audit fix` in `client/` (axios 1.23.0), then the client's unit and end-to-end tests.

---

## Speed

### P1. The first download has grown (Low)

- **Where:** the built `index.html`: its start-up script (129 KB compressed), React and the router (73 KB) and the styles (62 KB), on every page, 263 KB in all. Audit 3 measured 240 KB on 23 Dec.
- **What:** the home page is part of every page's first download, by design (audit 2), so its growth since 23 Dec (the prints and their city stamps, which bring the stamp drawings and the list of countries with them) is paid for on every page. The largest single part of the start-up script is axios (58 KB of its 347 KB before compression). Everything bigger loads only where it's used: the world map's drawing data (245 KB) on the 10 pages that draw the map, a country's landmark facts, the video player and the flight log's airports and barcode reader on their own pages. The largest picture is 531 KB.
- **Fix:** nothing needed before launch. If the page-speed reports show slow phones, the two biggest savings on every page are: load the home page's prints after it first shows, and swap axios for the browser's own `fetch` in `api/client.js` (keeping `error.friendlyMessage` and the payload at `res.data.data`).

---

## Server and docs

### A1. Two routes nothing uses (Low)

- **Where:** `GET /api/events/get-event-by-id/:eventId` (developers, `server/src/routes/events.js:20`) and `GET /api/users/admin/get-user-by-id/:userId` (admins, `server/src/routes/users.js:107`). Their client constants, `GET_EVENT_BY_ID_API` and `ADMIN_GET_USER_BY_ID_API` (`client/src/utils/constants/apiRoutes.js:32` and `:40`), aren't used by any page; only the mock handlers and tests reach them.
- **What:** two guarded reads with nothing calling them: more to keep in step (mock handlers, tests) for nothing.
- **Fix:** take out both routes with their handlers, constants, mock handlers and tests, or keep them for an admin page that would use them.
- **Question:** take them out? Taking them out is the default.

### A2. 18 older routes missing from API.md (Low)

- **Where:** `docs/API.md`.
- **What:** these work and are tested but aren't written up:
  - events (developers): `get-paginated-events`, `get-event-by-id`, `update-event-status`, `delete-event`, `delete-all-events`;
  - users: `get-logged-in-user`, `remove-avatar`, and for admins `get-user-by-id`, `get-all-users`, `change-user-role`, `deactivate-user`, `reactivate-user`, `delete-user-by-id`;
  - contact (admins): `get-all-contact-forms`, `delete-contact-form`, `delete-all-contact-forms`;
  - media: `ping` (an "is it up" check beside `/health`) and `get-url` (a signed address for a private file).
- **Fix:** add them to API.md (less any A1 takes out).

---

## Tests

### T1. A server integration test failed once in CI (Low)

- **Where:** `server/tests/integration/sameMoment.test.js`, "photos of a country: two places left, four uploads at once, two get in".
- **What:** in CI on 25 Dec the database connection dropped (`ECONNRESET`) during its four uploads at once. It passed in every earlier CI run and on 26 Dec locally.
- **Fix:** watch it in the next CI runs (B1). If it fails again, find out why CI's database drops a connection under four uploads at once, rather than adding a retry.

### T2. The file-size constant's copies aren't compared (Low)

- **Where:** `server/src/utils/sizes.js` and `client/src/utils/functions/sizes.js`. Both say "compared by a test"; no test imports either.
- **What:** both hold `MB = 1024 * 1024` today, so nothing is wrong yet, but a change to one wouldn't be caught.
- **Fix:** a client unit test that imports both and compares them, as `tests/unit/utils/map/projection.test.js` does for the projection.

---

## Tidy

### D1. The home globe's colours file (Low)

- **Where:** `client/src/utils/home/globeColours.js`, and its line in the house-rules check's list of files it skips (`client/scripts/check-house-rules.mjs:32`).
- **What:** nothing has used it since the home page's globe went on 24 Dec 2026.
- **Fix:** delete the file and the check's line.
