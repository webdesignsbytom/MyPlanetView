# To do

Everything still to do on My Planet View, in one list. Section 1 is going live, in order: each line is one task, and a task with several steps links to the doc that has them. Only open items are here; when one is done, it comes off.

Tasks marked **(Claude)** are Claude's; the rest need you (your accounts, money, a legal answer or a real phone).

The detail docs:
- the legal review: [launch/LEGAL-REVIEW.md](launch/LEGAL-REVIEW.md);
- every launch step in full: [launch/LAUNCH-CHECKLIST.md](launch/LAUNCH-CHECKLIST.md);
- the launch and the year after: [launch/GO-LIVE.md](launch/GO-LIVE.md);
- the promo material: [launch/PROMO-MATERIAL.md](launch/PROMO-MATERIAL.md), and the first 30 videos: [launch/LAUNCH-VIDEOS.md](launch/LAUNCH-VIDEOS.md);
- each job's plan and tests: [JOBS.md](JOBS.md), by job number;
- each idea's background: [FEATURE-PLAN.md](FEATURE-PLAN.md), "Ideas not built yet" and "Left from features already built";
- the guides' doubtful facts: [WAITING-ON-YOU.md](WAITING-ON-YOU.md);
- what's been built: [history/HISTORY.md](history/HISTORY.md).

Last updated: 26 Dec 2026.

1. Add a pet to passport?

## 1. Going live, in order

### The domain and the name
2. The domain is set up (26 Dec 2026: DNS on Cloudflare; the site and the mailboxes on InMotion; `api.` on Vercel; `media.` on the public bucket). No coming-soon page: the real site goes straight up (the user, 26 Dec 2026). Cloudflare's settings checked (26 Dec 2026): SSL "Full (strict)", email obfuscation off, Rocket Loader off, every crawler category allowed. Left: before the first upload, the launch build's addresses on `api.` and `media.` ([seo/NEXT-STEPS.md](seo/NEXT-STEPS.md) section 1); once it's up, disable the public bucket's `r2.dev` address.
3. Reserve every social handle for My Planet View, the same everywhere if possible ([launch/GO-LIVE.md](launch/GO-LIVE.md) section 1).
21. Trustpilot's proof of identity: in Trustpilot Business, Settings, Profile page, "Confirm company details". The rest of the profile is done (26 Dec 2026, [business/PROFILES.md](business/PROFILES.md)).
4. Decide whether to register "My Planet View" as a UK trade mark (classes 42 and 9, £220): see [business/TRADE-MARK.md](business/TRADE-MARK.md).

### Legal, rights and content
5. Have the terms and privacy policy reviewed and the open questions answered: see [launch/LEGAL-REVIEW.md](launch/LEGAL-REVIEW.md).
6. Decide EU VAT with an accountant: see [business/VAT.md](business/VAT.md). It also decides whether the euro prices include VAT.
7. Get a web licence for the travel font (SF Comic Script), or choose another face ([launch/LAUNCH-CHECKLIST.md](launch/LAUNCH-CHECKLIST.md) section 1).
8. Confirm the posters, map style pictures and logo are yours to publish.
11. Check every claim on the Home, About, FAQ and Pricing pages is true, each page's description says what it answers, and `links.js` has your real profile links (or none).
49. Pay the ICO's data protection fee at ico.org.uk (about £52 a year for a small business): the law asks it of any business holding people's personal data, and the site holds accounts, emails and photos.
53. HMRC: My Planet View's income goes on your Self Assessment as a sole trader. If you already file one (for Byte Toast Studio), add it there as a second business; if not, register by 5 October after the end of the tax year you start trading in.

### The database and prices in every currency
12. Once the new Stripe account is set up (item 18): `DOTENV_CONFIG_PATH=.env.production npm run stripe:currencies -- --create` in `server/` with the live keys in that file (`--create --check` first), then the new `STRIPE_PRICE_*` ids it prints in Vercel and that file. The production database needs nothing extra: `npx prisma migrate deploy` runs every migration.

