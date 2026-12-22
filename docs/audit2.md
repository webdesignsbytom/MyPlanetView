# Site audit 2, 22 December 2026

A full pass over the site and the API: bugs, security, missing APIs and routes, speed, SEO, design and accessibility. Each issue says **where** it is, **what** is wrong, the **fix**, and any **question** that needs your answer before it can be fixed.

**How it was checked:** all 300 API routes were listed with their sign-in, verified-email and rate-limit checks, and compared both ways with every call the site makes. Other checks: the page routes, the server code for the security rules in CLAUDE.md, a production build (bundle and image sizes), ESLint on both sides, the project's own check scripts, `npm audit`, the latest CI runs on `dev`, and an automated browser check of 23 pages at phone and desktop size in light and dark mode (sideways scrolling, headings, tap-target sizes, unnamed buttons, console errors).

**Severity:** **High** = fix before launch. **Medium** = fix soon. **Low** = tidy-up or polish.

**Status (22 Dec 2026, later):** every job below is fixed, with tests. The questions were built with a default each, listed in [WAITING-ON-YOU.md](WAITING-ON-YOU.md) section 8. B1 still needs a push to `dev` for CI to see its fixes.

---

## Summary

| ID | Severity | Area | Issue |
| --- | --- | --- | --- |
| B1 | High | Bugs | CI on `dev` has failed on every push since 21 Dec: a lint error and two failing e2e tests block any merge to `master` |
| S1 | Medium | Security | Every email sent in production writes the person's email address into the server logs |
| P1 | Medium | Speed | The home page downloads a 2.1 MB globe picture on every device, phones included |
| B2 | Medium | Bugs | The house-rules check fails on the share-card design lab file (work in progress in another session) |
| S2 | Low | Security | The cross-site request guard logs the full address, which can include a game or join code |
| S3 | Low | Security | "On this day" email photo links never expire, even after the photo is hidden or the map is deleted |
| S4 | Low | Security | `npm audit` reports 5 issues (1 critical) in the server, all inside the Prisma command-line tool |
| S5 | Low | Security | Every API route accepts request bodies up to 2 MB, even routes anyone can call without signing in |
| B3 | Low | Bugs | An unknown API address answers the site with an HTML page instead of JSON |
| B4 | Low | Bugs | Two React effects with missing dependencies (lint warnings) |
| P2 | Low | Speed | Every page, the map included, downloads the home and FAQ pages' code first (about 200 KB of compressed script) |
| E1 | Low | SEO | `/index.html` still answers as a second copy of the home page (open since the 19 Dec SEO review) |
| E2 | Low | SEO | All 40 public pages share one share picture (open since the 19 Dec SEO review) |
| E3 | Low | SEO / launch | The security policy names the test API host and `*.r2.dev`; it must change when the domains move |
| D1 | Low | Design | Several controls are smaller than the 24 px minimum tap size on phones |
| A1 | Low | API | One API route nothing uses: `GET /api/events/get-all-events` |
| A2 | Low | API | The media upload routes reply in their own format, not the site's usual `{ status, data }` |

---

## Bugs

### B1. CI has been failing on `dev` since 21 December (High)

- **Where:** GitHub Actions, CI on `dev`: every run since 21 Dec 07:15 has failed; the last one was 22 Dec 09:17.
  - `client/tests/e2e-app/publicPages.spec.js:363`
  - `client/tests/e2e-app/trips.spec.js:321`
  - `client/tests/e2e-app/sharing.spec.js:233`
  - `client/src/components/trips/TripHeader.jsx:259-278`
- **What:** three failures.
  1. **Lint error:** `'pseudo' is assigned a value but never used` in `publicPages.spec.js:363`. The "Client checks and build" job stops at its lint step, so the house rules check and the production build never run in CI. Anything else broken behind it stays hidden.
  2. **e2e test failure, trips:** "a round plus beside 'Who went' …". The test expects the plus button to sit level with the "Who went" heading, within 4 px. In CI it is 99 px off on desktop and 336 px off on a phone, so the plus is drawn well below the heading. The markup in `TripHeader.jsx` puts the plus beside the heading, so either something else moves it (a style or a wrapper) or the test measures a different element.
  3. **e2e test failure, sharing:** "the loading box is the open dialog: its title and close stamp, its size and place". Once loading ends, the share dialog has no box: `dialog.boundingBox()` returns nothing, so the dialog isn't visible where the test looks for it.
