# Jobs

The jobs still to build towards the goal set on 7 Dec 2026, while talking over Goals.md: 1,000 paying members within a year of launch day, with very little spent on ads. Each has its plan below. New jobs are added here as we talk; once a job is built and written up in CLAUDE.md and the docs, it leaves this file and its note goes to [HISTORY.md](HISTORY.md), under its number (code and docs cite done jobs as "JOBS.md job N").

The one list of everything still to do, these jobs included, is [todo.md](todo.md); this file keeps each job's plan.

Every job gets client unit tests, server unit and integration tests, and end-to-end tests (the user's rule). The mock mode gets its handler, and docs/API.md, docs/design/site-design.md and CLAUDE.md are kept in step with the code.

## The list

Ordered by how directly each one turns visitors into paying members. Jobs keep their numbers, as the done ones are referred to by theirs.

| # | Job | Size | Waiting on |
| --- | --- | --- | --- |
| 5 | Prices in the visitor's own currency: the country from their address, EU VAT | Small | The API's own domain; the VAT question |
| 9 | A link-in-bio address | Medium | The name and domain |
| 23 | Challenges for almost anything | Big | Your word to build |
| 13 | Emails that keep people, and pause instead of cancel | Medium | The consent question in WAITING-ON-YOU.md |
| 18 | Reviews on Trustpilot | Small | The name and domain |
| 20 | The print shop joined to the map (its own pages are built) | Medium | Your word to join them |

---

## 5. Prices in the visitor's own currency: what's left

The plans, extra maps, gifts, offers, emails and the print shop are built (19 Dec 2026; [HISTORY.md](HISTORY.md) "Jobs done", docs/API.md "Prices in your currency" and "The print shop"). Left:

- **The visitor's country from their address**, a better first guess than the time zone: Vercel's `x-vercel-ip-country` once the API is on its own domain (while it goes through Netlify, Vercel sees Netlify's address; there, a Netlify edge function's `context.geo`). The time zone guess stands until then.
- **EU VAT** (`docs/business/VAT.md`) decides whether the euro prices include it.

**Tests:** an end-to-end run with the `currency` fixture set to `USD` (Pricing, the account page, the upgrade dialog and the shop in dollars), and the country guess's own tests when it's built.

## 9. A link-in-bio address

FEATURE-PLAN.md has the idea; it needs the name and domain first.

**How:**
- **The address:** `<domain>/@name` is a map's share link under a chosen name, for Instagram and TikTok bios.
- **The table:** `PublicHandle` (`handle` unique, `mapId`, `userId`).
- **The rules:**
  - 3 to 30 letters, digits, dots and underscores;
  - reserved words refused;
  - one per map;
  - the map's link access must be on, or the address finds nothing;
  - a name given up is free again after 30 days.
- **Looking it up:** `GET /api/handles/:handle` answers as the share link does, rate limited like share codes.
- **The page:** the shared page, with the "Make your own map" tag (job 3) and its own link preview.

**Tests:**
- **Rules:** unit tests.
- **Server integration:** a name taken, a reserved word, and link access off (404).
- **End to end:** set a name and open `/@name`.

## 23. Challenges for almost anything

**Decided (20 Dec 2026, the user):** "youre supposed to be able to set almost any challenge you want. like who has been to the most countries. complete events listed. do more of your bucket list then friends". Then, the same day:
- proof is a photo on the person's map, linked to the challenge and shown in it;
- the scores come from the map's own data wherever they can ("travel 1,000 miles in a year": the map's trips), so people use the map more;
- an all-time challenge ("see the most landmarks", One Shots) counts the map as it stands, its leaderboard moving as they travel;
- where the map can't count it, each person sets their own result, with a photo;
- hand ticks count, but the challenge asks for a photo of each;
- as much as possible updates by itself: people check in and see their rank has changed or new results are in;
- badges for challenges won;
- a FAQ on the challenges page on how they work and how to use them.

