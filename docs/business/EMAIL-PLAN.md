# Email plan

Written 7 Dec 2026 (the user: "we need a doc with email plan to get people to stay"). **What it's for:** more free accounts start a trial, more trials go on paying, fewer members leave, and some who left come back. The build is `docs/JOBS.md` job 13.

## The rules for every email

- **One job each.** Every email asks for one thing, and isn't sent once that thing is done: no "add your first photo" to someone who has.
- **Two a week at most** to one person, not counting the emails they need (verifying, passwords, payments, a trial's reminders).
- **A list each, with a way out.** Each kind has an unsubscribe link and a switch on the account page's "Emails we send", as "On this day" and "Welcome home" do. The emails people need have none.
- **Consent.** The same open question as "On this day" (`docs/WAITING-ON-YOU.md`): UK law (PECR) may count these as marketing.
- **No tracking of opens or clicks** (the site's privacy promise). Links carry campaign tags (`utm_source=email&utm_campaign=<the email>`), and we count whether the step was done.
- **Short.** A picture of their own map where we can (the share card), a few lines, one button.
- **Sent by the daily emails run** (the cron that sends "On this day"), each email claimed before it's sent so it never goes twice.

## 1. New accounts: the first fortnight

Economy, no card.

| Day | Email | Its job | Not sent if |
| --- | --- | --- | --- |
| 0 | Verify your email (built) | A working account | |
| 1 | "Your map so far" | Their count and their map's picture; "Where have you been?" and a first photo | Both done |
| 3 | "Your passport" | The stamps they have; a "been here" tick or a photo stamps a landmark | They have 5 stamps or more |
| 6 | "Who travels with you?" | Invite a partner or family onto the map: shared maps keep people | Someone else is on the map |
| 10 | "Every photo, kept safe" | The paid plans' pitch (`SELLING-POINTS.md` "What paying adds"), then "Try First Class free for 30 days" | On a trial or paying |
| 13 | "Send a postcard" | A postcard from a place they've been: sharing brings sign-ups | They've sent one |

After that, only "On this day" and "Welcome home" (both built), unless they start a trial.

## 2. A free trial

A card is taken at the start (`docs/JOBS.md` job 12), and the plan is paid from day 31 unless cancelled.

| Day | Email | Its job |
| --- | --- | --- |
| 0 | "Your First Class trial has started" | What to try first (originals kept, videos on First Class); the day of the first payment, its amount and how to cancel |
| 10 | "What you've kept so far" | The photos and originals added during the trial, or, with none yet, how to add them. People who use what they pay for stay |
| 23 | The reminder, 7 days before (built) | The day, the amount and how to cancel |
| 29 | The reminder, the day before (built) | The same |
| 31 | "Welcome to First Class" | Thanks, what they have, and their founding price if they have one (Stripe sends the receipt) |

The reminders are needed whatever we'd like: card schemes and consumer law expect a reminder before a free trial turns into a payment, and the terms promise one.

## 3. Members

- **Built:** "On this day" and "Welcome home".
- **Your year in travel,** in late December: an email pointing to the year's recap on the map.
- **A monthly note,** the first week of each month: the month's photo theme, what's new on the site, and one place in season ("Where to go in March"). Its job is a reason to open the map every month.
- **"Your map misses you,"** after 45 days without a visit: one of their own photos, as "On this day" picks one. Needs the day they were last seen (from their sessions).
- **"Your year with First Class,"** 14 days before a yearly plan renews: what they added in the year (photos and originals kept, countries, stamps), then the date and the amount. Stripe's own renewal email is on too (`docs/launch/LAUNCH-CHECKLIST.md`).
- **A failed payment:** Stripe's own emails and retries (the checklist).

## 4. Leaving

- **Before the cancel goes through,** a page of our own instead of going straight to Stripe's portal:
  - pause for 1, 2 or 3 months (Stripe pauses the payments);
  - switch to yearly;
  - a founding member is told they'd lose their founder's price;
  - one question: why (too dear, not travelling now, something missing, something else).
- **Straight after cancelling:** "Your plan ends on <date>": what stays (every photo, the whole map), what changes, and a button to undo it.
- **A trial cancelled:** one offer to stay (the founding price, or 20% off the first year).
- **30 days after a plan has ended:** "Your map is still here": one of their photos and an offer to come back. Once only.
- **Each January:** one "new year, new trips" email to people who left.

## What to measure

From the admin overview and GA's campaign tags:
- how many new accounts start a trial;
- how many trials go on paying;
- cancellations and their reasons;
- pauses that come back paying;
- people who came back.

Change one email at a time, and look again a month later.

## What to build

- **Server:** the templates, a list in `EMAIL_LISTS` for each kind, the day someone was last seen, each email's claim (as `claimTrialNoticeInDB`) and its "not sent if" check in the daily run, under its daily limit.
- **Client:** the switches in "Emails we send", and the leaving page.
- **Mock mode:** the leaving page's routes.
- **Tests:** as every job.

**The order:**
1. The first fortnight and the trial's day 0.
2. Leaving.
3. Members.
