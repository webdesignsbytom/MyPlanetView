# The legal review before launch

Written 19 Dec 2026. Everything a lawyer, or you, needs to read or answer before the site takes payments, in one place, so it can go to them in one go. The terms and the privacy policy are on the site's legal page (`/user-agreements`), written in `client/src/utils/data/termsData.js`. They are plain-English drafts written by Claude, never checked by anyone qualified.

EU VAT is a question for an accountant, not this review: [business/VAT.md](../business/VAT.md). Registering the name is in [business/TRADE-MARK.md](../business/TRADE-MARK.md).

## 1. Read the whole terms and privacy policy

Most of it was drafted as each feature was built. The parts about money matter most:

| Section | What it says (in short) |
| --- | --- |
| Plans and prices; renewing and cancelling | Monthly or yearly; cancelling stops the next renewal, the plan runs to the period's end |
| 14 days to change your mind | A full refund within 14 days of a first payment |
| Changing plan | Up or down at any time, Stripe sharing out what's paid |
| Free memberships and promo codes | A creator's code: 60 days free, then paid unless cancelled; a member's invite code: 30 days |
| Free trials (1.7.0) | 30 days with a card, then paid unless cancelled; reminders 7 days and 1 day before |
| Founding members' price (1.8.0) | 25% off for the first 250 paying members, kept while they pay |
| Gifts (1.2.0) | A refund within 14 days if not redeemed, no expiry, not for cash |
| Invite a friend (1.3.0) | The friend's first month free; the member a month's credit, up to 12 a year |
| The print shop (1.13.0) | Made to order, so no change-of-mind refund; damage or misprints put right within 60 days; the buyer's rights to their photo |
| Special offers (1.17.0) | Emailed only to people who said yes; 25% off for as long as they keep the plan |

Also in there: children (accounts from 13; 13 to 17 with a parent's or guardian's permission; an owner adding an under-18 editor confirms that permission), what happens to shared maps when an account is deleted, deleted maps kept 30 days, photo locations shown only to a map's editors, analytics only after cookie consent, and the affiliate disclosure (every offer card says "Ad").

## 2. Questions to ask

1. **The UK's new subscription rules** (Digital Markets, Competition and Consumers Act 2024): are they in force at launch, and do they need more than we do? We send reminders before a trial turns paid and before a yearly plan renews, and give 14 days' full refund on a first payment. The rules may also want a fresh cooling-off period when a trial turns paid and at each yearly renewal.
2. **"On this day" and "Welcome home" emails:** are they marketing under PECR? They're on for everyone unless switched off, with an unsubscribe link in each. If they are marketing, an opt-out box at sign-up would settle it. The emails that win back people who leave (not built yet) depend on the answer too.
3. **Special offers without the box (the "soft opt-in"):** may free accounts get the offer emails unless they tick "Don't send me offers", or only those who tick "Email me special offers", as now? The question: "Does a free account with paid upgrades count for the soft opt-in, given the EU court's Inteligo Media ruling?"
   - The soft opt-in needs the address collected "in the course of a sale or negotiations for a sale".
   - The EU court's Inteligo Media ruling (C-654/23, November 2025) counted a free account with no obligation to buy, on a site selling full access, as a sale, though it said the rule is read narrowly. It doesn't bind the UK, where the ICO names a free trial as "negotiations" and says nothing of free accounts.
   - If yes, the box turns round to "Don't send me offers" (PECR regulation 22(3)); every email already has an unsubscribe link. The same answer settles question 2.
   - The US needs only the unsubscribe link; Canada's and Australia's rules haven't been checked.
4. **Creators' payouts in the privacy policy:** should it say that when someone signs up with a creator's code, their payments are counted towards that creator's payout, and that Stripe's fingerprint of their card is kept to spot the same card twice? The card itself is never kept, and the creator never sees any of it.

## 3. The ICO's Children's Code self-assessment

Teenagers can have accounts and be editors on a map, so the ICO's Age Appropriate Design Code applies. Do the self-assessment and keep the outcome with the legal text. What's built for it: maps private by default, photo locations shown only to editors, no nudging and no profiling. The background is in [HISTORY.md](../HISTORY.md), "Children and editors".

## 4. The creator agreement

[business/CREATOR-AGREEMENT.md](../business/CREATOR-AGREEMENT.md), before any creator agrees to it:
- **Section 8, "Payment for paying followers":** new; read it.
- **Section 10** has a line Claude added for you to keep or take out: "When the agreement ends, we still pay what has already counted, with the next monthly payment."

When the answers are in, tell Claude: the terms are changed to match, and this file goes.
