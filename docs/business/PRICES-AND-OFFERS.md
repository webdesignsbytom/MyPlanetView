# Prices and offers

Written 7 Dec 2026, from the code as it is that day; the prices and the founding members' price changed on 15 Dec 2026 (the user's decision). Every price is in pounds; other currencies are planned (`docs/JOBS.md` job 5). In VS Code, press Ctrl+Shift+V to see the tables drawn.

**Status:** **Built** means it works on the site now; **Planned** means it's in `docs/JOBS.md`, not built yet.

Keep this in step with `server/src/utils/constants/plans.js` and docs/API.md when anything changes.

## 1. The plans

| Plan            | Monthly | Yearly | Saving on yearly             |
| --------------- | ------- | ------ | ---------------------------- |
| **Economy**     | Free    | Free   | –                            |
| **Business**    | £5.99   | £47.99 | £23.89 (about 4 months free) |
| **First Class** | £7.99   | £63.99 | £31.89 (about 4 months free) |

Why (15 Dec 2026): by the month, cheaper than Polarsteps Plus (€8.99) and Visited ($9.99); by the year, dearer than theirs (about £15 to £27), as the site has what they don't. First Class is only £2 a month more than Business, to draw people up to it.

## 2. Maps

Every account gets **3 maps free**, all on its own plan (25 Dec 2026, the user's decision: it was the main map only, the other 2 on Economy; not worth confusing paying customers for the little it earned). Extra maps, a 4th and on, are on the account's plan too, at that plan's extra-map price.

| Plan of the account | An extra map, monthly | Yearly | What the extra map is                                                               |
| ------------------- | --------------------- | ------ | ----------------------------------------------------------------------------------- |
| Economy             | £3.99                 | £39    | A 4th map (and on), on Economy                                                      |
| Business            | £3.99                 | £39    | One more map on Business: a 4th map, or one of the 2 free maps moved up to Business |
| First Class         | £5.99                 | £59    | One more map on First Class, the same way                                           |

## 3. What each plan gets

A map's plan is its owner's. Everything not in this table is the same on every plan: the map styles, the passport, postcards, the poster, the 3D models, strings, games, challenges, Vs mode and sharing.

|                            | Economy                    | Business                                                           | First Class                        |
| -------------------------- | -------------------------- | ------------------------------------------------------------------ | ---------------------------------- |
| Photos of each country     | 30                         | 200                                                                | 1,000                              |
| Original photos kept       | No, a 2,400 px print copy  | Yes                                                                | Yes                                |
| Videos                     | No                         | No                                                                 | Yes, 20 per country                |
| Storage                    | No cap of its own          | 50 GB                                                              | 200 GB                             |
| Saved slideshows per map   | 2                          | 25                                                                 | 100                                |
| Postcard fronts            | City and wilderness photos | Also landmarks and your own photos                                 | Also landmarks and your own photos |
| Ad cards in galleries      | Every 12 photos            | None for you; people you share with who don't pay see one every 24 | None, for anyone                   |
| Passport cover             | Burgundy, gold             | Navy, silver                                                       | Black, gold, gilt edges            |
| Editors per map            | 5                          | 5                                                                  | 5                                  |

The cover is the plan's to start with; every plan can change its colour and lettering. The plan keeps the frame and edges.

## 4. Offers for members and new members

| Offer                                             | Who gets it                                                                               | What they get                                                                                                                      | How they get it                                                                                          | Card needed?                                          | Rules                                                                                                | Status          |
| ------------------------------------------------- | ----------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------- | ----------------------------------------------------- | ---------------------------------------------------------------------------------------------------- | --------------- |
| **Yearly price**                                  | Anyone paying                                                                             | About 4 months free (section 1)                                                                                                    | Choose "Yearly" at checkout                                                                              | Yes                                                   | –                                                                                                    | Built           |
| **Founding members' price** | The first 250 paying members | A quarter off: Business £4.49 a month or £35.99 a year, First Class £5.99 or £47.99, for as long as their subscription carries on | Pay for a plan, or start a free trial, while places are left (the Pricing page says how many) | Yes | One place per account. Kept on a change of plan; lost for good once the subscription ends (coming back is the usual price) | Built (off until its four Stripe prices are set) |
| **14 days to change your mind**                   | Anyone paying for the first time                                                          | Their money back                                                                                                                   | Ask within 14 days of the first payment                                                                  | –                                                     | First payment only                                                                                   | Built           |
| **A creator's code**                              | A creator's followers                                                                     | The first two months free on Business or First Class, whichever they choose                                                        | Sign up with the code (or a link with `?code=`), then choose a paid plan whenever they like              | Yes. It renews as paid after 30 days unless cancelled | Once per account. Not with the invite offer                                                          | Built           |
| **Your codes for life**                           | Whoever signs up with one                                                                 | Business or First Class for life, set when you make the code                                                                       | Sign up with the code, then verify their email                                                           | No                                                    | Sign-up only; as many uses as you set                                                                | Built           |
| **Invite a friend** ("Give a month, get a month") | A member and the friend they invite                                                       | The friend: the first month free on a paid plan. The member: a free month when the friend starts paying (table 5)                  | The member copies their invite link from the account page; the friend signs up through it                | Friend: yes. Member: no                               | The member gets 12 months a year at most                                                             | Built           |
| **The invite offer**                              | Someone with no account, invited by email to a Business or First Class map                | Half price for 3 months on that plan or a lower one; on a yearly plan, £8.99 off Business's first year or £11.99 off First Class's | Accept the invite, then subscribe within 7 days of signing up                                            | Yes                                                   | Once. Not if they signed up with a code                                                              | Built           |
| **A year as a gift**                              | Whoever the buyer gives it to                                                             | A year of Business or First Class                                                                                                  | The buyer pays £47.99 or £63.99 once on the Gifts page and gets a code; the person redeems it on their account | Buyer: yes. The person: no                            | Doesn't renew. Gifts of the same plan add up. Not for someone already paying for that plan or better | Built           |
| **A free membership from you**                    | Anyone you choose: creators, family, friends, partners                                    | Any paid plan for 1 to 36 months or for life, plus extra maps if you like                                                          | You set it on the admin users page                                                                       | No                                                    | You can end it any time                                                                              | Built           |
| **Free trials**                                   | Economy members: "Try Business" or "Try First Class". Business members: "Try First Class" | 30 days of that plan. A Business member keeps paying Business                                                                      | A "Try" button at a limit, on the Pricing page or the account page                                       | No                                                    | Once per plan per account                                                                            | Built           |
| **An offer on shared maps**                       | People looking at someone's shared map or trip                                            | A free account, and the map owner's invite code: their first month free on a paid plan, and the owner a month once they pay (table 5) | A card after they've looked around, never on arrival                                                     | Yes, for the free month                               | Once a visit. On unless the owner turns it off in Settings                                           | Planned (job 3) |

## 5. Invite a friend, step by step

This is how "Give a month, get a month" works today. Charlie is a member, and Jo is the friend.

| Step | What happens                                                              | Who gets what                                                                                                                   |
| ---- | ------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| 1    | Charlie copies their invite link from the account page and sends it to Jo | Nothing yet                                                                                                                     |
| 2    | Jo signs up through the link                                              | Jo has a free Economy account, as anyone does                                                                                   |
| 3    | Jo chooses Business or First Class, whenever they like                    | Jo's first 30 days are free. A card is needed, and Stripe charges on day 31 unless Jo cancels                                   |
| 4    | Jo's first real payment goes through, on day 31                           | Charlie gets a free month: a month's price off their next bill if Charlie pays, or a month of Business if Charlie is on Economy |
| –    | Jo stays on Economy, or cancels during the free month                     | Nobody gets a month                                                                                                             |

Nobody gets a free month at sign-up. Charlie's month comes only once Jo has paid, so we never give a month away for someone who doesn't pay.

## 6. What creators get

| What                      | Amount                                                                                                                                 | How                                            | Status                                                 |
| ------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------- | ------------------------------------------------------ |
| First Class               | Free for 24 months (`CREATOR-AGREEMENT.md`)                                                                                            | A free membership, set on the admin users page | Built                                                  |
| Their own code            | Their followers get the first two months free (table 4)                                                                                | Made on the admin promo codes page             | Built                                                  |
| Their numbers             | Sign-ups, verified, free months started, paying                                                                                        | From the promo codes page, on request          | Built                                                  |
| Money per paying follower | $5 for Business, $10 for First Class, once the follower has made two monthly payments or one yearly one, past the 14-day refund window | Monthly, by hand                               | Planned (job 6). The agreement changes once it's built |

## 7. Which offers go together

|                    | Creator's code   | Invite a friend                                        | Invite offer     | Gift                               | Free membership                       |
| ------------------ | ---------------- | ------------------------------------------------------ | ---------------- | ---------------------------------- | ------------------------------------- |
| **Creator's code** | –                | One or the other: a friend's invite link is a code too | One or the other | Yes                                | Yes                                   |
| **Invite offer**   | One or the other | One or the other                                       | –                | Yes                                | Yes                                   |
| **Gift**           | Yes              | Yes                                                    | Yes              | Yes, gifts of the same plan add up | The better plan counts while both run |

When someone has a paid plan from two places at once (paying and a gift, say), the better plan counts. Nothing is lost: a gifted year waits until one of the same plan already running ends.
