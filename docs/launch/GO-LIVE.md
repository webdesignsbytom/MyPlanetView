# Going live

Written 7 Dec 2026. This is the plan for launch day and the year after it. **The goal:** 1,000 paying members within a year of launch day (Business or First Class, half and half if possible), with very little spent on ads.

| What | Where |
| --- | --- |
| The technical steps | `docs/launch/LAUNCH-CHECKLIST.md` |
| The jobs to build first | `docs/JOBS.md` |
| What to say about the site | `SELLING-POINTS.md` |
| The creators | `CREATOR-LIST.md` and `CREATOR-AGREEMENT.md` |

## 1. The name first

The name isn't settled, and nearly everything below waits on it. On the day you choose it, check all of these together:
- **The domain.** The .com, or a short alternative.
- **The handles,** the same everywhere if possible: TikTok, Instagram, YouTube, Pinterest, Facebook, Threads, X, and a subreddit name.
- **Trademarks.** Search the UK IPO, the USPTO and the EUIPO in the travel and software classes.
- **Rivals.** No travel app or site with a similar name.

Reserve every handle that day, even the ones you won't use yet. Then follow `docs/launch/LAUNCH-CHECKLIST.md`: the domain in `constants.js` and `siteConstants.js`, the CSP, and the email domain in Resend.

## 2. How we get to 1,000

**The sums:** 1,000 paying members means about 20,000 sign-ups at 5% paying, or 40,000 at 2.5%. That's 55 to 110 sign-ups a day across the year. Two things move it most:
- **Free trials, with a card** (the user, 7 Dec 2026: a trial takes a card and is paid from day 31 unless cancelled; built without one that morning, changed the same day by `docs/JOBS.md` job 12, docs/API.md "Free trials"). In RevenueCat's 2026 figures, about four in ten people who start a trial of about a month go on to pay, against about one in fifty free sign-ups with no trial. Those are trials that take a card, as ours will.
- **Yearly plans.** Some monthly members cancel every month, so reaching 1,000 at the end of the year means winning more than 1,000. The yearly price is about two months free; make it the first choice everywhere.

**Where the sign-ups come from.** None of these is mass advertising: it's effort, a few features, and creators paid only for paying members.

| Source | What it takes | Target for the year |
| --- | --- | --- |
| Creators | Waves of outreach; free First Class plus $5 or $10 per paying follower (section 7) | 8,000 |
| Our own posts | A short video a day on TikTok, Reels and Shorts (section 5) | 5,000 |
| Shared links | Every shared map, postcard, slideshow, game and Vs comparison carries "Make your own map" (`docs/JOBS.md` job 3) | 3,000 |
| Search and Pinterest | Country guides, "Where to go in <month>", the colour-in map (job 10), pins | 2,500 |
| Launch sites and communities | Section 4, then answering people on Reddit and in Facebook groups | 1,500 |

These targets are for steering, not forecasts. Each month, compare them with the admin overview's sign-ups by source (job 3), move effort to what works, and drop what doesn't.

## 3. The six weeks before launch

- **Build what sells** (`docs/JOBS.md`):
  - jobs 1 to 4: trials, the upgrade dialog, sign-up sources, analytics;
  - job 7: story pictures;
  - job 8a, the map reveal video, if there's time. It's the best post there is.
- **Make a demo map on the live site** with link sharing on, full of real-looking travels. It's for launch posts, Hacker News and press, so people can look without signing up.
- **Get the accounts ready** (section 5), with 20 to 30 videos made ahead from the demo map.
- **Contact creator wave 1** three to four weeks before (section 7), with their First Class accounts, so they've used the site before they post in launch week.
- **Get the launch sites ready** (section 4):
  - Product Hunt: the gallery pictures, a 60-second video, and the first comment, written ahead;
  - BetaList: submit early, as its free queue takes weeks.
- **Optional:** if launch is more than a month after the name is chosen, a waiting list page (FEATURE-PLAN.md, "Waiting list and founder pre-sales") collects emails from the first posts.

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
| r/InternetIsBeautiful | Only the colour-in map (job 10), once built | It wants things people can use at once. |
| Smaller launch sites | Uneed, Microlaunch | If time allows. |

The same week:
- creator wave 1 posts;
- our launch video goes on every account;
- an email to anyone on the waiting list.

## 5. Social media plan

**Accounts**, made on the day the name is chosen:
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
| 7 to 9 | **Wider.** Creator wave 3: people who post in English from everywhere else (India, the Philippines, Singapore, Nigeria, South Africa, and Europeans posting in English). Summer content; the colour-in map for search. | 14,000 sign-ups, 650 paying |
| 10 to 12 | **The big season.** Black Friday and Christmas gifts (a year of Business or First Class), the Christmas map, "Your year in travel" in December and January: the year's biggest sharing moment. | 20,000 sign-ups, 1,000 paying |

Paying lags sign-ups by a month or so (the trial), so the first quarter's paying number is the lowest.

**What to watch, beside the totals:**
- how many sign-ups start a trial;
- how many trials turn into payments;
- which limits sell, from GA's `select_promotion` (the upgrade dialog, built 7 Dec 2026);
- yearly against monthly.

## 7. Creators

The list and the outreach tracker are in `CREATOR-LIST.md`; the terms are in `CREATOR-AGREEMENT.md`.

**The offer:** a free First Class account, plus $5 for each follower who pays for Business with their code and $10 for First Class. They're paid monthly, once we've earned it back (`docs/JOBS.md` job 6; the agreement gains this once the payouts are built). Their followers get their first two months free with the code (60 days, with a card; decided 9 Dec 2026), where everyone else gets a 30-day trial.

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
- **Creators' bounties.** They're paid only from members who've already paid us more (`docs/JOBS.md` job 6).
- **Optional paid boosts,** only with your OK and only for a post already doing well on its own: £20 to £50 to test.
- **No other ads.**

## 10. More ideas to talk over

Claude's suggestions when the user asked what else could help (7 Dec 2026). Nothing here is agreed yet; the features among them are in `docs/FEATURE-PLAN.md`, "Ideas not built yet".

- **A beta group before launch.** 50 to 100 people (friends, family, a post in a travel group), about four weeks before launch, with First Class free. They find the holes in sign-up, trials and paying; they give the first quotes for the Pricing page; and some become the first members who pay.
- **Instagram's "Add Yours" sticker.** Start a chain, "How many countries have you been to?", with our story card (`docs/JOBS.md` job 7). Members and creators answer with their own card, and every answer links back.
- **Printables for Pinterest.** A checklist of every country, of the US states and of the World Heritage Sites, as free PDFs with the site's link (or for an email address, for the waiting list). Printables are among the most saved pins.
- **The yearly travel report.** Each January, counts from all maps with nobody named: the most visited countries by home country, the most stamped landmark, how many countries couples have been to together. Travel journalists and newsletters pick up stories like these. It needs a line in the privacy policy first.
- **Businesses that give gifts.** Once the bulk gift codes are built: a short email to a few travel agents, tour operators and wedding planners each week.
- **Podcasts and newsletters.** Ask to be a guest on travel podcasts and indie-founder podcasts. It's free, and a solo founder building a travel map is a story they like.
- **The daily landmark game** (`/daily`, built 9 Dec 2026): posted wherever the colour-in map goes (r/InternetIsBeautiful, the launch sites), and its result squares are the post.
