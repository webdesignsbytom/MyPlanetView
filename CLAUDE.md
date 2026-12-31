# CLAUDE.md

Guidance for Claude Code working in this repository.

**Keep this file short (under about 30 KB).** It is loaded into every session and every turn, so every line here is paid for again and again; at 690 KB it used up the user's credits in minutes (22 Dec 2026). Add here only a rule every session must follow.

- **Feature details** (what was built, its files, rules, tests, the user's decisions and dates) are in `docs/reference/CODEBASE-NOTES.md`, the old CLAUDE.md. **Never read it whole**: Grep it for the feature, file or component name with a few lines of context, then read only that part.
- **New write-ups go in the docs, never here:** `docs/history/HISTORY.md` (what was built: a line or two each, the details elsewhere), `docs/API.md` (the client–server contract), `docs/design/site-design.md` (design decisions and their reasons), or beside the feature's paragraph in CODEBASE-NOTES.md. Keep API.md and site-design.md in step with the code.
- Other docs: `docs/todo.md` (the site's jobs, each with its plan), `docs/launch/GO-LIVE.md` (every going-live step, in order), `docs/design/FEATURE-PLAN.md` (ideas not built yet), `docs/WAITING-ON-YOU.md` (decisions parked for the user), `docs/reference/seed-logins.md`, `docs/seo/SEO-PLAYBOOK.md` (read sections 1, 3 and 6.22 before SEO work). `docs/notes/` is the user's own: never open it unasked.

## Spend as few tokens as you can

Everything read or printed stays in the context and is paid for again on every later turn.
- **Read only what the user asked for or what the task needs.** No reading round a feature "for context", no surveys of the codebase, no opening docs on the chance they help.
- **Never read a big file whole:** Grep it for what you need, then read only those lines (`offset`/`limit`). That means `docs/API.md`, `docs/history/HISTORY.md`, `docs/design/site-design.md`, `docs/seo/SEO-PLAYBOOK.md`, `docs/reference/CODEBASE-NOTES.md`, generated data files, and any source file over a few hundred lines.
- **Keep command output short:** test runs with `--reporter=dot` (Vitest and Playwright), so only failures and the totals print; never a bare `git status --ignored`, a recursive listing or a whole log; cut long output with `head`, `tail` or `grep`.
- No subagents or forks unless the user asks; screenshots and contact sheets only when the task needs one.

## Env files: hard rule

**Never read `.env`, `.env.local`, `.env.development`, `.env.production`, `.env.test` or any other `.env*` file, in `client/` or `server/`, through any tool.** The only exception is `server/.env.example`. The client's `.env.*.example` files are off limits too.

- Running code that loads env values counts as reading them. A user-level hook blocks shell commands containing the text `.env`, which includes `process.env` and `import.meta.env`. Search for env usage with the Grep tool instead (e.g. `env\.[A-Z_]+` or `VITE_[A-Z_]+`).
- If a value is needed, tell the user which variable to set. `npm run env:check` in `server/` lists missing keys by name only.

### What Claude may run (reads no env file)

**Client** (`client/`; run Vitest and Playwright from `C:\…\client` with a capital C, as the lowercase `c:` the shell starts in breaks both):
- `npx eslint .`
- `npm run test:unit` (Vitest, `tests/unit/` mirroring `src/`, `envDir` an empty folder); `npm run test:coverage` is the same measuring coverage (report in `coverage/`, delete it after). One area: `npx vitest run tests/unit/<folder>`. Wait for a result with `vi.waitFor`, never a fixed tick. On big trees use `getByLabelText`/`getByText`/`data-*` selectors, never `getByRole` with a name (jsdom is very slow at it).
- `node scripts/check-meta.mjs`, `node scripts/check-house-rules.mjs`, `node scripts/check-blocker-names.mjs` (`npm run check:blockers`).
- `npx vite build --mode verify --outDir <scratch dir> --emptyOutDir`, then delete the output.
- `npm run dev:mock`: the site with no server. Use a free port, `BROWSER=none npx vite --mode mock --port 5174 --strictPort`, started from `C:/…/client` (capital C, or the `import.meta.glob` imports break), and stop it afterwards. A Playwright `webServer` needs `cwd: 'C:/…/client'`.
- The generators that read only repo data: `node scripts/generate-country-landmarks.mjs`, `generate-mock-landmarks.mjs`, `generate-mock-offers.mjs`, `generate-mock-travels.mjs` (each with `--check`), `generate-travel-advice.mjs`, `generate-mono-tokens.mjs`, `generate-sea-steps.mjs`, `generate-continent-shapes.mjs` (`--check`); and the tools in `images/src/tools/` (run from the repo root).
- `npm run test:e2e:app` and `npm run test:e2e:models`: Playwright against mock mode on port 5195, with its own Vite. One run at a time; `E2E_PORT=<port>` beside another only when the user says so for that run. Tests run with reduced motion; a test passing only on its retry still fails the run.

**Server** (`server/`):
- `node --check <file>`, `npx eslint .` (`npm run lint`).
- **Unit tests:** write a Vitest config in a scratch folder with `root` set to `server/` and `envDir` an empty folder, excluding `tests/integration/**`, then run `node <server>/node_modules/vitest/vitest.mjs run --config <that file>` **from that scratch folder**, so `dotenv/config` loads nothing. Tests that import the app or `auth.js` need placeholder `BETTER_AUTH_SECRET`, `BETTER_AUTH_URL`, `FRONTEND_ORIGIN=http://localhost:5173` and `DATABASE_URL` on the command line.
- **Integration tests** (`tests/integration/`, `vitest.integration.config.js`: supertest against the real app and Postgres; the private bucket and email are mocked in `setup.js`). They refuse any database whose name doesn't end in `_test`. The user keeps none, so run them on a throwaway PGlite: in a scratch folder install `@electric-sql/pglite` and `@electric-sql/pglite-socket`; a small script runs every `prisma/migrations/*/migration.sql` with `db.exec` and serves it with `PGLiteSocketServer` on a free port (`maxConnections: 8`). Then, from a folder with no env file, pass `DATABASE_URL=postgresql://postgres:postgres@127.0.0.1:<port>/myplanetview_test?sslmode=disable`, `DB_POOL_MAX=1`, `BETTER_AUTH_SECRET`, `BETTER_AUTH_URL=http://localhost:4000`, `FRONTEND_ORIGIN=http://localhost:5173` and placeholder `STORAGE_*` values, and run `node <server>/node_modules/vitest/vitest.mjs run --root <server> --config <server>/vitest.integration.config.js`. Helpers in `tests/integration/helpers.js` (`signUp`, `givePlan`, `uploadPhoto`, `deleteMapForGood`…).
- **Prisma, only from a scratch folder:** copy `prisma/schema.prisma` there, add a `prisma.config.mjs` exporting `{ schema: 'schema.prisma', datasource: { url: 'postgresql://placeholder:placeholder@localhost:5432/placeholder' } }`, and run the CLI from `server/node_modules/prisma/build/index.js` (`validate`, `format`, `migrate diff …`). To regenerate the client after a schema change, the config's `schema` is the absolute path of `server/prisma/schema.prisma`, then `generate`. **Never run Prisma inside `server/`**: its `prisma.config.ts` imports `dotenv/config`.
- Installing packages in `server/`: `npm install --ignore-scripts` (the `postinstall` runs Prisma).

### What only the user runs

- **Client:** `npm run dev`, `npm run build`, `npm run preview`, `npm run test:e2e`, `npm run lighthouse`, `npm run knip`, `npm run indexnow`.
- **Server:** `npm run dev`, `npm start`, `npm test`, `npm run test:coverage`, `npm run test:integration`, `npx prisma migrate dev|deploy|reset`, `npx prisma db seed`, `npm run db:reference`, `npm run db:offers`, every `media:*`, `seed:*`, `stripe:*` and `shop:*` script, and every script in `src/services/stream/` and `src/services/s3/` (they print secrets or bucket details). What each does: Grep CODEBASE-NOTES.md for its name.

## What this is

My Planet View (`myplanetview.me`, not live yet): a private travel photo album on your own world map. People mark the countries they've been to, upload trip photos (matched to landmarks), plan trips, collect passport stamps, badges and more, and share maps or trips Google Docs style. It always says "no app", never "app".

| Folder | What |
| --- | --- |
| `client/` | Vite 7 + React 19 SPA, Tailwind 4, React Router 7. Public pages pre-rendered at build. Hosted on InMotion (cPanel): built locally, `dist/` uploaded. |
| `server/` | Express 5 API, Prisma 7 (Postgres), better-auth 1.7.20 (pinned), Cloudflare R2 storage, Mux videos, Resend email, Stripe, Printful. Hosted on Vercel. |
| `docs/` | Every document (above). |
| `images/` | The image toolchain (`npm run img:gen`), the tools in `images/src/tools/`, the landmark models (`images/src/models-hq/`; the old toon ones are in `WorkTop/Design Files/MyPlanetView/models/models-old/toon/`). Searches from the repo root skip it (`.ignore`): search it by its path only when the work is about it. What the site doesn't need but is worth a copy goes in `WorkTop/Design Files/MyPlanetView/` (the user's wish, 22 Dec 2026), never back in the repo: the models' Blender `.blend` working copies are there (`model-blend-files/hq`, `toon`), and `images/.gitignore` keeps new ones out of git. |
| `assets/` | Files the code reads: `media/` (the public bucket's copy), `seed-photos/`, `seed-videos/`. |

## Branches and CI

- Work on `dev` (or a branch off it). `master` is production (Vercel deploys it) and takes changes only through a pull request whose checks pass. Commit to `dev`, never straight to `master`, and commit or push only when the user asks.
- `.github/workflows/ci.yml` runs on every push to `dev`: the client's checks and production build, the e2e tests in three parts, and the server's lint, unit and integration tests on Postgres 17 with a migrations-against-schema diff. CI has no env files. Before the push that goes to `master`, merge `origin/master` into `dev`.
- Node 24 everywhere.

## Server

- **Layout per feature:** `routes/` attaches middleware; `controllers/` sanitise input (`utils/sanitize.js`, `utils/travelValidation.js`), call domain functions, log and reply; `domain/` holds thin Prisma queries; `services/` the work across several; pure rules in `utils/<x>.js`, each with a test.
- **Responses:** `sendDataResponse(res, code, payload)` → `{ status, data }`; `sendMessageResponse(res, code, message)` → `{ status, message }`, which the client shows. Use `DOMAINS`/`EVENT_MESSAGES` (`utils/responses/responses.js`). Failures are error event classes (`event/errorUtils.js`); travel controllers wrap handlers in `handler()` (`controllers/helpers/travel.js`).
- **Logging:** `logEvent(...)` for writes only, never reads, through `runAfterResponse` (`utils/background.js`), which is also for emails and anything else after the reply. Never an email address, share code, token or promo code in a log or event: paths go through `utils/redactUrl.js`, people are `actorId`/`targetId`, an address with no account `emailRef(email)`. A new route with a code or token in its path needs its redaction.
- **Middleware order** (`src/server.js`): helmet; `X-Robots-Tag: noindex` and `Cache-Control: no-store` on everything (a cacheable route sets its own); request id; morgan (redacted); CORS from `FRONTEND_ORIGIN`; `originCheck` (CSRF on writes); JSON (no `express.urlencoded`); the global rate limit; better-auth at `/api/auth/*`; then the routers. Webhooks (Stripe, Stream, Printful) are mounted raw before `express.json`.
- **Rate limits:** values in `utils/constants/rateLimitConstants.js`; the shared ones in the database (`middleware/dbRateLimit.js`); off under test unless `RATE_LIMITS_IN_TESTS=true`.
- **Queries:**
  - never a `_count` in a Prisma select (it groups the whole child table); counts come from `domain/counts.js`, a `groupBy` over the ids already loaded;
  - a new query that filters or sorts a big table matches an existing index or adds its own;
  - every read that gives access to, lists or counts maps filters `LIVE_MAP` (`{ deletedAt: null }`; raw SQL `m."deletedAt" IS NULL`), as deleted maps sit in a bin for 30 days;
  - flat queries side by side, not nested selects (Prisma runs those one level after another).
- **Database:** one `pg` Pool per instance (`src/prisma.js`, `DB_POOL_MAX`); production's `DATABASE_URL` is the pooled URL, `DIRECT_DATABASE_URL` the CLI's.
- **Storage:** only through `services/s3/mediaService.js` (it loads the SDK on first use); never import `s3public.js`, `s3private.js` or the AWS SDK elsewhere. Every presigned PUT signs `Content-Type` and `Content-Length`. Delete the rows that point at files before the files. No SVG uploads anywhere; no HEIC either (JPEG, PNG or WebP).
- **Auth** (`src/auth.js`): role and `isActive` live on the user (`additionalFields`, `input: false`) and are read from the database on every request. New passwords follow `utils/passwordRules.js`, the same rule as the client's `PASSWORD_REGEX`: keep the two in step. Cookies are `sameSite: 'lax'` (the API is on `api.<domain>`) and secure in production.
- **Email** (`services/email/emailHandler.js`): handlebars templates in `users/`, `contact/`, `admin/`, sent through Resend; locally it logs each email instead.
- **The daily crons** (`vercel.json`): the clean-up (`/api/media-services/cron/cleanup-orphans`) and the emails run (`/api/emails/on-this-day/cron`), each recorded as an `AppEvent` and alerting the admins on failure.

## Access and sharing

Full rules in `docs/API.md` "Access".
- **Map role:** owner, else the `MapMember` role (`VIEWER`, `EDITOR`, `CO_OWNER`). **Trip role:** the higher of the map role and the `TripMember` role. A share code with link access on gives `VIEWER`, through `/api/shared/:code` only.
- **No role → 404** (so ids and codes can't be probed); a role that isn't enough → 403.
- Viewers never get hidden photos, GPS coordinates or originals.
- **Adding or changing content needs a verified email:** `requireVerifiedEmail` (`middleware/auth.js`) on each write route, before any lookup. A new write route needs it too. Not needed: reads, setting up a map (`PATCH /maps/:mapId` and its travellers), map settings, the account, the contact form, starting a trial, paying, Stripe's portal or "Cancel and refund" (`POST /billing/trials`, `/checkout`, `/change-plan`, `/extra-maps`, `/portal`, `/refund`, `/maps/:mapId/upgrade`: the plan page after sign-up pays before the email link, and whoever paid can always cancel; a gift still needs it).
- The rules are pure functions in `server/src/utils/access.js` (tested). Controllers load the row with the caller's membership (`loadMap`, `loadTrip`, `loadPhoto`, `loadUploadTarget`) and decide with them.
- **The Prisma trap:** `where: { userId: undefined }` means *no filter*. Access queries read the caller's `MapMember`/`TripMember` only when there is a user; keep that in any new access query, or an anonymous request inherits the first member's role.
- Every cap (photos per country, travellers, editors, pins, goals…) is counted inside the write's transaction with the parent row locked.
- Share codes: 12 characters from `23456789ABCDEFGHJKMNPQRSTVWXYZ`, shown `XXXX-XXXX-XXXX`, normalised on lookup (`utils/shareCodes.js`). Invite tokens are stored hashed.

## Data, rules and their copies

- The schema is `server/prisma/schema.prisma`; each model's story is in CODEBASE-NOTES.md ("The travel model").
- **Plans:** `FREE`/`REGULAR`/`PREMIUM` (Economy, Business, First Class) in `server/src/utils/constants/plans.js`, copied by the client. The plan in force is computed, never stored (`effectivePlan`); a map's plan comes from its owner. Every plan-limit refusal names its `limit`, `used` and `max`.
- **Stats** are computed, never stored (`utils/mapStats.js`).
- **Places:** countries (ISO alpha-2 plus `IC`, `XK`), special places (Antarctica, the poles), the UK's four nations (on a split map) and regions (part of a country). Rules in `utils/specialPlaces.js`, `utils/ukNations.js` (`placeOnMap`, `countedCountryCodes`), `utils/regionPlaces.js`.
- **Pairs that must stay identical** (most are compared by a test): the server seed's `prisma/seed/data/countries.js` and the client's `utils/map/countries.js`; the projection in `client/src/utils/map/projection.js` and `server/src/utils/projection.js` (Robinson, Antarctica straightened; keep Robinson); and nearly every server rule the client copies for mock mode or the UI (plans, badges, goals, regions, trips, challenges, shop prices…). Change both sides together.
- Landmarks and countries are seeded reference data, never edited by users. A landmark's id comes from its Wikidata item (`landmarkIdFor`): never change its namespace.

## Migrations

- One init (`20261224000000_init`, all 24 before it squashed on 24 Dec 2026 for a fresh database) and the ones after it in `server/prisma/migrations/`.
- Make a new one without a database: from a scratch folder (above), `migrate diff --from-schema <copy of the old schema> --to-schema <server>/prisma/schema.prisma --script` into `prisma/migrations/<timestamp>_<name>/migration.sql`, then regenerate the client. CHECK constraints Prisma can't express go at the end by hand; Prisma drops partial indexes, so enforce such rules in code.
- No migration loads data: countries and landmarks come from the seed or `npm run db:reference` (which never deletes).

## Seed

The user runs it (`npx prisma db seed`). It wipes every table and refuses `IS_PRODUCTION_DATABASE=true`. Its accounts use the password `12345678` (`user@gmail.com`, `tom@gmail.com` admin, `dev@gmail.com` developer, `business@gmail.com`, `firstclass@gmail.com`, `traveller@gmail.com` the heavy traveller, `economy@gmail.com` a full Economy map); see `docs/reference/seed-logins.md`. The special accounts in `prisma/seed/data/specialAccounts.js` are First Class for life on every map unless the user says otherwise. Production never gets the seed: `npm run seed:live`.

## Client

- **Routing:** `App.jsx` is the route table; paths are constants in `utils/constants/routes.js` (never hardcode one). Pages are `lazyPage()`s in `utils/navigation/lazyPages.js` (`PAGES_BY_PATH`, or `PAGES_BY_PATTERN` for an address with an id or code).
- **Adding a page touches:** `App.jsx`, `routes.js`, `lazyPages.js` (`publicPage` for a public page, else `lazyPage`: a build makes the public pages' stylesheet from their files); if public, `PUBLIC_STATIC_ROUTES`, `utils/data/helmetData.js` and `metaData.js`; if browser-only, `CLIENT_ONLY_ROUTE_PREFIXES`; with a secret or id in its path, `ANALYTICS_EXCLUDED_PREFIXES` and `ANALYTICS_REDACTED_ROUTES`; linked from a public page, `ROBOTS_CRAWLED_PAGES`. Guards are in `utils/user/AuthenticateUser.jsx`; client checks are UX only, the server enforces everything.
- **Hydration:** a pre-rendered page's first render must match the build: nothing in a render reads storage, the window size, the date or `Math.random` (effects, or `useSyncExternalStore` with a server snapshot).
- **No loading page:** a page shows its frame, then its content; moving between pages keeps the last one up until the next is ready.
- **API layer:** one Axios instance, `api/client.js` (errors become `error.friendlyMessage`, payloads are at `res.data.data`); endpoint paths in `utils/constants/apiRoutes.js`; travel calls in `api/travelApi.js`.
- **Mock mode** (`npm run dev:mock`, `src/dev/mock/`, development only, never in a build): handlers follow `docs/API.md` and the access rules; the store is in localStorage (`STORE_KEY`). **When an endpoint or a response shape changes, update its mock handler too.** When a flow, a control's name or `seed.js` changes, update `tests/e2e-app/` too. Test user `test@myplanetview.local` / `12345678`.
- **The map page:** the viewport is not React state: it lives in a ref and goes straight onto the SVG's `viewBox` (`useMapViewport`), so panning re-renders nothing; keep it that way. What's drawn by zoom reads `useViewportZoom(viewport)`. Panels are lazy (`components/map/lazyMapPanels.js`) and their data is kept for the visit in `utils/data/panelCache.js`; everything loads behind the one loading screen (`MapLoading`). Panel state lives in the page's reducer: use functional updates.
- **Pages:** every page renders exactly one `<main id="main-content" tabIndex={-1}>` and one `<h1>`. Modals use `hooks/useModalA11y.js`; the page behind is locked by `utils/layout/bodyScrollLock.js`.
- **Identity** (name, URL, operator) comes from `utils/constants/constants.js`, never a literal; the server's `siteConstants.js` uses the same host. `myplanetview` stays as the storage keys' prefix.
- **Analytics** (GA4, `utils/analytics/`): only after cookie consent. Events never carry an id, name, place, code or address; a new event needs its words in the privacy policy (`termsData.js` `ANALYTICS_EVENT_WORDS`).

## Look and house rules

- **Tokens** live in `client/src/styles/index.css`. `scripts/check-house-rules.mjs` (in `prebuild`) **fails** on any hex, `rgb()`/`hsl()`, or white/black/palette class in components, and on a bare `<input>`, `<textarea>`, `<select>` or `<progress>` outside `components/ui`. New code uses grid and gap (no new flex or vertical margins). Base resets stay inside `@layer base`. After changing a colour token run `node scripts/generate-mono-tokens.mjs`; after a sea colour, `generate-sea-steps.mjs`.
- **The atlas look** on every page: navy, cream, gold and burgundy, Gelasio (`font-atlas`). The map's drawing and the passport book keep the poster look (`poster-look` islands). **Light and dark modes** on every page but the map, by the device's setting only: light is the cream paper with navy cards, dark the navy with cream cards. Draw and check every new page or card in both. Titles have the gold swash (`GoldSwash`); words drawn straight on the page take `ground-inset`.
- **Form fields** are the `components/ui` ones (`TextInput`, `TextAreaInput`, the `*OptionSelect` dropdowns, `CheckboxInput`, `RadioInput`, `SwitchInput`, `RangeInput`). Dropdowns stay the site's navy select, never a custom pill, even if a mock-up draws one.
- **Buttons:** choices are the blue secondary buttons with the chosen one burgundy; buttons in a row or group share one `--btn-size` (one size of lettering, any colour); delete is the red `btn-danger`. Never give something another component's look unasked.
- **Loading:** a plain spinner (`LoadingSpinner`) only inside a button. Elsewhere the stamp loader (`PanelEmptyState` `busy`, `PageLoading`, `ListLoading`) with the icon of what's loading, in a box shaped like what's coming.
- **Photos:** any frame is white (`PHOTO_FRAME`) or none; a chosen one gets a white ring (`PHOTO_CHOSEN_RING`). Never a gold or yellow border or ring on a photo, chosen or hovered.
- No focus ring after a click (`utils/layout/pointerFocusRing.js`); no container queries (they hung Chrome); never `grid-row-wrap` for buttons; no scrollbars on the map page on a touch screen.
- Every page's banner back to the map is `components/common/CallToAction.jsx`.
- The `/dev` labs (the design lab and every other lab page) are the user's testing area: **no tests for them**, ever (all of them since 31 Dec 2026).
- No big rewrites unasked, such as replacing axios (the user, 31 Dec 2026).

## Tests

- Every change gets tests: client unit, server unit and integration, and e2e (the user's rule).
- Run only your own tests, and take heavy runs in turn with other sessions. Full local unit and e2e runs before a merge to `master`.

## Ad blockers

The site must load with an ad blocker on. Built files are named by hash only (`assets/c-<hash>.js`, `s-<hash>.css`, plus the `outline-`, `countrymap-`, `flights-`, `online-` prefixes): never put `[name]` back. A file, folder, route or page name that `check-blocker-names.mjs` flags gets a new name (that's why analytics events live in `siteActions.js`).

## Pre-rendering and SEO

- Indexed pages: home, about, FAQ, pricing, the daily landmark game, contact, the user agreements, the checked country guides, `/travel` and its continents' pages, and the published month pages. Everything else is client-only, noindex, out of the sitemap. Country guides and month pages are published only when the user has read them (`status: 'checked'`).
- `prebuild` runs check-meta and the house rules; `postbuild` prerender, inline-critical, the sitemap, robots and check-seo.
- Head tags through `HelmetItem` from `helmetData`/`metaData`; JSON-LD from `utils/seo/schema.js`, marking up only what's visible. `ROUTE_SITEMAP_META` dates move only when a page's words change.
- Headers and the CSP are in `client/public/.htaccess`.