**Today** (built 16 Nov 2026, docs/API.md "Friends challenges"): a challenge counts new countries, countries or landmarks, only from photos taken between two dates (at most two years apart), worked out each time its page opens; the leaderboard shows names and counts only. People join by its link; inviting by email stays on the to-do list.

### Three kinds of challenge

Chosen first on the start form.

**1. From your maps:** the score is counted from the map each person picked, nothing to report. With dates, an item counts when its day falls in them; all time, everything on the map counts, so the numbers match the statistics, the passport and Vs mode (`loadStatsCounts`, `vsNumbers`).

| What counts | One item | Its day, in a challenge with dates | Backed by a photo when |
| --- | --- | --- | --- |
| Countries been to | a country as the map's statistics count it | the first of: a photo taken there, a completed trip's stop there, its "First went" day, the day it was marked (as goals with a deadline date one, `loadMapFacts` `firstVisitAt`) | a photo there |
| New countries (dates only) | a country whose day, as above, falls in the dates | | a photo there |
| Landmarks | a passport stamp, a photo's or a "been here" tick | the photo's day, else the day ticked | a photo stamp |
| World Heritage Sites | the same, the sites only | as landmarks | a photo stamp |
| Capital cities | a capital ticked | the day ticked | a photo within 20 km (the capitals' suggestions' rule) |
| Life's One Shots (all, or one list) | a One Shot ticked | its "seen" day (a month's or year's first day), else the day ticked | one of its photos |
| Bucket list | an item ticked off on their own map's list | the tick's day, else the day ticked | a photo on the tick |
| Flights | a flight in the log | the day flown | read from a boarding pass |
| Distance travelled | each completed trip, from home through its stops and home again, as the statistics count it | the trip's last day | a photo on the trip |
| Days away | each completed trip's days | its days inside the dates | a photo on the trip |

**2. Your own results:** for what the map can't count. The starter names it ("dives", "km cycled", "festivals"); each person adds results, each a number (1 when left blank), a few words and a photo from their map (with dates, taken in them). Their score is the total.

**3. A list to do:** the starter writes up to 30 things (the Mongol Rally, a zipline, the Northern Lights), and may add some of Life's One Shots, which tick themselves when ticked on the map with a photo. Each person ticks a thing by linking a photo from their map. The score is the things done; the first to do them all wins.

**When:** between two dates (up to two years, as now) or all time. An all-time challenge never ends unless it has a target (the first there wins) or its starter presses "Finish the challenge".

**A target:** optional, as now ("first to 10"); for distance in the starter's own unit, kept in km.

**Photos only:** the starter's switch "Only count what has a photo". Off to start with: hand ticks count (the user's decision), and the challenge asks for a photo of each.

### Proof photos

- **Linked from the person's own counting map:** a photo, never a video or a hidden one, chosen from their album (`AlbumPickerDialog`, its `source` the counting map with `shotFrom`/`shotTo` for a challenge with dates, `max` 1, `photosOnly`) or uploaded there and then (`PhotoUploadDialog`, with the map's uploader built on the challenge page as the bucket list page builds it: `BucketPageTick` and `useBucketTickMap`, made one shared hook); with dates, taken in them (`shotAt`). The server checks it all again.
- **Shown in the challenge to the people in it only:** as a share link's viewer sees a photo (`photoListItem` as a VIEWER with the display copy, as shared slideshows do), so its caption, never where it was taken, the map or its other photos. The person is told so as they link it.
- **Taken off** when the photo is deleted, when they leave, or when the map it's on stops being the one that counts. A photo hidden after it was linked stops showing and counting until it's shown again. The starter can take off one that's wrong.
- **From the map's own data**, whether an item has a photo is worked out, never shown: only a photo the person links is ever shown. That goes for a list's One Shots too, which tick themselves.

### Asking for a photo