- **Fix:**
  1. Remove the unused `pseudo` variable.
  2. Run the trips test locally, see where the plus actually draws, and fix the layout. Fix the test only if the layout turns out right.
  3. Same for the share dialog: check whether it really doesn't open, or opens as a different element than the test expects.
- **Question:** none. These block merging to `master`, as the branch rules need passing checks.

### B2. The house-rules check fails on the share-card design lab (Medium)

- **Where:** `client/src/utils/designLab/shareCardDesigns.js:580-585`. The file has uncommitted changes, and another session is working on it now.
- **What:** `node scripts/check-house-rules.mjs` reports 62 colour problems: hex, `rgb()` and colour literals, all in this file. The check runs in `prebuild`, so a production build stops here if the file is committed as it is.
- **Fix:** move the colours into tokens in `client/src/styles/index.css` before committing, or keep the palette as data the checker is told to skip.
- **Question:** may design-lab files have their own colour literals (the lab is your test area)? If yes, the checker should skip `designLab/` instead.

### B3. An unknown API address answers with HTML (Low)

- **Where:** `server/src/server.js:225-235`, the 404 handler.
- **What:** it checks `req.accepts('html')` first. The site's Axios requests send `Accept: application/json, text/plain, */*`, and the `*/*` counts as accepting HTML. So a request to an API address that doesn't exist gets the HTML 404 page, the client finds no `message` in it, and the visitor sees a generic error. Today every call the site makes has a route, so nobody sees this yet; it would show after a rename or a typo.
- **Fix:** answer JSON for any path under `/api` (or check `req.accepts(['json', 'html'])` so JSON wins), and keep the HTML page for other paths.

### B4. Two React effects with missing dependencies (Low)

- **Where:**
  - `client/src/users/verify/VerifyEmailPage.jsx:111` (`performVerification`)
  - `client/src/components/utils/LoadingSpinner.jsx:31` (`xs`, `sm`, `md`, `lg`)
- **What:** ESLint warnings. The verify page's effect could run an outdated copy of `performVerification`. The spinner may not update if its size props change after it first draws.
- **Fix:** add the dependencies, or wrap `performVerification` in `useCallback`. Check that the verify page still sends only one verification request.

---

## Security

### S1. Email addresses are written to the production logs (Medium)

- **Where:** `server/src/services/email/emailHandler.js:77, 104, 135, 141`.
- **What:** every email that is sent logs `sent "<template>" to <address>`, and every failure logs `failed to send … to <address>`. On Vercel that puts every member's email address into the logs, against the rule "never an email address … in a log" (CLAUDE.md, Logging). Line 77 is local-only (no Resend key), but it uses the same `recipient`.
- **Fix:** log `emailRef(recipient)` instead of the address in all four lines, and add a unit test that the send log never contains an `@`.
- **Question:** none.

### S2. The cross-site request guard logs the full path (Low)

- **Where:** `server/src/middleware/originCheck.js:29` and `:34`.
- **What:** a refused request logs `req.path` as it came. For routes with a code in the address (`/api/guess/:code/plays`, `/api/challenges/join/:code`, `/api/vs/join/:code`), the code ends up in the logs. The rule says paths go through `utils/redactUrl.js`.
- **Fix:** log `redactUrl(req.originalUrl)` instead.

### S3. Email photo links never expire (Low)

- **Where:**
  - `server/src/controllers/emails.js:109` (`memoryPhotoHandler`)
  - `server/src/domain/onThisDay.js:75` (`findMemoryPhotoKey`)
- **What:** the "On this day" email links to `/api/emails/photos/:photoId?t=`. The token is signed but has no expiry, and the lookup checks neither whether the photo has since been hidden, nor whether its map is in the bin, nor whether the reader still has access to the map. A forwarded email, or a member removed from the map, can keep opening the photo for as long as it exists.
- **Fix:** put an expiry date into the signed link (say 30 days), and skip photos that are hidden or whose map has `deletedAt` set (`LIVE_MAP`).
- **Question:** how long should an "On this day" photo link work: 30 days, a year, or for as long as the photo exists? And should hiding a photo stop its email link?

### S4. `npm audit` issues in the server's Prisma tooling (Low)