### The services on the domain
17. Resend's webhook (mailboxes, Resend account, domain and `EMAIL_FROM` done 26 Dec 2026): once the webhook code is live on Vercel, add a webhook in Resend to `https://api.myplanetview.me/api/emails/resend-webhook` with the `email.bounced` and `email.complained` events, and its signing secret as `RESEND_WEBHOOK_SECRET` in Vercel and the live env file (docs/API.md "Bounces").
18. Stripe, live: a new Stripe account for the company (the user, 26 Dec 2026), then its products and prices (founding and other currencies included), the webhook and its events, the customer portal (with cancelling turned on: the account page's Economy ticket opens Stripe's cancel page), renewal reminders, failed payments ending in a cancel (LAUNCH-CHECKLIST section 3).
19. Mux (videos): both environments are made and the dev one's token and signing key are set (25 Dec 2026). Left: the production environment's access token and signing key, in the live env file and Vercel; then, once the Mux code is live on Vercel, the production webhook (Settings, Webhooks, to `<live API>/api/videos/stream-webhook`) and its signing secret as `MUX_WEBHOOK_SECRET`; a card on the Mux account before launch (LAUNCH-CHECKLIST section 3).
20. Cut the client's env example files down to `VITE_API_URL`, `VITE_MEDIA_CDN` and `VITE_ANALYTICS_ID` (Claude may not edit them).
52. Billing alerts on Vercel, Cloudflare (R2), Mux and Resend, so a spike in use, or abuse, doesn't surprise you on the bill.

### Code changes once the services exist
23. **(Claude)** The travel font, or its replacement, as woff2, in both places it's kept.

### Filling production
24. Update the database, load the countries and landmarks, then add your account and the special accounts (LAUNCH-CHECKLIST section 3).
25. Upload the posters and photos to the public bucket (`npm run media:upload`; LAUNCH-CHECKLIST section 2). Both buckets' CORS is done (26 Dec 2026).
26. Check your own admin account is verified and active, so the daily jobs' failure emails reach you.

### Build and host
54. **(Claude)** The site audit's open items ([audit.md](audit.md)): S1 and S2 wait on new releases of the Tailwind typography plugin and of Prisma 7, and P1 on the page-speed reports.
27. Build the site and upload all of `client/dist/`, `.htaccess` included (LAUNCH-CHECKLIST section 4).
28. Check every subdomain opens over https.
29. Run `npm run check:seo -- --live https://myplanetview.me` until it passes.
51. Uptime alerts: a free monitor (UptimeRobot or similar) on `https://myplanetview.me` and `https://api.myplanetview.me/health` (it checks the database too), emailing you when either goes down.

### Try it for real
31. Try everything on real phones and computers, signed out, as a new account and in portrait (LAUNCH-CHECKLIST section 5).
32. Check one of each email arrives: verification, password reset, share invite and contact form.
33. Upload one video by hand and tell Claude which upload address it used ([WAITING-ON-YOU.md](WAITING-ON-YOU.md) section 4); then one from an iPhone and one from an Android phone.
34. Bring in a real Polarsteps download on `/import`.
35. R2 for real: an upload of the wrong size is refused, deleting many files at once works, and copying travels to another map works.
36. Run Lighthouse on mobile on each public page.

### Payments live
37. Swap in Stripe's live keys and do one full round live: pay, add an extra map, switch to yearly, cancel, and refund yourself.

### Measurement
38. GA4, after launch (the rest was set up 26 Dec 2026; LAUNCH-CHECKLIST section 6):
   - Do the Realtime check, then set the Internal Traffic filter to Active.
   - Mark `sign_up`, `start_trial` and `purchase` as key events once each has happened.
   - Link Search Console under Product links (it's verified).
39. Once the site is uploaded, submit `https://myplanetview.me/sitemap.xml` in Google Search Console and Bing Webmaster Tools. Both are verified (26 Dec 2026) by DNS records in Cloudflare: Google's TXT on the root and Bing's CNAME `d4c850b7…` to `verify.bing.com`. Keep both records. The day's other checks (crawlers let in, the live pages' SEO check) are in [seo/NEXT-STEPS.md](seo/NEXT-STEPS.md) section 2, and the first weeks' in section 3.
40. Once live, send every page to IndexNow once: `npm run indexnow -- --all`.
41. Record a launch-day baseline: indexed pages, Lighthouse scores, brand searches. If the launch falls inside Google's January 2027 core update, take it once the update ends.

