# To do

Everything still to do on My Planet View, in one list: what to build next, what's waiting on you, what's needed before launch, and the ideas not built yet. Only open items are here. When one is done, it comes off.

The details stay where they were written:
- each job's plan and tests: [JOBS.md](JOBS.md), by job number;
- each idea's background: [feature-plan.md](feature-plan.md), "Ideas not built yet" and "Left from features already built";
- what's been built, and the plans it was built from: [HISTORY.md](HISTORY.md);
- the guides' doubtful facts: [WAITING-ON-YOU.md](WAITING-ON-YOU.md);
- the launch steps: [launch/LAUNCH-CHECKLIST.md](launch/LAUNCH-CHECKLIST.md);
- the launch plan: [launch/GO-LIVE.md](launch/GO-LIVE.md).

Last updated: 15 Dec 2026.


## 1. Build next

In order: the jobs that most directly turn visitors into paying members come first.

1. **Prices in the visitor's own currency** (job 5): our own round prices in each currency, with a picker on the Pricing page. Waits on your price list (section 2).
2. **A link-in-bio address** (job 9): `<domain>/@name` for a map shared by link. Waits on the name and domain.
3. **Emails that keep people, and pause instead of cancel** (job 13; the plan is [business/EMAIL-PLAN.md](business/EMAIL-PLAN.md)). Waits on the marketing question (section 2).
4. **The numbers that show whether the prices are right** (job 21): on the admin overview, paying members by plan and by monthly or yearly, how free trials end (paid or cancelled), and cancellations month by month.
5. **Reviews on Trustpilot** (job 18): a free business account for the domain, every paying member asked the same way a month after their first payment (never only the happy ones, never for a reward), a review link on the account page, and the reviews on the Pricing page through "What members say". Waits on the name and domain.
6. **The print shop joined to the map** (job 20; its own pages, `/shop`, were built 11 Dec 2026): the map's poster as a print, printed postcards from the postcard maker, and a photo on the map ordered from the map. When you say.

## 2. Your decisions

Each one has a default in the code, so nothing is stuck meanwhile.

- **The name.** The domain, the social handles, the Trustpilot page and the launch all wait on it. Check the domain, handles and trademarks on the day you choose it (GO-LIVE section 1).
- **Prices in other currencies:** the amounts (job 5 suggests USD, EUR, CAD and AUD) and which currency the pre-built Pricing page shows first (suggested: US dollars). Until then, pounds.
- **EU VAT:** filed yourself through the EU's non-Union OSS scheme, or through a merchant of record such as Paddle ([business/VAT.md](business/VAT.md)). It also decides whether the euro prices include VAT, and covers the print shop's sales to the EU (the shop posts everywhere Printful does; [business/VAT.md](business/VAT.md) question 8).
- **Affiliate and print partners:** which ones to join (Booking.com, GetYourGuide, a print partner…). Until you import their offers, no offer cards show on the live site.
- **What an offer link tells the partner:** keep sending a planned trip's first stop and dates (as built), or send only the country.
- **The daily landmark's #1:** 9 December 2026 as built, or moved to launch day so the first players see #1 (`DAILY_FIRST_DAY` in `client/src/utils/daily/dailyRules.js`).
- **The capital cities checklist's defaults** (job 19, built 10 Dec 2026 with them): each of a country's several capitals ticked on its own, territories and the UK nations' capitals counted apart from the UN's 193, nothing in the passport, and Israel's, Palestine's and Western Sahara's capitals held back until the guides' Israel and Palestine wording is read (so the count reaches 192 of 193 at most until then). Say if any should differ.
- **Pressing through the landmark models on a country's map:** a press on a model's see-through parts goes to the state under it (the model itself still opens its card), or every press goes through and the card opens only from the list (WAITING-ON-YOU.md section 7). Until then, the whole picture opens the model's card.
- **Netlify's HUD script** (`/.netlify/scripts/hud`): it makes the live site's only console error (the CSP blocks its frame). Turn it off in Netlify's settings.
- **"On this day" and "Welcome home" as marketing:** UK law (PECR) may count them as marketing emails. Check with whoever reviews the terms; an opt-out at sign-up would settle it. Job 13's emails depend on the answer too.
- **Special offers without the box (with your lawyer):** may free accounts get the deal emails unless they tick "Don't send me offers" (the "soft opt-in"), or only those who tick "Email me special offers", as now? The question to ask: "Does a free account with paid upgrades count for the soft opt-in, given the EU court's Inteligo Media ruling?" The soft opt-in needs the address collected "in the course of a sale or negotiations for a sale". The EU court's Inteligo Media ruling (C-654/23, November 2025) counted a free account with no obligation to buy, on a site selling full access, as a sale, though it said the rule is read narrowly; it doesn't bind the UK, where the ICO names a free trial as "negotiations" and says nothing of free accounts. If yes, the box turns round to "Don't send me offers" (PECR regulation 22(3)), the unsubscribe link in every email already there. The same answer settles the question above on "On this day" and "Welcome home". The US needs only the unsubscribe link; Canada's and Australia's rules not checked. The offers are built (docs/API.md "Special offers").