- **Where:** `server/package.json` (`prisma`, `@prisma/client`, `@vercel/functions`).
- **What:** 5 issues:
  - critical: `cross-spawn`, command injection on Windows
  - high: `effect`, a slow regular expression
  - high: `mysql2`, SQL injection in a MySQL mode
  - high: `@prisma/config`, which brings in the two above
  - high: `prisma`, the same chain

  All of them sit inside the Prisma command-line tool (`prisma` → `@prisma/dev` / `@prisma/config`) and `@vercel/oidc`, not in code that answers requests. The site uses Postgres, never MySQL. npm's suggested fix is a downgrade to Prisma 6, which must not be applied. The client has no issues.
- **Fix:** update when Prisma 7 publishes a patched release (`npm install prisma@latest @prisma/client@latest --ignore-scripts`, then regenerate the client from a scratch folder as CLAUDE.md says). Until then, an `overrides` entry for `cross-spawn` in `server/package.json` clears the critical one.
- **Question:** do you want the `overrides` entry now, or wait for Prisma's own update?

### S5. A 2 MB body limit on every route (Low)

- **Where:** `server/src/server.js:132` (`express.json({ limit: '2000kb' })`).
- **What:** routes anyone can call without signing in (the contact form, the guess game, `/api/offers/seen`) accept 2 MB bodies, which is far more than they need. Each one has to be read and parsed before the route can refuse it.
- **Fix:** a small default limit (100 KB), with the larger limit only on the routes that need it, such as the Polarsteps import.
- **Question:** besides the Polarsteps import, which routes send large bodies? I'd check the import and the trip and photo batch routes before lowering it.

---

## Speed

### P1. The home page downloads a 2.1 MB globe picture (Medium)

- **Where:**
  - `client/src/assets/home/earth.jpg` (4096 × 2048, 2.1 MB)
  - loaded by `client/src/hooks/useHomeGlobe.js:5` and `:136`
- **What:** it is by far the largest file on the home page, and it downloads on every device, phones on mobile data included, as soon as the page has drawn. Every other home photo is 75–220 KB.
- **Fix:** make a 2048 × 1024 WebP or AVIF copy (roughly 200–350 KB), and a 1024 × 512 one for small screens, chosen by screen width when the texture loads. The globe draws at a few hundred pixels across, so the smaller copies look the same.
- **Question:** may I make the smaller copies, or do you want to check the globe's look first? The texture was coloured by hand (CREDITS.txt).

### P2. Every page downloads the home and FAQ code first (Low)