- **Your own row:** "12 landmarks, 9 with a photo", and under it "Add a photo of these" (up to 20), each opening that thing on your map, where its photo belongs, so the challenge picks it up by itself:
  - a country or capital: its ticket (the map page's link state, `openPanel: 'country'` with its `code`, through the reducer's `selectCountry`);
  - a landmark: its ticket with the landmark's card open (`CountryPanel` passing the landmark to `CountryLandmarks`, whose `LandmarkDialog` today opens only from a press, its `openId`);
  - a One Shot: Life's One Shots at that item (`OneShotsContext` `open(itemKey)`);
  - a bucket list item: the bucket list panel (`openPanel: 'bucket'`, as its page already does);
  - a trip (distance, days away): the trip's page and its Photos card.
  The map page reads the link state once, as it does for the bucket list's page today (`askedPanelRef` in `MapExperience`).
- **The board:** each person's count with how many have a photo, so everyone sees what's proved.

### Updating by itself

1. **Live from the maps:** a board is worked out from the maps whenever anyone opens the challenge, as now, so a photo uploaded, a trip completed or a One Shot ticked moves it straight away.
2. **Counted in one go:** a new loader (`domain/challengeCounts.js`) reads each table the measure needs once for every map on the board (`WHERE "mapId" IN (…)`, live maps only, `LIVE_MAP`): visits, first photos by country, stamps and ticks, capitals, One Shots, bucket list ticks, flights, completed trips with their stops. Pure rules (`utils/challengeCounts.js`) turn each map's rows into its items, each `{ at, amount, proved }`, and `standing` is widened from dates to amounts, so distance and own results reach a target too. A board of 50 takes a few queries. Not `vsNumbers` once per person: that's about a dozen queries a map, 600 for a full board.
3. **Kept standings:** each board worked out is kept on the entries (`count`, `provedCount`, `rank`, `reachedAt`, `countedAt`). They're refreshed:
   - whenever anyone opens the challenge;
   - when someone's list of challenges loads: it answers from the kept standings, then refreshes those older than an hour after the reply (`runAfterResponse`), so their next look is fresh;
   - every day, by the daily clean-up run: a step beside the others (`purge('challenges', …)` with its own 15 s budget in `controllers/mediaGeneric.js`, oldest first; its label in `utils/cronRuns.js` `PURGE_LABELS`, so a failure shows on the admin overview and emails the admins), which also settles finished challenges.

   For an all-time challenge with a target, `reachedAt` is when a refresh first saw someone reach it, as their items may have no dates.
4. **Since you last looked:** each person's entry keeps what they last saw (`seenAt`, `seenRank`, `seenCounts`: everyone's count then). The challenge's reply carries `news`: your rank then and now, each person's gain, who joined, the results and photos added since, and the final result once settled. The page shows it over the board ("You moved up to 2nd", "Sam +2 landmarks", "3 new photos"), an arrow and a number by each row that moved, and marks it seen (`POST /challenges/:challengeId/seen`) once shown.
5. **Seen without opening the challenge:**
   - the challenges list: "New" and the change on each challenge's ticket ("You're up to 2nd"), from the kept standings;
   - a dot on the site bar's "Challenges", and on its Menu button below 1200px, while anything's new. The signed-in preloads already load the list (`utils/data/signedInPreloads.js`); they set a tiny store with no imports of its own (`utils/challenges/challengeNews.js`), which `SiteHeader` reads with `useSyncExternalStore` (none in the first render), so the bar on every page's first download gains a few lines only;
   - a note in the map's notes (`MapTagStack`, `components/challenges/ChallengeNewsTag.jsx`): "You're 2nd in Most countries 2027" with "Open the challenge", signed in and off a share link, from the kept list (`useMyChallenges`, no new request), until seen or closed for the day like the other notes.

   No emails in this job; weekly challenge news could be one of job 13's emails later.

### Finishing and winning