### Promo material, around launch (going live about 28 Dec 2026)
42. Make the promo material: see [launch/PROMO-MATERIAL.md](launch/PROMO-MATERIAL.md). In the same session, take the pictures of the site that the site itself shows (the founding members' card's is a stand-in until then): see [design/SITE-PICTURES.md](design/SITE-PICTURES.md).
43. Make the first 30 videos: see [launch/LAUNCH-VIDEOS.md](launch/LAUNCH-VIDEOS.md).
44. Submit to BetaList as soon as the words and a screenshot are ready: its free queue takes weeks, so the listing comes after launch.
45. Contact creator wave 1 in the first week after launch (PROMO-MATERIAL section 8), and link each creator's own account on their code (the admin's promo codes page, "Creator's account").
46. Once the site is live on its domain, apply to the affiliate partners and import their offers: see [business/ADS-AND-AFFILIATES.md](business/ADS-AND-AFFILIATES.md). Affiliates fill the gallery's ad space until an advertiser books it (decided 19 Dec 2026). Card views are counted and shown on the admin's Ad Analytics page.
47. When the beta group's first quotes go into `MEMBER_QUOTES` (`client/src/utils/data/membersSayData.js`), add a line under "What members say" saying they're friends and family who tested the site on free accounts, or a card's "First Class member" reads as someone who pays.

### Launch week
48. Post on Product Hunt, Hacker News (Show HN), r/SideProject, Indie Hackers and AlternativeTo, and the daily landmark game on r/InternetIsBeautiful ([launch/GO-LIVE.md](launch/GO-LIVE.md) section 4).

### After launch, every week, month or year
- **Every Friday:** the admin overview's sign-ups by source; make more of what works (GO-LIVE section 5).
- **Weekly for two months:** Search Console, and a plan for the first outside links.
- **Every month:** pay creators: `/admin/creators`, "Download what's due", pay each in dollars by PayPal or Wise, then "Mark paid" with the payment's reference. Look at any follower held for the same card as another, and pay or cancel it.
- **Every January:** move the magnetic poles' pins to that year's positions (the admin overview reminds you).
- **(Claude) Every month:** `npm audit` on both sides. The client's 2 moderate issues ([audit.md](audit.md) S1) wait on the Tailwind typography plugin, which pins `postcss-selector-parser` at 6.0.10 (fixed in 6.1.6): update the plugin once a release moves past it. Build time only, never in the site.

## 2. Your decisions

None of these holds the launch up: each has a default in the code.

- **What an offer link tells the partner:** keep sending a planned trip's first stop and dates (as built), or send only the country.
- **The capital cities checklist's defaults** (job 19, built 10 Dec 2026 with them): each of a country's several capitals ticked on its own, territories and the UK nations' capitals counted apart from the UN's 193, nothing in the passport, and Israel's, Palestine's and Western Sahara's capitals held back until the guides' Israel and Palestine wording is read (so the count reaches 192 of 193 at most until then). Say if any should differ.
- **Pressing through the landmark models on a country's map:** a press on a model's see-through parts goes to the state under it (the model itself still opens its card), or every press goes through and the card opens only from the list (WAITING-ON-YOU.md section 7). Until then, the whole picture opens the model's card.
- **Models for the 99 places with only one** ([images/src/models-hq/THIN-PLACES.md](../images/src/models-hq/THIN-PLACES.md), 24 Dec 2026): say which of the suggestions to build. (The 12 places with none, the poles, Antarctica and the 7 regions, are being built as models only, without landmark rows, as agreed on 24 Dec.)
- **Tom Harrison's bio, and the other words only you can write** ([seo/NEXT-STEPS.md](seo/NEXT-STEPS.md) section 5): About has a simple bio of Tom Harrison (what the guides cover and how they're checked), and each guide's byline links there. A line on their travels (and a profile to link) would make it stronger. The daily landmark game page's own words are there too, now on the page for you to read. Until then, as built.
- **Audit 2's defaults:** a 30-day life for the "On this day" photo links, the guides' poster share pictures, the security policy's new subdomains and the rest (WAITING-ON-YOU.md section 8). Until then, as built.

## 3. Your proofreading

