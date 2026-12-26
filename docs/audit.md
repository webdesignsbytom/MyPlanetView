# Site audit: what's left to do

One list of everything the site audits found that is still to do: what's left of audit 2 (22 Dec 2026) and audit 3 (23 Dec 2026), whose files are gone (git keeps them), and what audit 4 (26 Dec 2026) found. Everything they found that has since been done is left out. When an item is done, it comes off this list, as in [todo.md](todo.md).

Each item says **where** it is, **what** is wrong, the **fix**, and any **question** that needs your answer. Audit 2's questions were each built with a default ([WAITING-ON-YOU.md](WAITING-ON-YOU.md) section 8); nothing is needed there unless you want one changed.

**Severity:** **High** = fix before launch. **Medium** = fix soon. **Low** = tidy-up or polish.

**How audit 4 was checked (26 Dec 2026):** the test suites (client and server, unit and integration, and the app and models end-to-end suites; `npm run test:e2e`, against the built site, is yours to run); the server's 346 routes against their guards, rate limits, log redaction, the client's calls, the mock handlers and API.md; the privacy policy against what the site sends Google Analytics; a page sweep of 34 pages on a desktop and a phone, in light and dark (sideways scrolling, one main area and one title, unnamed controls, pictures without descriptions, unlabelled fields, targets under 24 px, console errors); a production build's first download and pictures; and every unit test with the clock set to 2 January 2027.

---

## Summary

| ID | Severity | Area | Issue | Found by |
| --- | --- | --- | --- | --- |
| S1 | Low | Security | `npm audit`: 2 moderate issues in a build tool, waiting on the Tailwind typography plugin | audit 3 |
| S2 | Low | Security | The server's `overrides` for the Prisma command-line tool stay until Prisma fixes its own dependencies | audit 2 |
| P1 | Low | Speed | Every page's first download has grown to 263 KB compressed (240 KB on 23 Dec) | audit 4 |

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

---

## Speed

### P1. The first download has grown (Low)

- **Where:** the built `index.html`: its start-up script (129 KB compressed), React and the router (73 KB) and the styles (62 KB), on every page, 263 KB in all. Audit 3 measured 240 KB on 23 Dec.
- **What:** the home page is part of every page's first download, by design (audit 2), so its growth since 23 Dec (the prints and their city stamps, which bring the stamp drawings and the list of countries with them) is paid for on every page. The largest single part of the start-up script is axios (58 KB of its 347 KB before compression). Everything bigger loads only where it's used: the world map's drawing data (245 KB) on the 10 pages that draw the map, a country's landmark facts, the video player and the flight log's airports and barcode reader on their own pages. The largest picture is 531 KB.
- **Fix:** nothing needed before launch. If the page-speed reports show slow phones, the two biggest savings on every page are: load the home page's prints after it first shows, and swap axios for the browser's own `fetch` in `api/client.js` (keeping `error.friendlyMessage` and the payload at `res.data.data`).