## 3. Your proofreading

- **The next 20 country guides:** United Kingdom, Belgium, Austria, Czechia, Poland, Hungary, Denmark, Norway, Sweden, Finland, Malta, Cyprus, India, Indonesia, South Korea, China, South Africa, Kenya, Brazil and Argentina. Read them in `npm run dev` at `/countries/<name>` and say which pass. The facts worth your eye are in WAITING-ON-YOU.md section 1.
- **The other 186 guides,** batch by batch (WAITING-ON-YOU.md section 1b), including the Israel and Palestine wording, read for neutrality.
- **Before those 186 are published:** Claude runs the festival photo search for them (`festival-photos.mjs` hasn't been run on them yet).

## 4. Before launch

**[block]** marks what the launch can't go ahead without. The steps are in LAUNCH-CHECKLIST.md.

**Now, on the test site** (while Stripe is in test mode)
- **[block]** Run `npx prisma migrate deploy` on the live test database before the newest code reaches it, and on your local one. The newest migrations (9 to 15 Dec 2026) are `20261209120000_founding_places`, `20261209140000_creator_bounties`, `20261210120000_signup_source`, `20261210140000_capital_visits`, `20261210160000_bucket_list`, `20261211140000_traveller_home_and_portrait_upload`, `20261214120000_map_bin`, `20261215120000_goa_part_of_india`, `20261215140000_moment_people_met` and `20261215160000_photo_tags` (the print shop's is below), and the code reads the tables and columns they add: without them, the promo codes and billing pages fail, and so does anything that reads an account's profile, opens a map, lists its moments or its photos.
- **The print shop** (11 Dec 2026): set `PRINTFUL_API_KEY`, `PRINTFUL_STORE_ID`, `PRINTFUL_WEBHOOK_TOKEN` and `SHOP_BASE_CURRENCY=GBP` on Vercel too (leave `SHOP_PRINT_TEST_ORDERS` empty), run `npx prisma migrate deploy` for `20261211120000_shop_orders`, then from `server/`, with `DOTENV_CONFIG_PATH` set to the live env file (so its webhook token is Vercel's), `npm run shop:webhook -- https://my-planet-view.vercel.app` (Printful's webhook) and `npm run shop:check` (Printful's cost beside our price for every size, ordering nothing). While Stripe is in test mode, an order paid with a test card reaches Printful as a draft, never printed or charged: try one end to end, then delete the draft in Printful.
- **[block]** In Stripe's test mode, add `invoice.paid` to the webhook's events, and check `charge.refunded` is there. Without `invoice.paid`, no creator's payout is ever counted.
- Try a creator's payout for real in test mode: sign up with a creator's code, pay for Business monthly, and move a Stripe test clock on a month so it's paid twice. `/admin/creators` should show it waiting, payable 14 days later. Then refund a payment in another round and check its payout is cancelled.

**The name, the legal text and the content**
- **[block]** Register the domain and put it in `constants.js` and `siteConstants.js`.
- **[block]** The operator details in `constants.js` are the ones you want published.
- **[block]** A licence for the travel font (SF Comic Script) that allows web use, or another face. Then convert it to woff2. Change the server's copy too.
- **[block]** The posters, the map style backgrounds and the logo are yours to publish.
- **[block]** The legal text reviewed by you or someone qualified, payment terms included (plans, renewing and cancelling, refunds, gifts, "Invite a friend", free trials). Check too whether the UK's new subscription rules (Digital Markets, Competition and Consumers Act 2024) need more. And whether the privacy policy should say that a follower of a creator's code has their payments counted towards the creator's payout, with Stripe's fingerprint of their card kept to spot the same card twice (never the card itself, and never shown to the creator).
- **[block]** The ICO Children's Code self-assessment.
- Real profile links in `links.js`, or leave it empty.
- Every claim on the home, About, FAQ and Pricing pages matches what the site does.
- **When the pages other than the map are written properly,** say it (your line, 13 Dec 2026): "No creepy AI learning about you from your photos and making playlists." True today: a photo is read only for its date and place, in the browser. Keep it true: the ideas list's "Write my trip's story" works from stops, dates and moments, and must never look inside the photos.
- Each indexable page's description says what the page answers.
- Each January: move the magnetic poles' pins to that year's positions (the admin overview reminds you).

**Accounts, creators and the launch** (GO-LIVE sections 3 to 5)
- Reserve every social handle the day the name is chosen.
- A demo map on the live site with link sharing on, for launch posts, Hacker News and the press.
- 20 to 30 videos made ahead from the demo map.
- **[block]** Read the creator agreement's new section 8, "Payment for paying followers" ([business/CREATOR-AGREEMENT.md](business/CREATOR-AGREEMENT.md)), before any creator agrees to it. Section 10 has a line Claude added for you to keep or take out: "When the agreement ends, we still pay what has already counted, with the next monthly payment."
- Creator wave 1 contacted three to four weeks before launch, with their First Class accounts. Link each creator's own account on their code (the promo codes page, "Creator's account"), so their own payments never earn a bounty.
- **Creator payouts, once a month:** the Creator Payouts page (`/admin/creators`), "Download what's due", pay each creator in dollars by PayPal or Wise, then "Mark paid" with the payment's reference. Look at any follower held for the same card as another, and pay or cancel it.
- Product Hunt's gallery, video and first comment written ahead; BetaList submitted early.
- Launch week: Product Hunt, Show HN, r/SideProject, Indie Hackers and AlternativeTo; r/InternetIsBeautiful with the daily landmark game.

**Payments (Stripe)**
- **[block]** An account, the products and prices in pounds, the `STRIPE_*` keys, and the webhook with its events (`charge.refunded` and `invoice.paid` too: `invoice.paid` counts creators' bounties).
- **[block]** The founding members' prices: four more Stripe prices on the Business and First Class products, £4.49 a month, £35.99 a year, £5.99 a month and £47.99 a year (15 Dec 2026: a quarter off, for the first 250), set as `STRIPE_PRICE_REGULAR_FOUNDING_MONTH`, `STRIPE_PRICE_REGULAR_FOUNDING_YEAR`, `STRIPE_PRICE_PREMIUM_FOUNDING_MONTH` and `STRIPE_PRICE_PREMIUM_FOUNDING_YEAR` (`server/.env.example`). Until all four are set, the offer is off and everyone sees the usual prices.
- Review the terms' "Founding members' price" section (1.8.0) with the payment terms.
- **[block]** The customer portal cancels at the end of the period, Stripe's renewal reminder emails are on, and failed payments end by cancelling.
- **[block]** One full round in test mode, then live: pay for Business, add an extra map, switch to yearly, cancel, and check the maps lock with nothing deleted.
- Try "Invite a friend"'s Stripe credit for real in test mode: a friend's trial running into a paid month.

**Storage, server and email**
- **[block]** Two R2 buckets of the site's own, the public one on a custom domain.
- **[block]** Upload the repo's `assets/media/` to the public bucket (`npm run media:upload`): posters, landmark, festival, One Shot and postcard photos.
- **[block]** CORS on the private bucket (`setPrivateBucketCors.js`), and check the public one's.
- **[block]** The security policy (CSP) names the real hosts: the API, the R2 upload address and the media domain, narrowed from Cloudflare's whole domains.
- `STORAGE_PUBLIC_HOST` and `VITE_MEDIA_CDN` set to the public bucket's domain.
- **[block]** Every key in `server/.env.example` set on Vercel for production.
- **[block]** The API on `api.<domain>`. Then drop the Netlify pass-through rules and switch the login cookie to `sameSite: 'lax'`.
- **[block]** `npx prisma migrate deploy`, then `npm run db:reference`, then `npm run seed:live`.
- **[block]** The domain verified in Resend, and one of each email (verification, password reset, share invite, contact form) arrives in your inbox.
- Your own admin account verified and active, so the daily jobs' failure emails reach you.
- **[block]** Cloudflare Stream: turned on, its keys, the signing key and the webhook. Then upload one video by hand to see which upload address it uses (WAITING-ON-YOU.md section 4), and one each from an iPhone and an Android phone.
- On the live site's `/admin/themes`, press "Fill the empty months".
- Travel offers: join the partners, import a real offers file, and click one card of each kind. The disclosure is in the terms and the FAQ, and every card says "Ad".

**The client build and hosting**
- **[block]** The client env files keep only `VITE_API_URL`, `VITE_MEDIA_CDN` and `VITE_ANALYTICS_ID`.
- **[block]** `npm run build` passes; upload all of `client/dist/`, `.htaccess` included.
- **[block]** Every subdomain opens over `https://`.
- **[block]** `npm run check:seo -- --live https://<domain>` passes.
- The signed-in pages open from a direct link.
- Lighthouse on mobile for each public page.
- On Netlify: `curl -I` on an `/embed/` address shows `frame-ancestors *`.

**Try it for real** (on real phones and computers, signed out, as a new account, and in portrait)
- Sign up, verify, set up the map, reset the password, change the email, delete the account.
- The map with a mouse, a trackpad, one finger and two; countries; uploads (does an iPhone keep the location in Safari and Chrome?); trips; the passport (pins round in Safari); slideshows; badges.
- A promo code's two free months; sharing by email and by link; link previews in WhatsApp, iMessage and Facebook's Sharing Debugger; "Download my data"; adding the site to the home screen, and offline.
- The Polarsteps import with a real download.
- R2: a presigned upload of the wrong size gets refused; deleting many files at once works; travel copies' copy inside the bucket works.

**Measurement**
- Google Search Console and Bing Webmaster Tools, with the sitemap submitted.
- **[block]** IndexNow once live: `npm run indexnow -- --all`.
- **[block]** GA4: `VITE_ANALYTICS_ID` set, and in GA's admin: "page changes based on browser history events" off; `sign_up`, `start_trial` and `purchase` as key events; Stripe's checkout as an unwanted referral; custom dimensions for the events' parameters (`method`, `content_type`, `group_type`, `achievement_id`, `plan`, `interval`, `item`, `status`, `promotion_id`, `creative_slot`; `done` and `items` as custom metrics, the bucket list's `tick_bucket_list`), or they don't show in reports; 14 months' data retention; your own visits filtered out; Search Console linked.
- The privacy policy names the cookies and events the site uses.
- A launch-day baseline recorded, Search Console checked weekly for two months, and a plan for the first outside links.

## 5. Ideas not built yet

None of these is agreed or scheduled.

**Selling and keeping members**
- The yearly price first: shown as a month ("£4.08 a month, paid yearly"), with the plan choice starting on yearly.
- Count who reaches a limit: the admin overview counts the free accounts that hit a plan limit, and how many then paid.
- The Pricing page saying "Business keeps your original photos, as you took them".
- A creator's own page: their code's sign-ups, free months, paying followers and payouts.
- R2's cheaper Infrequent Access storage for originals, which are rarely opened.
- An unlimited plan above First Class, or First Class with no photo cap and storage sold as an add-on.
- Gift codes in bulk for travel agents, tour operators and wedding planners.
- One free trial per card (Stripe's card fingerprint), if people abuse trials.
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
- The supporter badge as a rendered enamel pin, if the live site turns out slow on real phones.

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
