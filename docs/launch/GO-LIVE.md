# Going live

Written 7 Dec 2026. This is the plan for launch day and the year after it. **The goal:** 1,000 paying members within a year of launch day (Business or First Class, half and half if possible), with very little spent on ads.

| What | Where |
| --- | --- |
| The technical steps | `docs/launch/LAUNCH-CHECKLIST.md` |
| The site's jobs | `docs/todo.md` |
| What to say about the site | `SELLING-POINTS.md` |
| The creators | `CREATOR-LIST.md` and `CREATOR-AGREEMENT.md` |

## Going live, step by step

In order, one task a line; a task with several steps links to the doc that has them. When one is done, it comes off. **(Claude)** marks Claude's; the rest need you.

### The domain and the name
1. The domain is set up (26 Dec 2026: DNS on Cloudflare; the site and the mailboxes on InMotion; `api.` on Vercel; `media.` on the public bucket). No coming-soon page: the real site goes straight up (the user, 26 Dec 2026). Cloudflare's settings checked (26 Dec 2026): SSL "Full (strict)", email obfuscation off, Rocket Loader off, every crawler category allowed. Left: before the first upload, the launch build's addresses on `api.` and `media.` ([seo/NEXT-STEPS.md](../seo/NEXT-STEPS.md) section 1); once it's up, disable the public bucket's `r2.dev` address.
2. Reserve every social handle for My Planet View, the same everywhere if possible (section 1 below).
3. Trustpilot's proof of identity: in Trustpilot Business, Settings, Profile page, "Confirm company details". The rest of the profile is done (26 Dec 2026, [business/PROFILES.md](../business/PROFILES.md)).
4. Decide whether to register "My Planet View" as a UK trade mark (classes 42 and 9, £220): see [business/TRADE-MARK.md](../business/TRADE-MARK.md).

### Legal, rights and content
5. Have the terms and privacy policy reviewed and the open questions answered: see [launch/LEGAL-REVIEW.md](LEGAL-REVIEW.md).
6. Decide EU VAT with an accountant: see [business/VAT.md](../business/VAT.md). It also decides whether the euro prices include VAT.
7. Get a web licence for the travel font (SF Comic Script), or choose another face ([launch/LAUNCH-CHECKLIST.md](LAUNCH-CHECKLIST.md) section 1).
8. Check every claim on the Home, About, FAQ and Pricing pages is true, each page's description says what it answers, and `links.js` has your real profile links (or none).
9. Pay the ICO's data protection fee at ico.org.uk (about £52 a year for a small business): the law asks it of any business holding people's personal data, and the site holds accounts, emails and photos.
10. HMRC: My Planet View's income goes on your Self Assessment as a sole trader. If you already file one (for Byte Toast Studio), add it there as a second business; if not, register by 5 October after the end of the tax year you start trading in.

### The database and prices in every currency
11. Once the new Stripe account is set up (the Stripe step below): `DOTENV_CONFIG_PATH=.env.production npm run stripe:currencies -- --create` in `server/` with the live keys in that file (`--create --check` first), then the new `STRIPE_PRICE_*` ids it prints in Vercel and that file. The production database needs nothing extra: `npx prisma migrate deploy` runs every migration.