- **Where:** `client/src/utils/navigation/lazyPages.js:289` (home and FAQ are in the first download) and `client/src/App.jsx:106`.
- **What:** the first download is about 196 KB of compressed script plus 59 KB of compressed CSS (382 KB before compression), on every page, the sign-in and map pages included. This was a deliberate choice for the home page. FAQ being in it too costs every other page the FAQ's text and code.
- **Fix:** make the FAQ page lazy like the others (the FAQ's structured data is written at build time, so search is unaffected). The CSS is large because it carries every page's styles; splitting it per page is a bigger job and only worth it if Lighthouse flags it.
- **Question:** was there a reason to keep FAQ in the first download?

---

## SEO

### E1. `/index.html` is a second copy of the home page (Low)

- **Where:** `client/public/.htaccess:39`.
- **What:** `myplanetview.me/index.html` answers 200 with the home page. Its canonical points to `/`, so no harm, but the 19 Dec SEO review (section 3) asked for a permanent redirect.
- **Fix:** a 301 from `/index.html` to `/` on the request line (`THE_REQUEST`), so the internal rewrite to `index.html` still works.

### E2. One share picture for every page (Low)

- **Where:**
  - `client/src/components/utils/HelmetItem.jsx:40`
  - `client/src/utils/constants/constants.js:70` (`/brand/og-default.jpg`)
- **What:** all 40 public pages share the same picture when shared. The country guides and month pages are the pages most likely to be shared, and would get more clicks with their own picture (SEO review, 19 Dec, section 2.2).
- **Fix:** at build time, cut each guide's poster or first landmark photo to 1200 × 630 and use it as that guide's `og:image`.
- **Question:** do you want per-guide share pictures, and from the poster or from the first landmark photo?

### E3. The security policy must change with the launch domains (Low, launch)

- **Where:**
  - `client/public/.htaccess:79-91`
  - `client/netlify.toml:30` and `:50`
- **What:** the security policy lets the site reach only `https://my-planet-view.vercel.app` (the API) and `https://*.r2.dev` (the public bucket). To-do items 14 (the bucket on a custom domain) and 16 (the API on `api.myplanetview.me`) will move both. If the policy isn't changed in the same deploy, the browser blocks every API call or every public image.
- **Fix:** when items 14 and 16 are done, add the new hosts to `connect-src`, `img-src` and `media-src` in both files together. Remove the old hosts once nothing uses them.
- **Question:** what will the bucket's custom domain be (for example `media.myplanetview.me`)? With the name, the policy can be ready before the switch.

---

## Design and accessibility

### D1. Controls smaller than the 24 px tap size on phones (Low)

- **Where** (measured at 375 px wide):
  - `client/src/components/footer/FooterNavSection.jsx`: the "Cookie settings" button is 94 × 20 and the "Email My Planet View" link 153 × 20. They are in the footer, so on every page.
  - `client/src/components/recap/RecapTag.jsx:68`: the "See your year" button on the map is 80 × 16.
  - Country guides and month pages: the "Travel" breadcrumb link is 39 × 20.
  - Pricing: the review links ("… on Trustpilot (opens in a new tab)") are 20 tall. So is "Track the parcel" on Your Orders.
  - The tick boxes on `/countries`, `/challenges` and `/account` are 18 × 18. These are fine if their whole label is clickable, which I expect, but worth a check on a phone.
- **What:** WCAG 2.2 (AA, 2.5.8) asks for targets of at least 24 × 24 px, or enough space around them. Small targets are easy to miss with a thumb.
- **Fix:** give these links and buttons a minimum height of 24 px (padding, not a bigger font, so they look the same). "See your year" matters most, as it is a button on the map.

Nothing else turned up. No page scrolls sideways at phone width, every page checked has exactly one `main` and one `h1`, no button or link is missing a name, and no page logs a console error, in light or dark mode.

---

## APIs and routes

No API is missing: every call the site makes has a matching server route, and every link the server puts in an email (reset password, verify email, invites, shared maps, trips, unsubscribe) matches a page that exists.

### A1. An API route nothing uses (Low)

- **Where:**
  - `server/src/routes/events.js:20` (`GET /api/events/get-all-events`)
  - `server/src/controllers/events.js:55`
- **What:** the event log page uses the paged route. This one is unused (developer role only, capped at a fixed number of rows).
- **Fix:** delete the route, its handler, `findAllEvents` and their tests.

### A2. The media routes reply in their own format (Low)

- **Where:** `server/src/controllers/mediaGeneric.js:159-242` (presign, confirm, view link, delete).
- **What:** these reply `{ error, message }` on failure and the bare result on success. Every other route uses `sendDataResponse` / `sendMessageResponse` (`{ status, data }` or `{ status, message }`). It works because the client's media helpers expect this shape, but it is the one exception to the rule.
- **Fix:** move them to the usual helpers and update the client's media helpers (`client/src/utils/media/`) and their mock handlers in the same change.
- **Question:** worth doing now, or leave it, since it works?

---

## Checked and found fine

- **Access:** every write route needs sign-in, and the content writes need a verified email. The exceptions are documented: setting up a map, quick fill, settings, the account and admin routes.
- **Security setup:**
  - The sign-in rate limits cover every route that sends an email.
  - The cross-site request check and CORS are set up correctly.
  - The Stripe and Stream webhooks check their signatures and ignore repeats. The Printful webhook checks its secret token.
  - The cron routes check `CRON_SECRET`.
  - No raw SQL is built from input, and there is no HTML injection on the client.
- **Data rules:**
  - The anonymous-user trap (`userId: undefined`) doesn't occur.
  - Reads that give access to maps skip binned ones.
  - No `_count` in a Prisma select.
  - Error events have their paths redacted.
- **Analytics:** every page whose address holds a code or token is either excluded or reported only as its pattern.
- **Page routes:** the route constants, the route table and the old-address redirects (`/daily`, `/vs`) line up.
- **Build checks:** page meta passes (40 indexable pages), and the ad-blocker name check passes (10,280 addresses).
- **Mock mode:** the sample reviews mock mode shows on Pricing are not in the production build, and the real review lists are empty.
- **Lint:** server ESLint is clean.