- **The next 20 country guides:** United Kingdom, Belgium, Austria, Czechia, Poland, Hungary, Denmark, Norway, Sweden, Finland, Malta, Cyprus, India, Indonesia, South Korea, China, South Africa, Kenya, Brazil and Argentina. Read them in `npm run dev` at `/travel/<continent>/<name>` (each continent's page, such as `/travel/europe`, lists its guides) and say which pass. Their flagged facts were checked against sources on 26 Dec 2026 (docs/guides/FACT-CHECKS.md); what's left for you, and Antarctica's new draft guide, are in WAITING-ON-YOU.md section 1.
- **The other 186 guides,** batch by batch (WAITING-ON-YOU.md section 1b), including the Israel and Palestine wording, read for neutrality.
- **Before those 186 are published:** Claude runs the festival photo search for them (`festival-photos.mjs` hasn't been run on them yet).

## 4. Build after launch, or before if there's time

1. **A link-in-bio address** (job 9): `myplanetview.me/@name` for a map shared by link. Waits on the domain being live.
2. **Emails that keep people, and pause instead of cancel** (job 13; the plan is [business/EMAIL-PLAN.md](business/EMAIL-PLAN.md)). Waits on the legal review's email questions ([launch/LEGAL-REVIEW.md](launch/LEGAL-REVIEW.md) section 2).
3. **Reviews on Trustpilot** (job 18): a free business account for the domain, every paying member asked the same way a month after their first payment (never only the happy ones, never for a reward), a review link on the account page, and the reviews on the Pricing page through "What members say". Waits on the domain being registered.
4. **The print shop joined to the map** (job 20; its own pages, `/shop`, were built 11 Dec 2026): the map's poster as a print, printed postcards from the postcard maker, and a photo on the map ordered from the map. When you say.

## 5. Ideas not built yet

None of these is agreed or scheduled.

**The map's look**
- After the promo photos, put the map's own country colours back: `node scripts/swap-country-colours.mjs classic` (in `client/`). The site wears "promo" (05f, the user's pick) only for the photos (23 Dec 2026, the user: "we dont want it on the site for real yet").
- Quick colour options for the map's countries: Scandi soft and Sunset first, picked in one press (FEATURE-PLAN.md "Quick colour options for the map's countries"; pictures in `Design Files/MyPlanetView/Quick map colours/`).

**Selling and keeping members**
- Count who reaches a limit: the admin overview counts the free accounts that hit a plan limit, and how many then paid.
- More of our own cards in the gallery's empty ad slots (the founding members' card is built): "No ads with Business", a gift year, the print shop or the poster.
- Selling the gallery's ad space to anyone who pays (affiliates kept for the Travel Desk): count how often each card is seen, a report for the advertiser, a page with the prices, and an agreement ([business/ADS-AND-AFFILIATES.md](business/ADS-AND-AFFILIATES.md) section 4).
- The Pricing page saying "Business keeps your original photos, as you took them".
- A creator's own page: their code's sign-ups, free months, paying followers and payouts.
- R2's cheaper Infrequent Access storage for originals, which are rarely opened.
- An unlimited plan above First Class, or First Class with no photo cap and storage sold as an add-on.
- Gift codes in bulk for travel agents, tour operators and wedding planners.
- Flight deals for your "want to go" countries, a monthly email through a flights affiliate.
- Reviews collected on the site, every one shown, so review markup could earn stars in search ([feature-plan.md](feature-plan.md)).
- Sponsored challenges paid for by tourism boards.
- A honeymoon fund on a couple's planned trip.

**Sharing**
- Share links that stop working on a date, or ask for a password.
- A travel goals card ("My travel goals for 2027") and a countdown card ("23 days until Japan"), in the story shape too.
- Your life in travel by age ("20 countries by 30"), as a chart and a share card.
- A fly-through video of a trip or a year.
- The travel videos with the turning 3D models, and music.
- A map made as a present: children build their parents' map, then hand it over.

