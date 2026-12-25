# SEO: what's left after the 26 December review

The review is [`reports/2026-12-26.md`](reports/2026-12-26.md). Its code fixes were made the same day (its "Done the same day" section). This page is everything else: settings, accounts, words to write and links to earn, in the order to do them. The section numbers in brackets point to the review, which says why each one matters.

## 1. Before the first upload

### Cloudflare (1.1 to 1.3)

In the Cloudflare dashboard for `myplanetview.me`. These settings cover the whole zone, `media.` included.

- [ ] **AI Crawl Control, and Security, Bots:** the **Training** category is not blocked, and the older **"Block AI bots"** switch is off. Since 15 September 2026, either one also blocks **Googlebot, Bingbot and Applebot**, even with Search allowed. Cloudflare asks about this when a domain is added, so check it even if you don't remember choosing it.
- [ ] Search crawlers are allowed, and so are the AI search ones: `OAI-SearchBot`, `Claude-SearchBot` and `PerplexityBot`. They put the site in ChatGPT's, Claude's and Perplexity's answers.
- [ ] **Managed robots.txt** is off, unless you want Cloudflare's own lines put in front of the site's robots.txt.
- [ ] **Scrape Shield, Email Address Obfuscation:** off. It's on by default and rewrites the footer's address on every page, so crawlers read "[email protected]" and the page can fail to hydrate.
- [ ] **Rocket Loader:** off. It changes how the scripts load.
- [ ] **SSL/TLS:** "Full (strict)", never "Flexible". "Flexible" with the `.htaccess` rule that sends `http://` to `https://` gives a redirect loop, which search engines read as the site being down.

Don't test the crawler settings from home with a faked user agent (`curl -A Googlebot`). Cloudflare tells real crawlers from fakes by their addresses, so the answer proves nothing either way. Section 2 has the real test.

### The launch build (1.4)

The pre-rendered pages carry the pictures' addresses in their HTML, so set these before the build you upload, not after. Google Images and the link previews learn a picture's address on their first crawl. Claude can't read or set env files; these are yours to fill in:

- **Client**, the production env file: `VITE_API_URL=https://api.myplanetview.me` and `VITE_MEDIA_CDN=https://media.myplanetview.me` (never the bucket's `pub-….r2.dev` address).
- **Server**, in Vercel: `BETTER_AUTH_URL=https://api.myplanetview.me`, `STORAGE_PUBLIC_HOST=https://media.myplanetview.me`, and `FRONTEND_ORIGIN` with `https://myplanetview.me` in it. No Netlify address should be left there or in the public bucket's CORS rules.

## 2. On the day of the upload

1. **Disable the public bucket's `r2.dev` address** once the site is up (to-do 2).
2. **Check that crawlers get in:** Search Console's URL Inspection, "Test live URL", for the home page, a guide and a month page, then the same in Bing Webmaster Tools. This is the real test of the Cloudflare settings above.
3. **Submit the sitemap**, `https://myplanetview.me/sitemap.xml`, in Search Console and Bing Webmaster Tools (to-do 39; both are verified already).
4. **IndexNow, once:** check the key file answers on the live domain, then `npm run indexnow -- --all` (to-do 40). The weekly GitHub Action does the rest.
5. **Check the live pages:** from `client/`, `node scripts/check-seo.mjs --live https://myplanetview.me`. It can't run until the domain answers.
6. Leave Search Console's **generative-AI setting** on (playbook A7).

## 3. The first weeks

- **Timing:** Google pre-announced a January 2027 core update on 16 December ("not imminent"). If the launch falls inside it, don't read the first weeks' numbers or judge any change made then. Take the baseline once it ends.
- **Canonicals:** once pages are indexed, open a few in URL Inspection and check that the "Google-selected canonical" is the page itself (playbook U6).
- **AI search reports:** read Search Console's AI report beside Bing's **AI Performance** report, which gained intents, topics and a share of citations per query in June 2026.
- **Speed on the real host** (6): measure again with Lighthouse on `myplanetview.me`. The review's figures came from the old test host on a busy computer. Then decide on the edge cache below.

## 4. Optional, once Cloudflare is in front (6)

- **Edge cache for the public pages.** The old test host took 600 to 840 ms to send a page's HTML. A Cloudflare Cache Rule can keep the pre-rendered pages at Cloudflare's edge, which is much faster for visitors far from InMotion. Cache only the indexed pages (home, About, FAQ, Pricing, Contact, the daily landmark game, the user agreements, `/countries` and the guides, `/where-to-go/…`), and purge the cache after each upload. Never cache the share links' pages: their answer depends on who asks (the preview bots get `link-preview.php`).
- **Lighter home pictures.** Lighthouse estimates the home page could send about 215 KB less picture data. Worth doing when the AI collage is replaced (to-do 9).

## 5. Words only you can write

- **Tom Harrison on the About page** (2.4). A simple bio is there since 26 Dec 2026 (the user: "just write a simple bio"): Tom Harrison writes and checks the country guides, what every guide covers (when to go, what to eat, the customs, the places to see, the practical facts), written from scratch, not copied, and checked line by line before it's published. Every guide's byline links there. It says nothing of Tom Harrison's travels or life, which only you know: a line on where they've travelled or lived, a photo if wanted, and a public profile to link (it would also go in the markup as `sameAs`) would make it stronger. Send them and Claude adds them.
- **The daily landmark game's page** (3). Drafted on 26 Dec 2026 and on the page for you to read: under the rules, "Where they come from" (`client/src/utils/daily/dailyPageWords.js`) says how many landmarks the game has (its own count, so it grows), where they come from, the kinds of places, and that each is a 3D model made for the site, then links to the 20 published guides. It adds about 180 words to what search engines see. Change anything you'd say differently. Left out until you say: how the models are made. The list of past landmarks is in [`FEATURE-PLAN.md`](../FEATURE-PLAN.md)'s ideas.

## 6. Links from outside (4)

[`launch/GO-LIVE.md`](../launch/GO-LIVE.md) already lists Product Hunt, BetaList and AlternativeTo. Also, after launch:

- **Travel-map round-ups.** Nearly every "countries visited" tool is a phone app, and the 2026 round-ups find few web ones: TripProf's comparison of ten tools, Freaking Nomads' best travel map apps, and the One Mile at a Time forum thread on mapping countries. Write to them about a map with photos and nothing to install, pointing at the home page and Pricing.
- **Daily geography games.** Worldle, Globle and MapTap get regular "games like Wordle" round-ups (Kotaku, Beebom, TechCrunch). Pitch the daily landmark game's page once you've read its words (section 5).
- **Creators' own sites** link with `rel="sponsored"`, which the creator agreement already asks for.
- **Social profiles:** once they exist (to-do 3), Claude adds them to the business's markup as `sameAs`, which Google's site-name system reads from the home page.

## 7. Choices that can wait

- **AI training.** The site allows it now. To opt out, block the training bots by name (`GPTBot`, `ClaudeBot`, `CCBot`, and `Google-Extended` as a line in robots.txt), never by Cloudflare's category (section 1). Never block `OAI-SearchBot`, `Claude-SearchBot`, `PerplexityBot`, `ChatGPT-User` or `Claude-User`: they're how the site gets into AI answers.
- **FAQ markup:** keep it. Google stopped showing it on 7 May 2026, but Bing and the AI assistants read it.
- **Addresses with capitals** (`/About`) answer 404 on InMotion, as the `.htaccess` can't lower-case them. Nothing links that way, so leave it.
