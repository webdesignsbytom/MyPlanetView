# Pre-launch checklist

Work through this before My Planet View goes live. Items marked **[block]** stop the launch until they're done. The reasons behind the SEO items are in `docs/seo/SEO-PLAYBOOK.md`: the rules in section 3, its own launch checklist in section 4.1, and section 6.22 for a pre-rendered site like this one.

## 1. Identity and content

- [ ] **[block]** Point `myplanetview.me` at the site (bought on 20 Dec 2026). It is already the domain in the client and server constants; use the bare domain, with `www.` redirecting to it.
  - `client/src/utils/constants/constants.js`: `FULL_BUSINESS_URL`, `SHORT_BUSINESS_URL`, `DISPLAY_BUSINESS_URL`, `CompanyEmailAddress`.
  - `server/src/utils/constants/siteConstants.js`: `BusinessUrl`, which must be the same host (`server/tests/siteUrl.test.js` checks it).
- [x] **[block]** (26 Dec 2026: a sole trader, "Tom Brockington, trading as My Planet View", on the legal page with the address; the About page gives the stage name, Tom Harrison. Not a limited company, so no company number yet: add one if that changes.) The operator details in `constants.js` (`OperatorName`, `OwnerName`, address lines) are the ones you want published.
- [ ] **[block]** The travel font's licence allows web use on a public site. `client/src/assets/fonts/TravelFont/SFComicScript-Bold.ttf` (SF Comic Script, ShyFonts) came from the old my_planet site with no licence file. Check it, buy a licence, or swap the face in `styles/fonts.css`. The site ships it as a 22 KB woff2 (28 Dec 2026), made from the TTF beside it. The server has a copy too, for the link previews' pictures (`server/src/assets/fonts/`, beside Poppins made into TTFs, which is under the SIL Open Font Licence): swap both together.
- [ ] **[block]** The posters and backgrounds from my_planet (`assets/media/visitCountryPosters/`, `client/src/assets/images/pages/home/`, `map-styles/`) are yours to publish (the logo is the site's own stamp, drawn in code, since 26 Dec 2026): AI-generated or licensed. Every one of the 243 places has a poster (`utils/map/posterData.js`; checked 26 Nov 2026).
- [x] **[block]** Replace ByteToast's brand assets: the logo is the passport office stamp (26 Dec 2026). `node images/src/tools/stamp-icons.mjs` makes `client/public/brand/logo.png` (emails, structured data), `og-default.jpg` (1200 × 630) and all of `client/public/favicon/`, plus a maskable 512 px icon in the manifest. Check the share image in a link preview once the site is live.
- [ ] **[block]** The legal text (`client/src/utils/data/termsData.js`) has been reviewed by you, or someone qualified. It's a plain-English draft covering R2 storage, GPS kept only on originals, analytics only after consent, account deletion, the shared-map hand-over, and children (accounts from 13; 13 to 17 with a parent's or guardian's permission; an owner adding an under-18 editor confirms that permission).
- [ ] **[block]** The ICO's Children's Code (Age Appropriate Design Code) self-assessment is done, since teenagers can have accounts and be editors: private by default, photo locations shown only to editors, no nudging, no profiling. Record the outcome next to the legal text. See `docs/HISTORY.md`, "Children and editors".
- [x] **[block]** Every landmark in `server/prisma/seed/data/landmarks.js` is checked against Wikidata, each with its `// Wikidata Q…` item: 161 on 14 Nov 2026, the last 16 (Badaling, Malabo Cathedral, Fort George, Copán, Petra, Tien Shan, Ohrid, Timbuktu, Aïr and Ténéré, Kokoda Track, Trinidad, La Soufrière, Papaseʻea, Alhambra, Pamir, Old Sanaa) on 15 Nov. `client/src/dev/mock/data/landmarks.js` is a fresh copy.
  - Where one point can't describe the place, the file's header names a stand-in that travellers photograph, and the two ranges are named after theirs: "Tien Shan (Ala-Archa)" (15 km) and "Pamir (Lake Karakul)" (30 km). Kokoda Track is centred on Efogi, half-way, with 35 km reaching both trailheads. Papaseʻea's Wikidata item has no coordinate, so its point is OpenStreetMap's. Re-copy the file to the mock after any change.
- [ ] The magnetic poles' pins (`QN`, `QS` in both country lists) are this year's positions from NOAA's World Magnetic Model; they were set to 2025's on 15 Nov 2026. Repeat every January. From the January after `MAGNETIC_POLES_YEAR`, the admin overview says so under "To do" and the admins get an email once a year (26 Nov 2026).
- [ ] `client/src/utils/constants/links.js` holds real profile URLs, or stays empty (an empty URL hides the link).
- [ ] Every claim on the home, about, FAQ and **Pricing** pages matches what the app actually does. Any claim marked `soon: true` in `client/src/utils/data/pricingData.js` (none since 21 Nov 2026, when First Class's "extra map styles" gave way to every map's own design) is built, or removed.
- [ ] **[block]** The payment terms (`client/src/utils/data/termsData.js`, drafted 16 Nov 2026: plans and prices, renewing and cancelling, "14 days to change your mind", changing plan, free memberships and promo codes, and Stripe in the privacy policy) have been reviewed by you or someone qualified before payments go live.
- [ ] **[block]** Stripe is set up as the terms say: the customer portal cancels **at the end of the billing period** (not at once), and Stripe's emails about **upcoming renewals** are on (the terms promise a reminder before a yearly plan renews). Failed payments: the retry schedule ends in "cancel the subscription".
- [ ] Check whether the UK's new subscription rules (Digital Markets, Competition and Consumers Act 2024: renewal reminders, and a fresh cooling-off period when a free trial turns paid and at yearly renewals) are in force at launch, and whether the terms or Stripe settings need more. The 14-day full refund already covers the first payment.
- [ ] Each indexable page's description says what the page answers, with a fact from the page. The build checks length and uniqueness, not wording.

## 2. Storage (Cloudflare R2)

- [x] **[block]** Two buckets for My Planet View, not shared with another site (26 Dec 2026: `my-planet-view-public` on `media.myplanetview.me`, `my-planet-view-private`):
  - a public one (country posters, avatars, contact images), served from a **custom domain**. `r2.dev` addresses are rate-limited and meant for development;
  - a private one (travel photos).
- [ ] **[block]** The country posters are uploaded to the public bucket: the contents of the repo's `assets/media/` folder, keeping its paths, so each poster's key is `visitCountryPosters/<name>-800.avif` (and `.webp`). The site no longer bundles them, so without this every poster is a broken image. `npm run media:upload` (in `server/`) sends every folder in `assets/media/` (the posters, and the landmark, festival, One Shot and postcard photos), only the files the bucket lacks.
- [ ] **[block]** The landmark photos are uploaded to the public bucket beside the posters: `assets/media/landmarkPhotos/` (2,662 files, about 79 MB: `<slug>-<width>.avif` and `.webp`) as `landmarkPhotos/`. Without them every landmark card shows its icon instead of a photo. Their credits are in `client/src/utils/map/landmarkPhotos.js`.
- [x] **[block]** (26 Dec 2026: both buckets allow `https://myplanetview.me` with GET, PUT and HEAD and the `Content-Type` header; checked with a preflight to each. The public bucket needs PUT too: profile pictures and contact-form pictures upload straight to it.) CORS on the private bucket allows `PUT` with `Content-Type`, and `GET` ("Print or download" reads each photo with `fetch()` to zip it; the script allows both), from the site's origin (`node ./src/services/s3/setPrivateBucketCors.js` from `server/`; it prints bucket details, so run it yourself). Check the public bucket too (`checkBucketCors.js`).
- [x] **[block]** The CSP in `client/public/.htaccess` names the real hosts (26 Dec 2026): the API (`api.myplanetview.me`), the public bucket (`media.myplanetview.me`), the account's own R2 endpoint (`https://1c93ab2900e834f373429eb18b1e24cb.eu.r2.cloudflarestorage.com`, both buckets' presigned links, never the whole R2 domain), Mux's video hosts (`*.mux.com`, `image.mux.com`, `storage.googleapis.com` for uploads) and Google Analytics'.

  Without these, uploads and photos are blocked.