**The map**
- The visited-country animation on the map itself (the country filling in, its star pressed on), and one summary screen after "Where have you been?".
- The 3D models on the world map when zoomed in really far; the hidden ones on the country maps once zoomed in far enough not to overlap; perhaps on the landmark cards and passport stamps.
- Christmas map extras: a bow instead of the star; the poster, share card and year recap in a Christmas look; snow "pillows" on each country, if they can be made fast; other seasons later.
- Photos on the country maps: a photo's location marks its state, and shows as a dot (editors only).

**Photos, trips and keepsakes**
- Photo albums by place inside a country, so Bali's photos aren't just Indonesia's: by state or province, by town, or the pins as albums ([feature-plan.md](feature-plan.md)).
- A pin's visit on a trip, its photos joining the trip.
- "How your photos are organised" in the photo album's empty state or the tips (the FAQ answer is built).
- A photo with no position taking the country of its trip's stop that day.
- A note when a photo's trip never went to its country, offering to add the stop.
- A trip's photos by day, beside its moments.
- More in the "Plan a trip" panel (a panel of its own since 15 Dec 2026, with room to spare; it asks only the name, dates and who's going, then opens the trip page): the stops added there, so a trip is planned in one place, and under each place when to go, from its country guide's best months. Your call on these or others.
- Copy or move photos between maps you own.
- Picking photos from a gallery for a print order, and videos as MP4 downloads if people ask.
- Time capsules: a note sealed on the map until a date.
- Then and now: two photos of one spot years apart, with a slider between them.
- Write my trip's story: an AI draft from the stops, dates and moments.
- A legacy contact, and memorial maps.
- A calendar feed of planned trips.
- Life's One Shots: a photo per traveller on a family's map, and the lists' share picture using your own photos.
- The passport's travellers page: countries per traveller, and a photo uploaded just for it.

**Collecting and counting**
- National parks as a collection, the US's 63 first.
- The Travelers' Century Club's 330 and NomadMania's regions as counts, once they say we may.
- The bucket list's maybe ideas (feature-plan.md, "A bucket list").
- Vs mode: a family map's travellers against each other, inviting by email, and the starter removing someone.
- Friends challenges: inviting by email, and the starter removing someone.
- Editors seeing who else has access to a map.
- Child logins a parent manages, with no email address, if asked for.

**Bringing travels in**
- Import from Google Maps Timeline.
- Switch from other map apps: Visited, Been, or a pasted list of countries.
- The photo scan of a whole photo library, beyond job 17's folder.
- The photo scan on phones, once we've checked what each phone's photo picker keeps of the location.
- The photo scan suggesting trips from photos close together in time.
- Other languages: Spanish, French, German and Dutch.

**The look**
- The "This map can't be opened" screen's look for a map not found: the lost luggage tag, to judge (a dev page for each of its three reasons: `/dev/map-error/session`, `/not-found`, `/offline`; the boarding pass and the departures board are liked; more ideas in [feature-plan.md](feature-plan.md), "Left from features already built").
- Ivory cards on the atlas pages, or your own direction: keep the blue page and change the bar's and footer's colours.
- An animated world map on the home page (from before the globe; you mentioned "that humming bird").

**Things to sell** ([business/PRINT-SHOP.md](business/PRINT-SHOP.md))
- Later in the print shop (job 20, after the poster, postcards and photo products): prints of the country posters, photo books (Gelato), a child's travel book, and the map on a tote bag or fridge magnet.
- A logo shop, which needs a simple one-colour mark first.
- Scratch-off maps with no stock: an affiliate link, a dropshipper, or our own printed poster of your map.

**Getting the word out** (GO-LIVE sections 8 and 10)
- A beta group of 50 to 100 people with First Class free, four weeks before launch. It also gives the Pricing and home pages their quotes: each one's words, first name, where they're from and plan go in `client/src/utils/data/membersSayData.js` with the day and way they said yes (the file says how). Nothing shows until there's one.
- Instagram's "Add Yours" sticker: "How many countries have you been to?" with the story card.
- Free printable checklists for Pinterest: every country, the US states, the World Heritage Sites.
- A yearly travel report from all maps, with nobody named (needs a line in the privacy policy first).
- A short email each week to travel agents and wedding planners, once bulk gift codes are built.
- Guest spots on travel podcasts and indie-founder podcasts.
- Seasonal pushes: Valentine's Day, Mother's and Father's Day, World Heritage Day, Black Friday.