### The services on the domain
12. Resend's webhook (mailboxes, Resend account, domain and `EMAIL_FROM` done 26 Dec 2026): once the webhook code is live on Vercel, add a webhook in Resend to `https://api.myplanetview.me/api/emails/resend-webhook` with the `email.bounced` and `email.complained` events, and its signing secret as `RESEND_WEBHOOK_SECRET` in Vercel and the live env file (docs/API.md "Bounces").
13. Stripe, live: a new Stripe account for the company (the user, 26 Dec 2026), then its products and prices (founding and other currencies included), the webhook and its events (to `https://api.myplanetview.me/api/billing/webhook`; its signing secret as `STRIPE_WEBHOOK_SECRET` in Vercel and the live env file, then redeploy: until then the live API turns Stripe's messages away as "Invalid webhook signature"), the customer portal (with cancelling turned on: the account page's Economy ticket opens Stripe's cancel page), renewal reminders, failed payments ending in a cancel (LAUNCH-CHECKLIST section 3).
14. Mux (videos): both environments are made and the dev one's token and signing key are set (25 Dec 2026). Left: the production environment's access token and signing key, in the live env file and Vercel; then, once the Mux code is live on Vercel, the production webhook (Settings, Webhooks, to `<live API>/api/videos/stream-webhook`) and its signing secret as `MUX_WEBHOOK_SECRET`; a card on the Mux account before launch (LAUNCH-CHECKLIST section 3).
15. Printful's webhook (the print shop; not set up yet, as the shop was only tried locally): once the shop's code is live on Vercel, with `PRINTFUL_API_KEY`, `PRINTFUL_STORE_ID` and `PRINTFUL_WEBHOOK_TOKEN` (a random string of your own) in Vercel and the live env file, run `DOTENV_CONFIG_PATH=.env.production npm run shop:webhook -- https://api.myplanetview.me` in `server/`, then `DOTENV_CONFIG_PATH=.env.production npm run shop:webhook -- --status` to see what Printful has. It tells the site when an order is posted, fails, is cancelled, is put on hold or its parcel comes back. Without it, buyers never get the "on its way" email, orders stay "with the printer" for good, and the admins hear nothing about failed, held or returned ones (docs/API.md "The print shop").
16. Billing alerts on Vercel, Cloudflare (R2), Mux and Resend, so a spike in use, or abuse, doesn't surprise you on the bill.

### Filling production
17. Update the database, load the countries and landmarks, then add your account and the special accounts (LAUNCH-CHECKLIST section 3).
18. Upload the posters and photos to the public bucket (`npm run media:upload`; LAUNCH-CHECKLIST section 2). Both buckets' CORS is done (26 Dec 2026).
19. Check your own admin account is verified and active, so the daily jobs' failure emails reach you. Then set up two-step sign-in on it (the account page, "Two-step sign-in") and keep its backup codes somewhere other than your phone: the admin pages need it (31 Dec 2026). Every other staff account does the same before it opens the admin pages.

### Build and host
20. Build the site and upload all of `client/dist/`, `.htaccess` included (LAUNCH-CHECKLIST section 4).
21. Check every subdomain opens over https.
22. Run `npm run check:seo -- --live https://myplanetview.me` until it passes.
23. Uptime alerts: a free monitor (UptimeRobot or similar) on `https://myplanetview.me` and `https://api.myplanetview.me/health` (it checks the database too), emailing you when either goes down. Then, the day after going live, once the 04:00 clean-up and the 08:00 emails have each run once, add one more on `https://api.myplanetview.me/health/daily-jobs`: it fails when either daily job hasn't run for 26 hours, for example if Vercel's cron stops or `CRON_SECRET` is missing or wrong on Vercel, which otherwise tells nobody (docs/API.md "Health checks"). Added sooner, it shows as down until both jobs have run.

### Try it for real
24. Try everything on real phones and computers, signed out, as a new account and in portrait (LAUNCH-CHECKLIST section 5).
25. Check one of each email arrives: verification, password reset, share invite and contact form.
26. Upload one video by hand and tell Claude which upload address it used; then one from an iPhone and one from an Android phone.
27. Bring in a real Polarsteps download on `/import`.
28. R2 for real: an upload of the wrong size is refused, deleting many files at once works, and copying travels to another map works.
29. Run Lighthouse on mobile on each public page.

### Payments live
30. Swap in Stripe's live keys and do one full round live: pay, add an extra map, switch to yearly, cancel, and "Cancel and refund" on the account page (the money back, Economy at once). In test mode first, a friend's trial running out into a paid month, so the inviter's month of credit goes through Stripe's customer balance (14 days later, from the daily clean-up).
    - Before that round, in the live Stripe account (28 Dec 2026, the user's wishes): **Settings → Branding**: icon `client/public/brand/logo.png` (leave the wide Logo empty, or it replaces the stamp and name), brand colour `#04295b` (the site's navy: the payment page's left side), accent colour `#742015` (the main buttons' burgundy: Stripe's Pay button), and a serif font if one's offered. And **Settings → Billing → Customer portal**: turn off pausing a subscription (the site counts a paused plan as Economy anyway). And **Settings → Customer emails**: turn on "Refunds", so someone who presses "Cancel and refund" gets Stripe's receipt for it.

### Measurement
31. GA4, after launch (the rest was set up 26 Dec 2026; LAUNCH-CHECKLIST section 6):
   - Do the Realtime check, then set the Internal Traffic filter to Active.
   - Mark `sign_up`, `start_trial` and `purchase` as key events once each has happened.
   - Link Search Console under Product links (it's verified).
32. Once the site is uploaded, submit `https://myplanetview.me/sitemap.xml` in Google Search Console and Bing Webmaster Tools. Both are verified (26 Dec 2026) by DNS records in Cloudflare: Google's TXT on the root and Bing's CNAME `d4c850b7…` to `verify.bing.com`. Keep both records. The day's other checks (crawlers let in, the live pages' SEO check) are in [seo/NEXT-STEPS.md](../seo/NEXT-STEPS.md) section 2, and the first weeks' in section 3.
33. Once live, send every page to IndexNow once: `npm run indexnow -- --all`.
34. Record a launch-day baseline: indexed pages, Lighthouse scores, brand searches. If the launch falls inside Google's January 2027 core update, take it once the update ends.

### Promo material, around launch (going live about 28 Dec 2026)
35. Make the promo material: see [launch/PROMO-MATERIAL.md](PROMO-MATERIAL.md). In the same session, take the pictures of the site that the site itself shows (the founding members' card's is a stand-in until then): see [design/SITE-PICTURES.md](../design/SITE-PICTURES.md).
36. Make the first 30 videos: see [launch/LAUNCH-VIDEOS.md](LAUNCH-VIDEOS.md).
37. Submit to BetaList as soon as the words and a screenshot are ready: its free queue takes weeks, so the listing comes after launch.
38. Contact creator wave 1 in the first week after launch (PROMO-MATERIAL section 8), and link each creator's own account on their code (the admin's promo codes page, "Creator's account").
39. Once the site is live on its domain, apply to the affiliate partners and import their offers: see [adverts/ADS-AND-AFFILIATES.md](../adverts/ADS-AND-AFFILIATES.md). Affiliates fill the gallery's ad space until an advertiser books it (decided 19 Dec 2026). Card views are counted and shown on the admin's Ad Analytics page.
40. When the beta group's first quotes go into `MEMBER_QUOTES` (`client/src/utils/data/membersSayData.js`), add a line under "What members say" saying they're friends and family who tested the site on free accounts, or a card's "First Class member" reads as someone who pays.

### Launch week
41. Post on Product Hunt, Hacker News (Show HN), r/SideProject, Indie Hackers and AlternativeTo, and the daily landmark game on r/InternetIsBeautiful (section 4 below).

### After launch, every week, month or year
- **Every Friday:** the admin overview's sign-ups by source; make more of what works (section 5 below).
- **Weekly for two months:** Search Console, and a plan for the first outside links.
- **Every month:** pay creators: `/admin/creators`, "Download what's due", pay each in dollars by PayPal or Wise, then "Mark paid" with the payment's reference. Look at any follower held for the same card as another, and pay or cancel it.
- **Every January:** move the magnetic poles' pins to that year's positions (the admin overview reminds you).

## 1. The name first

The name is **My Planet View**, at **myplanetview.me** (the user's decision, 19 Dec 2026). The site uses both already: the domain is in `constants.js` and `siteConstants.js`. What's left, together:
- **The domain.** Register myplanetview.me, with `www.` redirecting to it.
- **The handles,** the same everywhere if possible: TikTok, Instagram, YouTube, Pinterest, Facebook, Threads, X, and a subreddit name.
- **Trademarks.** Search the UK IPO, the USPTO and the EUIPO in the travel and software classes. What registering means, the classes, the costs and a first check of "My Planet View": `docs/business/TRADE-MARK.md`.
- **Rivals.** No travel app or site with a similar name.

Reserve every handle at once, even the ones you won't use yet. Then follow `docs/launch/LAUNCH-CHECKLIST.md`: the CSP and the email domain in Resend.

## 2. How we get to 1,000

**The sums:** 1,000 paying members means about 20,000 sign-ups at 5% paying, or 40,000 at 2.5%. That's 55 to 110 sign-ups a day across the year. Two things move it most:
- **Free trials, with a card** (the user, 7 Dec 2026: a trial takes a card and is paid from day 31 unless cancelled; built without one that morning, changed the same day by HISTORY.md job 12, docs/API.md "Free trials"). In RevenueCat's 2026 figures, about four in ten people who start a trial of about a month go on to pay, against about one in fifty free sign-ups with no trial. Those are trials that take a card, as ours will.
- **Yearly plans.** Some monthly members cancel every month, so reaching 1,000 at the end of the year means winning more than 1,000. The yearly price is about four months free (since 15 Dec 2026: £47.99 and £63.99 against £5.99 and £7.99 a month); make it the first choice everywhere. That brings in less per member than monthly, so watch the split (job 21).

**Where the sign-ups come from.** None of these is mass advertising: it's effort, a few features, and creators paid only for paying members.

| Source | What it takes | Target for the year |
| --- | --- | --- |
| Creators | Waves of outreach; free First Class plus $5 or $10 per paying follower (section 7) | 8,000 |
| Our own posts | A short video a day on TikTok, Reels and Shorts (section 5) | 5,000 |
| Shared links | Every shared map, postcard, slideshow, game and Vs comparison carries "Make your own map" (HISTORY.md job 3) | 3,000 |
| Search and Pinterest | Country guides, "Where to go in <month>", pins | 2,500 |
| Launch sites and communities | Section 4, then answering people on Reddit and in Facebook groups | 1,500 |

These targets are for steering, not forecasts. Each month, compare them with the admin overview's sign-ups by source (job 3), move effort to what works, and drop what doesn't.

## 3. The six weeks before launch

- **Build what sells** (`docs/todo.md`):
  - jobs 1 to 4: trials, the upgrade dialog, sign-up sources, analytics;
  - job 7: story pictures;
  - job 8a, the map reveal video, if there's time. It's the best post there is.
- **Make a demo map on the live site** with link sharing on, full of real-looking travels. It's for launch posts, Hacker News and press, so people can look without signing up.
- **Get the accounts ready** (section 5), with 20 to 30 videos made ahead from the demo map.
- **Contact creator wave 1** three to four weeks before (section 7), with their First Class accounts, so they've used the site before they post in launch week.
- **Get the launch sites ready** (section 4):
  - Product Hunt: the gallery pictures, a 60-second video, and the first comment, written ahead;
  - BetaList: submit early, as its free queue takes weeks.

## 4. Launch week

Check each site's current rules before posting. They change, and a broken rule gets the post removed.

| Site | What to post | Notes |
| --- | --- | --- |
| Product Hunt | The launch: tagline, gallery, video, your first comment | Its day starts at 00:01 Pacific time. Be there all day to answer every comment. A weekday brings more visitors; a weekend is easier to rank on. |
| Hacker News, as "Show HN: …" | The demo map's link and a short, plain post on how it's built and why | Its guidelines ask that people can try the thing without signing up, hence the demo map. Answer comments for hours. |
| r/SideProject | What you built and why, with a picture | It allows self-promotion. |
| Indie Hackers | A product page and a post about building it | Also a place to report progress month by month. |
| BetaList | Submitted weeks before (section 3) | Listed when its queue reaches it. |
| AlternativeTo | Listed as an alternative to Polarsteps, been and Visited | It brings search traffic for years. |
| r/InternetIsBeautiful | Only the daily landmark game (`/daily`) | It wants things people can use at once, with no sign-up. |
| Smaller launch sites | Uneed, Microlaunch | If time allows. |

The same week:
- creator wave 1 posts;
- our launch video goes on every account.

## 5. Social media plan

**Accounts**, made now the name is chosen:
- **TikTok, Instagram and YouTube (Shorts):** the main three. The same video goes on all of them.
- **Pinterest:** the country guides, the months, the posters. Pins keep bringing visitors for months.
- **Facebook:** a page, mainly for groups, and for ads later if ever wanted.
- **Reddit:** an account for helping people, not for adverts.
- **Threads and X:** copies of the main posts, low effort.

**What we post, in seven kinds:**
1. **Map reveals.** "POV: my map after 12 years of travel", made with the reveal video (job 8a). Use the demo map, or members' maps only with their permission.
2. **The 3D models,** one a day:
   - "Can you name this landmark?";
   - "Every country has a model on its map. Here's Peru's."

   There are 885, so years of posts.
3. **The passport and postcards:** pages flicked through, stamps landing, a postcard written and turned over.
4. **Places and months:** "Where to go in March" and "Five things to know before Japan", taken from the guides, with the guide's link in the bio.
5. **Games:**
   - a photo from Guess where I was: "Which country? Answers in the comments";
   - a Vs medal table;
   - "How many of the UN's 193 have you been to?"
6. **One thing in 15 seconds:** the strings, the map styles, the poster, a celebration.
7. **The seasons** (section 8).

**How often:**
- TikTok, Reels and Shorts: one video a day;
- Pinterest: 5 to 10 pins a day, scheduled ahead;
- Facebook: three times a week;
- Reddit: answering and helping. Only post our own things where a community's rules allow it.

**The week** (about 8 to 10 hours):
- **Monday:** plan and record the week's 7 videos in one sitting, and schedule the pins.
- **Every day:** post, and answer comments that day.
- **Friday:** read the numbers (the admin overview's sign-ups by source, GA's paths) and choose one thing to change.

**Free tools:**
- CapCut to edit;
- Meta Business Suite to schedule Instagram and Facebook;
- TikTok's scheduler on the desktop site;
- Pinterest's own scheduler.

**What to measure:** sign-ups and payments by source (job 3), and link clicks with campaign tags (`utm_source=tiktok` and so on). Followers and views come second.

**Rules for every post:**
- **Never say "app".** It's a website you add to your home screen.
- **Never say "Scratch Map".**
- **Sounds:** a business account can only use the platform's commercial sound library, so use that or none.
- **Mark creators' posts as ads.** That's their job under the agreement; check they do it.

**Our own subreddit** (Goals.md, goal 5): later, once there are members to fill it. It's a place for questions, ideas and showing maps off. An empty one looks worse than none.

## 6. The year, quarter by quarter

Month 1 starts on launch day. Each quarter ends with a checkpoint. If we're under half of one, change the plan rather than wait: more creators, a different kind of post, or a small paid boost of a video that's already doing well (only with your OK).

| Months | Focus | Checkpoint (running totals) |
| --- | --- | --- |
| 1 to 3 | **Find what works.** The launch sites, creator wave 1 (the UK, the US, Canada, Australia), a post a day, a weekly look at the sources, then fix the biggest drop-off in the funnel. | 3,000 sign-ups, 100 paying |
| 4 to 6 | **More of what worked.** Creator wave 2 (more of the kind of creator who sold in wave 1), the reveal video and story pictures in daily use, Pinterest every day. | 8,000 sign-ups, 350 paying |
| 7 to 9 | **Wider.** Creator wave 3: people who post in English from everywhere else (India, the Philippines, Singapore, Nigeria, South Africa, and Europeans posting in English). Summer content. | 14,000 sign-ups, 650 paying |
| 10 to 12 | **The big season.** Black Friday and Christmas gifts (a year of Business or First Class), the Christmas map, "Your year in travel" in December and January: the year's biggest sharing moment. | 20,000 sign-ups, 1,000 paying |

Paying lags sign-ups by a month or so (the trial), so the first quarter's paying number is the lowest.

**What to watch, beside the totals:**
- how many sign-ups start a trial;
- how many trials turn into payments;
- which limits sell, from GA's `select_promotion` (the upgrade dialog, built 7 Dec 2026);
- yearly against monthly.

## 7. Creators

The list and the outreach tracker are in `CREATOR-LIST.md`; the terms are in `CREATOR-AGREEMENT.md`.

**The offer:** a free First Class account, plus $5 for each follower who pays for Business with their code and $10 for First Class. They're paid monthly, once we've earned it back (HISTORY.md job 6; the agreement gains this once the payouts are built). Their followers get their first two months free with the code (60 days, with a card; decided 9 Dec 2026), where everyone else gets a 30-day trial.

**The waves:**
- **Wave 1:** about 20 small and medium creators (10,000 to 200,000 followers) who already post maps, country counts or couple travel. UK first, then the US, Canada and Australia.
- **Wave 2:** more of whatever kind sold in wave 1.
- **Wave 3:** English-speaking creators everywhere else.

**What we ask for:** one honest post or video showing their own map, with their code and a link in the bio, marked as an ad. No script.

**Partners:**
- NomadMania and the country-counting clubs;
- honeymoon and wedding planners, for couples' maps and gift years.

## 8. The seasons

| When | What to push |
| --- | --- |
| January | "Your year in travel"; this year's travel goals (the wish list and planned strings); the Christmas map ends on 31 January |
| February | Valentine's Day: the couple's map, a year as a gift, the poster |
| March (UK) and May (US) | Mother's Day: family maps, the poster |
| 18 April | World Heritage Day: UNESCO collecting and the medals |
| June | Father's Day; planning the summer, "Where to go in July" |
| July and August | Postcards from wherever you are; Life's One Shots |
| 27 September | World Tourism Day |
| Late November | Black Friday: gifts |
| December | The Christmas map from 1 December, gifts, "Your year in travel" |

## 9. Budget

- **The domain.**
- **Creators' bounties.** They're paid only from members who've already paid us more (HISTORY.md job 6).
- **Optional paid boosts,** only with your OK and only for a post already doing well on its own: £20 to £50 to test.
- **No other ads.**

## 10. More ideas to talk over

Claude's suggestions when the user asked what else could help (7 Dec 2026). Nothing here is agreed yet; the features among them are in `docs/FEATURE-PLAN.md`, "Ideas not built yet".

- **A beta group before launch.** 50 to 100 people (friends, family, a post in a travel group), about four weeks before launch, with First Class free. They find the holes in sign-up, trials and paying; they give the first quotes for the Pricing page; and some become the first members who pay.
- **Instagram's "Add Yours" sticker.** Start a chain, "How many countries have you been to?", with our story card (HISTORY.md job 7). Members and creators answer with their own card, and every answer links back.
- **Printables for Pinterest.** A checklist of every country, of the US states and of the World Heritage Sites, as free PDFs with the site's link. Printables are among the most saved pins.
- **The yearly travel report.** Each January, counts from all maps with nobody named: the most visited countries by home country, the most stamped landmark, how many countries couples have been to together. Travel journalists and newsletters pick up stories like these. It needs a line in the privacy policy first.
- **Businesses that give gifts.** Once the bulk gift codes are built: a short email to a few travel agents, tour operators and wedding planners each week.
- **Podcasts and newsletters.** Ask to be a guest on travel podcasts and indie-founder podcasts. It's free, and a solo founder building a travel map is a story they like.
- **The daily landmark game** (`/daily`, built 9 Dec 2026): posted on r/InternetIsBeautiful and the launch sites, and its result squares are the post.
