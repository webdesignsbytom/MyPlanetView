# SEO

Search and AI search for My Planet View (`myplanetview.me`, bought on 20 December 2026, not live yet). The rules are in [`SEO-PLAYBOOK.md`](SEO-PLAYBOOK.md). This folder holds what goes with them.

| Path | What it is |
| --- | --- |
| [`SEO-PLAYBOOK.md`](SEO-PLAYBOOK.md) | **The rules.** The twelve that matter most (section 1), how the engines behave (2), every rule with an ID (3), the checklists (4), traps (5), how to build each piece (6), the tools (7), the evidence (8) and the sources (9). A copy of DummyFullstack's, the main copy for Vite and React sites (the same as it on 20 December 2026) |
| [`reports/`](reports/) | One dated report per review. The latest is [`reports/2026-12-19.md`](reports/2026-12-19.md): the whole site checked before launch, what's new in search, and what was fixed on the day |

## Where the rules come from

This site is built with Vite and React, so this copy is refreshed from the main copy for those sites, DummyFullstack's (`Dummys/DummyFullstack/documents/SEO-PLAYBOOK.md`). The main copy for Next.js sites is NextDummy's (`Dummys/NextDummy/docs/SEO-PLAYBOOK.md`). Most lessons are learned on Memento's live sites and on WorkerSEO. When this project learns something about search, add it to DummyFullstack's copy as a rule with an ID and its evidence, and to NextDummy's unless it depends on the stack, then copy DummyFullstack's here again. Do not edit this copy on its own.

The Memento record is not kept in this repository. It lives in the Memento project, under `docs/seo/`:
- the 12 November 2026 review (the best worked example);
- the tracker from August;
- the change log format;
- the weekly check's output;
- the measuring tools, and the code behind each fix.

The playbook names those files with Memento's own paths.

## Where My Planet View stands

A client-rendered site whose public pages are pre-rendered at build (playbook **section 6.22**). `CLAUDE.md` describes how ("Pre-rendering and SEO").

**The pages search engines may index** (`PUBLIC_STATIC_ROUTES` in `client/src/utils/constants/routes.js`, plus the published guides and months):
- home, about, FAQ, pricing, the daily landmark game, contact and the legal page;
- `/countries` and the country guides whose content file is checked (20 on 20 December 2026, of 226 written);
- the twelve "Where to go in <month>" pages.

Everything a person makes (maps, trips, photos, share links) is private: never indexed, kept out of the sitemap, and blocked in robots.txt.

**The test site** (`myplanetview.netlify.app`) sends `X-Robots-Tag: noindex` on every page (`client/netlify.toml`, 20 December 2026), so nothing there is indexed before launch. Lighthouse marks it down for that; that's expected. InMotion's `.htaccess` must never get that header.

Already built in:
- Every public page pre-rendered (R1, R4; `client/scripts/prerender.mjs`), the private pages served the app shell, and unknown addresses a real 404.
- `check-meta` and `check-seo` failing the build on a missing or duplicate title, description or canonical, a description outside 120 to 156 characters (M2), structured data that isn't on the page (M4, M5), and internal links to pages that don't exist (U3). `npm run check:seo -- --live <origin>` checks a deployed site: 404s, `www.` and `http://` redirects (U1), and a 200 for the search, AI and link-preview crawlers (A3).
- **robots.txt** (`client/scripts/generate-robots.mjs`, its rules `scripts/lib/robotsTxt.mjs`): blocks the private pages, but leaves open the ones the public pages link to (sign-in, sign-up, the shop, gifts, the account, import, credits: `ROBOTS_CRAWLED_PAGES`), so Google reads their `noindex` (L3). A new private page that a public page links to goes in that list. It also blocks `/go/` (the travel offer links), and gives the chat apps' preview bots their own group that may read the share links' pages, for link previews.
- **The sitemap's dates** (S2): each fixed page and the guides' index carry the day their words last changed, in `ROUTE_SITEMAP_META` (`routes.js`). Move a page's date forward when its writing changes, never otherwise. Guides and months take their own `lastChecked`.
- **Offer links** (`/go/<id>`): `rel="sponsored"`, blocked in robots.txt, and a robot's click is never counted.
- **The guides' writer** (E-E-A-T): every guide says "Written and checked by Tom Harrison", with `author` and `reviewedBy` in its structured data (`GUIDE_AUTHOR` in `constants.js`). Each guide's practical facts link the UK's and Canada's official travel advice for the country (`client/scripts/generate-travel-advice.mjs`, every link checked to answer), and the byline comes straight after them, beside the sources it rests on (21 Dec 2026, the user's wish: it was under the title). Where the byline sits doesn't matter to Google: it must be visible text on the page and match the structured data.
- **Analytics** (X3, X8): only after consent, never on share or invite pages, every address cut to its route pattern with only the campaign tags kept, and the events listed in `CLAUDE.md` ("Analytics").
- **IndexNow** (A2): `npm run indexnow` and the weekly GitHub Action (`.github/workflows/indexnow.yml`), which only notes it while the domain isn't live.

Open, from the 19 December review (its sections 1 and 2 say why):
- The home page has very few words of its own: the user is building the rest of it (`docs/todo.md`).
- Every page shares one picture for link previews: the user is making one per page.
- The images come from the bucket's `r2.dev` address, which Cloudflare rate-limits, doesn't mean for production, and some networks block: they move to a custom domain (`docs/todo.md`).
- `/index.html` answers as a copy of the home page: at launch, a 301 to `/` in InMotion's `.htaccess`.

Before launch, check **C1 to C9** (pages with something of their own; claims that match what the site does), **S1 and S2**, **L3** and **A1 to A3**. The launch checklist is playbook **section 4.1**, and [`docs/launch/LAUNCH-CHECKLIST.md`](../launch/LAUNCH-CHECKLIST.md); section 4.2 of the playbook is the checklist for every deploy.

## At launch: access and tools

1. **Search Console.** Add the domain property for `myplanetview.me` (possible before launch, once the coming-soon page is up: `coming-soon/README.md`). To read it by script, add the service account from `C:\Users\User\.secrets\memento-seo.json` (its `client_email`) as a Restricted user. Keys never go in a repository.
2. **Google Analytics 4.** A new property, consent-gated. Turn off "page changes based on browser history events" (the site sends its own page views; share addresses must never be recorded). Mark `sign_up`, `start_trial` and `purchase` as key events.
3. **Bing Webmaster Tools** (A1). Import from Search Console.
4. **IndexNow** (A2). Check the key file answers on the live domain, then `npm run indexnow -- --all` once; the weekly Action does the rest.
5. **The tools.** Copy the measuring tools from Memento's `scripts/seo/` to `scripts/seo/` here and change their site lists (playbook section 7 says what each is for). Any tool that needs a token from an env file is run by the owner, never Claude.

## How a review runs

The method is shown in full in Memento's 12 November 2026 report:
- **One dated report per review session**, `docs/seo/reports/<date>.md`, never appended to an older one.
- **Every SEO change is logged before it ships**, in `docs/seo/data/changes.json`, with the baseline it will be judged against and the date it went live. Start it at launch, when there's a baseline to judge against.
- **Raw pulls go in dated folders**, `docs/seo/data/<date>/`. Decide before the first whether they're committed or gitignored.
- **Compare like with like.** The same weeks before and after. Search Console's last three days are incomplete. Analytics counts only visitors who accept cookies, so read it as direction.
- **After a deploy:** check the pages from outside, send IndexNow, resubmit the sitemap, and request indexing for the pages that matter.