- [x] `STORAGE_PUBLIC_HOST` (server) and `VITE_MEDIA_CDN` (client) are the public bucket's custom domain, `https://media.myplanetview.me` (26 Dec 2026).

## 3. Server, database and email (Vercel)

- [ ] **[block]** Production env on Vercel has every key in `server/.env.example`:
  - `NODE_ENV=production`;
  - `DATABASE_URL` = the provider's **pooled**, transaction-mode URL (Neon's `-pooler` host, Supabase's pooler on port 6543): every Vercel instance opens its own connections. `DIRECT_DATABASE_URL` = the direct URL, used only by `prisma migrate`. `DB_POOL_MAX` = 5 (the default) unless the provider's limits say otherwise;
  - `BETTER_AUTH_URL` = the API's public URL, plus a fresh `BETTER_AUTH_SECRET`;
  - `FRONTEND_ORIGIN` = the bare domain;
  - `CRON_SECRET`;
  - `IS_PRODUCTION_DATABASE=true`;
  - `STORAGE_*` and `STORAGE_PRIVATE_*`;
  - `MEMORY_EMAILS_PER_DAY`: the most "On this day" and "Welcome home" emails a day, both together (60 when empty). Keep it below the Resend plan's daily limit, so sign-up and password emails always have room: the free plan allows about 100 a day, so on it leave 60 or less; on a paid plan raise it.