- **Final results:** a challenge with dates keeps counting for 7 days after its last day, as photos of the last days are uploaded late ("Final results on 7 Jan"). Then the daily run settles it, or the first visit after that does. The board is fixed, and each person gets a `FriendChallengeResult` (their rank and count, how many were in it, the challenge's title and what it counted, its end, the map that counted), kept even if the challenge is later deleted.
- **All time:** with a target, it settles once the first person reaches it; without one, only when its starter finishes it.
- **The winner:** first place, ties sharing, with a count above 0 and at least two people counting (as Vs mode's medals). Second and third get silver and bronze on the board.
- **The badges:** a group "Challenges", `challenge-wins-1`, `-3`, `-10` and `-25`, counted from the results won on that map (`loadMapFacts` `challengeWins`), awarded the usual way when the map's badges next load, with the pop-up; never per traveller, never taken back. Their story ("How you earned it", `utils/badgeStories.js`) lists each challenge won: its title, what it counted, when it ended, how many were in it.
- **Opening a challenge you've won**, once: a celebration with its gold medal ("You won Most countries 2027!") and "Share". A dialog of the challenge page's own (`ChallengeWonDialog`) made from the celebration's parts (`CelebrationStars`, `MedalFace`): the map's `CelebrationDialog` reads the map page's contexts (`useSplitUk`, `useLandmarkMarks`, `useOneShotsHere`), which the challenge page doesn't have. The share card is the medal, the title and "1st of 6" (`cardOptions.js` `challengeCardOptions`, `drawShareCard`'s `medal`); second and third can share theirs too. A finished challenge's ticket on the list carries its medal.

### The data

- `ChallengeMeasure` gains `WORLD_HERITAGE`, `CAPITALS`, `ONE_SHOTS`, `BUCKET_LIST`, `FLIGHTS`, `DISTANCE`, `DAYS_AWAY`, `OWN_RESULTS` and `CHECKLIST`.
- `FriendChallenge`: `startsOn` and `endsOn` both or neither (CHECK); `photosOnly`; `oneShotList` (a One Shots challenge's list, or null for all); `resultName` (own results only, 30 characters); `settledAt`.
- `FriendChallengeItem`: a list's things (title up to 80, position, an optional `oneShotKey`), 30 at most, changed by the starter until someone ticks one.
- `FriendChallengeProof`: challenge, person (cascade), `photoId` (cascade with the photo), the thing ticked (`itemId`) or the `amount` (1 to 10,000), a note (200), when; one per thing per person, 500 per person per challenge.
- `FriendChallengeEntry` gains the kept standing and what they last saw (above).
- `FriendChallengeResult` (above).
- One migration; the challenges made so far keep their measures and dates.

### The routes

- `POST /challenges` and its `PATCH` take the new fields; the kind and what it counts never change.
- `POST /challenges/:challengeId/proofs` `{ photoId, itemId? | amount?, note? }` (verified; the photo on the caller's counting map), rate limited per user (60 an hour); `DELETE …/proofs/:proofId` (your own, or the starter's).
- `POST …/seen`, and `POST …/finish` (the starter, all time only).
- `GET /challenges/:challengeId` adds `news`, the latest proofs (paged), your items without a photo, a list's things and, once settled, the results. `GET /challenges` adds each one's kept rank, whether anything's new, and its medal.
- The join page's preview says what it counts and when, in words.
- "Your data" lists the challenges you're in, with your results and proofs (not there today).

### Words and pages

- **The start form:** "What kind of challenge?" (three radio cards), then what counts, when (two dates or all time), a target, and "Only count what has a photo"; the boarding pass as now.
- **The challenges page's top:** "Challenge your friends to anything", with its line picked from the suggestions of 20 Dec 2026 or written again once this is built.
- **The privacy policy:** proof photos are shown to the challenge's people; the challenges are in "Your data". A new analytics event, `post_score` (a result or thing ticked, what it counts only), in its list.
- **"How challenges work"** (20 Dec 2026, the user: "the challenges page will need a faq on how they work and how to use them"): a questions card on the challenges page, under Vs mode's card, in the FAQ page's card and rows (`faq-card`, `FaqItem`, one open at a time, ids `faq-challenges-<id>`), as the Pricing page's and the guides' index's questions are (`PricingQuestions`, `CountriesQuestions`). The words in `challengeWords.js` `CHALLENGE_QUESTIONS`, each true of what's built:
  - What can a challenge count?
  - How do I start one, and how do my friends join?
  - Dates or all time: what's the difference?
  - Where does my score come from?
  - What counts as proof, and who sees my photos?
  - Do the places I ticked by hand count?
  - How often does the leaderboard change?
  - When are the results final?
  - What does the winner get?
  - Can I change the map that counts, or leave?
  - What do my friends see of my map? (Names, counts and the photos you link, nothing else.)

  The challenges page isn't indexed, so the main FAQ page (`utils/data/faqData.js`) gains one question too, "How do friends challenges work?", linking to it, for search.
- **Each measure's words:** `challengeWords.js` (the list, the join page, a ticket, the board: "12 landmarks", "1,240 miles"), with distances in each viewer's unit (`hooks/useViewerDistanceUnit.js`, as the daily landmark).

### Connecting it up

Everything this job touches, so nothing is left out:
- **Status:** `challengeStatus` gains the 7 days' count after the last day ("Final results on 7 Jan") and all time (on until settled); joining is refused once a challenge is past its last day or settled; the client's `STATUS_WORDS` follow.
- **The starter:** `createdById` goes to null when the starter's account is deleted, which would leave an all-time challenge no one can finish: the leaving step (`services/travel/accounts.js`) hands the starter's part to the longest-standing person in each.
- **Leaving an account:** their entries, proofs and results go with it (cascade); win badges stay on the maps that earned them.
- **A map in the bin:** counts nothing (the loader's `LIVE_MAP`), as now.
- **Badges:** the server's `utils/badges.js` (group `challenges`, measure `challengeWins`), `services/travel/achievements.js` `loadMapFacts`, `utils/badgeStories.js` (a kind listing the challenges won); the client's `utils/achievements/badges.js` (`BADGE_GROUPS` and words), `badgeIcons.js` (a trophy), `badgeStoryWords.js`; the mock's `dev/mock/achievements.js` and `badgeStories.js`.
- **Sharing:** `cardOptions.js` `challengeCardOptions` beside `vsCardOptions`, the lazy `ShareCardDialog` as Vs mode's page opens it.
- **The client's copies:** `challengeForm.js` (the server's rules, compared by `tests/unit/utils/challenges/challenges.test.js`) and the mock's counting (compared by `tests/unit/dev/mock/challenges.test.js`).
- **Pages and parts:** the start form (`ChallengeCreateCard`, `ChallengeFields`), the challenge page (`ChallengeDetail`, `ChallengeLeaderboard`, `ChallengeSettingsCard`, `ChallengeMyMapCard`) and new parts for the news, the proofs, adding one, a list's things and your items without a photo; the list (`ChallengeListCard`); the join page (`ChallengeJoinPage`); `useChallenge` and `useMyChallenges` keep the news in their kept copies.
- **"Your data":** the server's `utils/dataExport.js` and `domain/dataExport.js`, the mock's `handlers/dataExport.js`.
- **Analytics:** `utils/analytics/siteActions.js` and the privacy policy's list (`termsData.js` `ANALYTICS_EVENT_WORDS`, compared by `contentData.test.js`).
- **Limits:** the proof rate in `utils/constants/rateLimitConstants.js`.
- **Docs:** docs/API.md "Friends challenges", docs/design/site-design.md, CLAUDE.md, and HISTORY.md once built.

### Mock mode

`dev/mock/challenges.js` copies the counting (compared with the server's by a test), `handlers/challenges.js` the routes. The seed adds a list (the Mongol Rally crew, two things ticked with photos), a distance challenge ("1,000 miles in 2027") and an all-time landmarks one, so each kind shows.

### The order

1. The measures from the map, all time, and counting in one go.
2. The kept standings, "since you last looked", the list's and bar's marks, the map note and the daily refresh.
3. Own results and lists, proof photos, asking for a photo, and "Only count what has a photo".
4. Settling, the results, the win badges, the celebration and sharing.
5. "How challenges work", the page's words, the privacy policy and the docs.

### Claude's defaults (say if any should differ)

- A win needs at least two people counting and a count above 0; ties share first place.
- Results are final 7 days after a challenge's last day.
- Proof is a photo, never a video or a hidden photo; videos could follow.
- Distance and days away count completed trips only.
- Badges at 1, 3, 10 and 25 wins; none for second or third.
- A list holds up to 30 things.
- An all-time challenge with no target runs until its starter finishes it.

**Tests:**
- **Server unit:** each measure's rules (an item's day, whether it has a photo, hand ticks, "Only count what has a photo"), the dates with the 7 days' grace, all time, the news (rank then and now, gains), settling and the winner, the badge counts, the form's checks.
- **Server integration:** a board for each measure against real rows (counting in one go matching one by one); proofs (someone else's photo, a photo outside the dates or hidden refused; deleting the photo takes the result off; a proof never carries a position); seen and news; the daily refresh and settling; the badges awarded once; a deleted challenge keeping its results; someone not in it getting a 404.
- **Client unit:** the form's kinds, the news over the board, the rows' arrows, the proof picker, the "add a photo" list and its links, the map note, the site bar's dot, the win celebration, the questions (every answer in the first render, ids starting `faq-`), the words.
- **End to end (mock):** start each kind, add a proof and see the board move, "since you last looked" after someone else's change, "Add a photo" opening the right place on the map, the map note and the bar's dot, a finished challenge's medal, badge and share, and the questions opening one at a time.

## 13. Emails that keep people, and pause instead of cancel

**The plan: [business/EMAIL-PLAN.md](business/EMAIL-PLAN.md)** (7 Dec 2026, the user: "we need a doc with email plan to get people to stay"). It covers:
- the first fortnight of a new account;
- the trial's emails;
- members' monthly note, "your map misses you" and the year's summary before a yearly renewal;
- leaving: a page offering a pause or yearly before the cancel, one question why, and a "come back" email 30 days after. **Pause instead of cancel is agreed** (the user, 7 Dec 2026: "yes offer pause instead of cancel").

Its "What to build" and order are this job's.

**Waiting on:** the consent question ("On this day", `WAITING-ON-YOU.md`), which these emails share.

**Tests:**
- **Client unit:** the switches and the leaving page.
- **Server unit and integration:** each email's "not sent if" rule and its claim, the lists' unsubscribe links, and the pause.
- **End to end:** pause instead of cancel, in mock mode.

## 18. Reviews on Trustpilot

**Decided (9 Dec 2026, the user):** "we need to be set up on trustpilot for reviews".

**How:**
- **The account:** a free Trustpilot business account for the site's domain, claimed with an email address at that domain, so it waits on the name and domain. Then the company's details, logo, a short description and its category, all saying it's a website, never an app.
- **Asking for reviews, the same for everyone:** every paying member is asked at the same point, never only the ones who seem happy. Trustpilot's rules forbid picking who to ask by how they're likely to review. UK law (the Digital Markets, Competition and Consumers Act 2024) bans fake reviews, and rewards for reviews that aren't disclosed, so a review never earns a free month or a discount.
  - **When:** a month after a member's first payment, one email with a "Review us on Trustpilot" button: one of job 13's emails, with its own switch and unsubscribe link, sent once.
  - **And:** a "Review us on Trustpilot" link on the account page for anyone signed in.
  - **How it's sent:** our own email with Trustpilot's plain review link, so no member's address goes to Trustpilot. If we ever let Trustpilot send its own invitations, the privacy policy needs a line first.
- **Showing them:** job 15's "What members say" already takes reviews: each one chosen goes in `client/src/utils/data/membersSayData.js`, linked to the review, with Trustpilot's rating and the month it was read. Plus a plain "Read our reviews on Trustpilot" link on the Pricing page and in the footer once there are some.
  - **No Trustpilot widget:** it's a script from another site, so the CSP would have to allow it. It may need the cookie consent, and ad blockers can hide it.
  - **No review markup for search:** the SEO playbook's M4.
- **Answering:** a reply to every review, good or bad, from Trustpilot's dashboard, with its email alerts on.
- **Analytics:** a click on the review link is counted, nothing else.

**Tests:**
- **Client unit:** the account page's link, and the Pricing page's and footer's link showing only once it's set.
- **Server unit and integration:** the review email's rule: once, a month after the first payment, never when switched off or unsubscribed.
- **End to end:** the account page's link in mock mode.

## 20. The print shop, through Printful

**The plan: [business/PRINT-SHOP.md](business/PRINT-SHOP.md)** (written 29 Nov 2026; talked over 10 Dec 2026, the user: "it costs us nothing to have a store and sell stuff so why not. i like extra money"; added as a job 11 Dec 2026). Extra money more than paying members, so it comes last in the list; it does nudge towards the paid plans, which keep the originals for big prints.

**Built 11 Dec 2026: the store on its own pages** (the user: "dont build anything into the map yet, jsut get the store going on its own pages, we can intergate the two later"; HISTORY.md "Job 20, the print shop's own pages"; docs/API.md "The print shop"). `/shop`, a product's page, the buyer's orders and `/admin/shop`: a photo from the device on a poster, framed poster, canvas, mug or postcard, priced from Printful's quote, paid through Stripe's Checkout, sent to Printful confirmed once paid.

**Decided (10 and 11 Dec 2026, the user):**
- **Our own previews:** Printful's pictures of each product, downloaded once, with the customer's picture drawn on them in the browser; not Printful's mockup generator.
- **Only what the picture prints well:** a size under 100 dpi after the crop is greyed out with the reason; under 150 dpi it says the print may be soft.
- **Gifts sent home:** any delivery address, and a gift note on the packing slip.
- **MementoAstra's Printful code** reused, ported to the Express server: the API client (`confirm` a query parameter), orders, the webhook, refunds, quotes and retrying.
- **Prices:** 35% left after Printful's cost and Stripe's fee; postage charged on top at Printful's rate.
- **Products:** posters and framed posters, canvases, mugs, and postcards with the customer's own picture.
- **Who orders:** any signed-in member with a verified email (every plan); anyone browses.
- **Countries:** everywhere Printful posts, as MementoAstra.
- **No samples** (the user has used Printful a lot); the wallet is set up.

**Left: joining it to the map** (when you say):
- **The map's poster** (the statistics panel's "Map Poster") ordered as a poster or framed poster. A phone's browser can't draw 70 × 50 cm at 300 dpi (an iPhone's Safari stops at about 16.7 million pixels, so about 175 dpi): the server could draw the print file instead, or phones get fewer sizes.
- **Printed postcards from the postcard maker:** its card (3:2) as the front, 1800 × 1200 at 300 dpi.
- **A photo on the map ordered from the map:** the photo viewer and a country's "Print or download" opening the shop with that photo (its original on a paid plan).
- **Jigsaws**, not among the first products.
- **Printful alone, or Gelato too** (for photo books later).

**Tests** for the next part, as the store's: client unit, server unit and integration (the in-memory Printful, a fake Stripe, real webhook signatures), and mock-mode end to end.