- [x] **[block]** The API is on a subdomain of the site (`api.myplanetview.me`, 26 Dec 2026), so the login cookie is same-site: `VITE_API_URL` is `https://api.myplanetview.me` and the cookie is `sameSite: 'lax'` (`server/src/auth.js`).
- [ ] **[block]** `npx prisma migrate deploy` against production, with `IS_PRODUCTION_DATABASE=true` set so the seed can never run there. Never seed production. Then `npm run db:reference` (in `server/`) to load the countries and landmarks: it creates or updates rows and never deletes, so it's safe there. Run it again whenever `prisma/seed/data/` changes. Then `npm run seed:live` (with `DOTENV_CONFIG_PATH` set to the live env file) for your own account and the special accounts.
- [ ] A real admin account exists, promoted on the database user. Sign-up only makes `USER`.
- [ ] **[block]** Email: the 10 mailboxes in `docs/site/SiteInfo.md` "Email" exist; myplanetview.me is verified in Resend (its DNS records added, and the `_dmarc` record); `EMAIL_FROM=support@myplanetview.me` and `RESEND_API_KEY` are set in Vercel, and `CONTACT_ADMIN_RECIEVER_EMAIL` is empty or `support@myplanetview.me`. Resend's webhook goes to `https://api.myplanetview.me/api/emails/resend-webhook` with the `email.bounced` and `email.complained` events, its signing secret as `RESEND_WEBHOOK_SECRET` (docs/API.md "Bounces"). Then one verification email (from `account@`), one password reset, one share invite (from `sharing@`) and one contact-form notification (to `support@`) each arrive.
- [ ] Your own admin account is verified and active: the daily jobs email the admins when one fails (26 Nov 2026). After the first day live, the admin dashboard's "Daily jobs" shows both as "Ran fine".
- [ ] `npm test` passes in `server/`.
- [ ] **[block]** Payments (Stripe), tried end to end in **test mode** first, then repeated in live mode:
  - **Products and prices** in GBP, matching `server/src/utils/constants/plans.js`: Business £5.99 a month and £47.99 a year; First Class £7.99 and £63.99 (15 Dec 2026: any prices made in Stripe before then are the old ones, so make new prices and set their ids); an extra map £2.99 and £29 (Economy and Business owners), and £3.99 and £39 (First Class owners; 26 Dec 2026). Each price's id goes in its `STRIPE_PRICE_*` key (`server/.env.example` lists them), set in Vercel with `STRIPE_SECRET_KEY`.
  - **The founding members' prices:** four more prices on the Business and First Class products, £4.49 and £35.99, £5.99 and £47.99, set as `STRIPE_PRICE_REGULAR_FOUNDING_MONTH`, `_YEAR`, `STRIPE_PRICE_PREMIUM_FOUNDING_MONTH` and `_YEAR`. Until all four are set, the offer is off.
  - **The other currencies** (HISTORY.md job 5, approved 19 Dec 2026): once job 5 is built, each price gains the dollar, euro, Canadian and Australian amounts as its currency options.
  - **The webhook** points at `https://api.<domain>/api/billing/webhook`, with the `checkout.session.completed`, `customer.subscription.created`, `.updated` and `.deleted`, `invoice.paid` (creators' payouts: each payment by a creator's follower counts; docs/API.md "Creator payouts") `charge.refunded` (a refunded gift stops working, and a refund cancels a creator's unpaid payout; docs/API.md "Gifts"), and `checkout.session.async_payment_succeeded` and `checkout.session.async_payment_failed` (a gift or a print paid by a bank debit, picked up when its money clears; docs/API.md "Late payments", 31 Dec 2026) events. Its signing secret goes in `STRIPE_WEBHOOK_SECRET` Pick the API version the server's `stripe` package (23.1.0) was built for, `2026-10-28.endive`.
  - **The customer portal** is set up in Stripe's dashboard: update the payment method, see invoices, cancel at the end of the period.
  - **VAT** is decided with an accountant, and its checklist is done: [docs/business/VAT.md](../business/VAT.md) (UK VAT not until £90,000 turnover; EU VAT from the first sale, through Stripe Tax and OSS or a merchant of record).
  - **One full round:**
    1. Pay for Business with a test card.
    2. Add an extra map.
    3. Switch to yearly.
    4. Cancel in the portal.
    5. Check that the maps lock (viewable, no new photos) and nothing is deleted.
- [ ] **Travel offers:** you've joined the partners you want (Booking.com, GetYourGuide, Skyscanner, an eSIM and an insurer, or an aggregator such as Travelpayouts), checked each one's terms allow our own cards and plain links, and imported a real offers file (the admin's offers page, or `npm run db:offers -- <file>` in `server/`; the format is in docs/API.md, "Travel offers"). Without offers no card shows, which is safe. Then click one card of each kind on the live site: it lands on the partner with the destination and dates filled where the link has them, and the admin page counts the click.
- [ ] The affiliate disclosure is in the Privacy and Terms text and the FAQ, and each card says **Ad** (UK CAP Code).
- [ ] **[block] Videos (Mux):** a Mux account with a production environment (and a separate development one for local work), and the live server env has that environment's `MUX_TOKEN_ID` and `MUX_TOKEN_SECRET` (an access token with Mux Video read and write only); a signing key made in the dashboard (Settings, Signing Keys) gives `MUX_SIGNING_KEY_ID` and `MUX_SIGNING_KEY_PRIVATE` (the base64-encoded private key); a webhook in Mux's dashboard (Settings, Webhooks) goes to `https://<api host>/api/videos/stream-webhook`, and its signing secret is `MUX_WEBHOOK_SECRET`. Then, as a First Class account, upload one video from an iPhone and one from Android: each shows "Processing…", then plays in Safari, Chrome and Firefox. Check the Mux bill's first month.

## 4. Client build and hosting (InMotion / cPanel)

- [ ] **[block]** The client env files have no `NODE_ENV`, and `client/.env.development.example` and `client/.env.production.example` keep only the keys the code reads: `VITE_API_URL`, `VITE_MEDIA_CDN`, `VITE_ANALYTICS_ID`. Remove the YouTube, Spotify, Sentry, refresh-token and PayPal keys.
- [ ] **[block]** `npm run build` passes: `check:meta`, `check:house-rules`, pre-render and `check-seo`.
- [ ] **[block]** Upload everything in `client/dist/`, including `.htaccess`, `404.html` and `app-shell.html`. `www.` and `http://` redirect to the bare domain with a 301 (`.htaccess` does it).
  - Every later build goes over the one before: keep the old files in `assets/` for a week, then delete those older than that. A tab left open on the old build still asks for them (and reloads itself once if they're gone; 31 Dec 2026, the audit's OPS-2).
- [ ] **[block]** Every subdomain opens over `https://` with a padlock: `api.`, `www.`, and cPanel's `mail.`, `webmail.` and `cpanel.` (InMotion's AutoSSL normally covers them). `.htaccess` sends HSTS with `includeSubDomains`, so once a browser has seen the site it refuses plain `http://` on every subdomain for a year.
- [ ] **[block]** After deploying, `npm run check:seo -- --live https://<domain>` passes (from `client/`). It checks that:
  - every sitemap URL answers 200 with its own head tags;
  - unknown URLs 404;
  - redirects work;
  - robots.txt names the sitemap;
  - the search, AI and link-preview bots get a 200.
- [ ] The app pages (`/map`, `/maps/…`, `/trips/…`, `/shared/…`, `/invite/…`, `/welcome`) load from a direct link (the app shell), and they aren't in the sitemap.
- [ ] Lighthouse on mobile, median of three runs, on each public page: SEO 100, accessibility 95 or more, CLS near 0.

## 5. The app, on real devices

Test signed out, as a brand-new account, and on a phone in portrait:

- [ ] Sign up → verify → onboarding (solo, couple, family; travellers) → reset password → change email → delete account. The account with shared maps hands them to an editor.
- [ ] Map: pan and zoom with a mouse, a trackpad, one finger and two fingers; all four styles; the settings save and come back after signing in on another device.
- [ ] Countries: mark visited, lived and want to go from the map and the country list; the stats add up.
- [ ] Uploads: JPEG and PNG; photos from an iPhone (in Safari and in Chrome) arrive as JPEGs, and a `.heic` file from a computer gets the "save it as a JPEG" message; a photo with GPS lands in the right country with landmark suggestions (reports say iPhone browsers strip GPS from photos picked in the browser since iOS 16.4: check whether it survives); one without GPS asks for a country; the original downloads, and the copies carry no location data.
- [ ] Trips: create, add and reorder stops, mark completed (its countries become visited), photos into a trip.
- [ ] Passport, slideshows, badges and goals: confirm a photo's landmark and see its stamp in the passport (turn pages with a mouse, the arrow keys and a swipe); landmark pins show and stay round in Safari as well as Chrome; a slideshow keeps the phone's screen awake and plays full screen; a new badge's note appears once.
- [ ] A promo code: sign up from `/sign-up?code=<CODE>`, verify the address, and the account page offers two free months; Checkout (Stripe test mode) asks for a card and shows 60 days free; back on the account page it says "Free until <date>"; the admin's promo codes page counts the sign-up and the free months.
- [ ] Sharing:
  - add a viewer and an editor by email, both existing users and a new address (the invite turns into access after sign-up and verification);
  - "Anyone with the link" on and off;
  - reset link (old links stop working);
  - a trip shared on its own;
  - viewers never see hidden photos, GPS or originals.
- [ ] Link previews (built 29 Nov 2026; docs/API.md "Link previews"): a map's share link, a challenge's join link and a postcard pasted into WhatsApp and iMessage each show their own title, words and picture (the map's places coloured in), and Facebook's Sharing Debugger (developers.facebook.com/tools/debug) reads the same. On InMotion, check that `link-preview.php` runs (open `/link-preview.php` in a browser: the site's app shell, not the PHP's text) and that `VITE_API_URL` was the API's address when the site was built (the file asks it).
- [ ] "Download my data" (account page): the file downloads on a phone and a computer, holds every map you own with its photos, and a photo's link in it opens the original (or an Economy map's print copy).
- [ ] **Installable app:** the real icons are in `client/public/favicon/` (192 and 512 px, plus a maskable 512 px one added to the manifest in `vite.config.js` with `purpose: 'maskable'`). On Android (Chrome) "Install app" appears and the installed app opens without the browser bar; on an iPhone "Add to Home Screen" works and signing in holds (it needs the API on `api.<domain>`). After a deploy, the installed app picks up the new version on its next start. Open the installed app once online and wait a minute, then turn flight mode on: the map says "You're offline", and the public pages (home, FAQ, pricing, a country guide you never opened) still open.

### Payments, with a test card

On the new Stripe account in test mode, before its live keys go in (GO-LIVE.md's steps "Stripe, live" and "Payments live"; moved here from the old test-site page, 26 Dec 2026). Stripe's test card is `4242 4242 4242 4242`, any future date, any three digits.

- [ ] **A full round.** Pay for Business monthly, add an extra map, switch to yearly, then cancel in "Manage billing". The plan runs to the end of the period, then the extra maps lock: they can still be opened, take no new photos, and nothing is deleted.
- [ ] **A free trial.** On a new Economy account, "Try First Class": Checkout asks for the card and shows 30 days free; the account page says how many days are left and the first payment's day. Cancel it in "Manage billing".
- [ ] **The founding price.** Once the founding prices are made, a new account's Checkout shows £4.49 for Business monthly, and the Pricing page's count goes down by one once it's paid.
- [ ] **A creator's code.** Sign up from `/sign-up?code=<a creator's code>`, start Business: Checkout shows 60 days free. To see the payout counted, the subscription has to reach two paid months, which takes a Stripe test clock; Stripe only puts a customer on a test clock when it's made there, and the site makes its own customers, so ask Claude to work out the steps when you get here. Expected: `/admin/creators` shows the payout waiting, payable 14 days after the payment that earned it. Then refund a payment in another round: its payout is cancelled.
- [ ] **"Invite a friend".** A friend signs up with your invite code and pays after their free month: your account gets a month's credit in Stripe (or a month of Business if you don't pay).
- [ ] **A gift.** Buy a year of Business as a gift on `/gifts`, redeem the code on another account. Refund another gift in Stripe before it's redeemed: its code stops working.
- [ ] **The print shop.** First compare Printful's costs with our prices (orders nothing): `DOTENV_CONFIG_PATH=.env.production npm run shop:check` from `server/`. Then order a poster with a test card: it reaches Printful as a draft, never printed or charged. Check the order's page and the admin's `/admin/shop`, then delete the draft in Printful.
- [ ] **Another currency.** On the Pricing page, signed out, choose "US dollars" under "Prices in": Business shows $7.99. Sign up on that browser, start a Business Checkout: Stripe shows $7.99 (or $5.99 while founding places are left). Once paid, the Pricing page shows US dollars with no dropdown.

## 6. Measurement, before launch day

- [ ] Google Search Console: Domain property verified (26 Dec 2026, TXT record in Cloudflare); `sitemap.xml` still to submit once the site is up.
- [ ] Bing Webmaster Tools: site added and verified (26 Dec 2026, CNAME in Cloudflare to `verify.bing.com`); `sitemap.xml` still to submit once the site is up.
- [ ] **[block]** IndexNow (26 Nov 2026): once the site is live on its domain, `npm run indexnow -- --all` from `client/` (every page, once), then check Bing Webmaster Tools' IndexNow page shows them. After that the weekly GitHub Action ("IndexNow", Mondays) sends the pages changed in the week; after a deploy that changes pages, run it by hand from the Actions tab or `npm run indexnow`.
- [ ] **[block]** GA4 (property "My Planet View", Measurement ID `G-HVKPNH59BC`, made 26 Dec 2026): `VITE_ANALYTICS_ID` is set to it (done); analytics starts only after cookie consent (accept and decline once each, after launch). Enhanced measurement is **off**, and so is the Google tag's own copy (its container `GTM-WSG7RPM3`, Settings → Manage automatic event detection: all six off, version 2 published), so share and invite addresses are never recorded; the tag's "Allow user-provided data capabilities" is off too (it scanned pages for emails and names). Never paste Google's tag snippet into the site: it loads GA itself, after consent.
- [ ] The privacy policy names the cookies and analytics the site actually uses (`COOKIE_CONSENT_STYLE` is `'banner'`), and the events it counts (1.4.0, 26 Nov 2026).
- [ ] In GA4's admin. Done 26 Dec 2026: the custom dimensions (`method`, `content_type`, `group_type`, `achievement_id`, `plan`, `interval`, `item`, `status`, `promotion_id`, `creative_slot`) and metrics (`done`, `items`); 14 months' data retention; Google signals off; `checkout.stripe.com` and `billing.stripe.com` as unwanted referrals; your IP as internal traffic (rule "Me"; update it if your IP changes); URL query keys redacted (`token`, `code`, `email`, `invite`, `u`, `t`, `a`, `b`, `map`); account data sharing: technical support only. Left: the "Internal Traffic" data filter from Testing to **Active**, only after the Realtime check below (Active drops your own visits for good); `sign_up`, `start_trial` and `purchase` as key events once each has arrived; Search Console linked (Product links).
- [ ] In GA4, check in Realtime that `sign_up`, `mark_country`, `upload_photos`, `share`, `begin_checkout` and `purchase` arrive after accepting analytics, and nothing after declining (`client/src/utils/analytics/siteActions.js`).
- [ ] Launch-day baseline recorded: indexed pages, Lighthouse scores, brand searches. Search Console checked weekly for the first two months.
- [ ] A plan for the first outside links, and the brand name searched to see what else owns the results.
