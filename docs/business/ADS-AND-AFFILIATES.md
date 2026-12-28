# Ads and affiliates

Written 19 Dec 2026. How the site earns from its ad cards: the affiliate partners (who pay a share of what people book) and ad space sold directly to anyone who'll pay for it. What's built, which partners to apply to and when, and what selling the space would take. The rough sums of what either could earn are in [INCOME.md](INCOME.md) section 2.

## 1. The plan

Your split (19 Dec 2026):

| Where | Who it's for |
| --- | --- |
| **The photo galleries' cards and the slideshow's end card** | Ad space sold to anyone who pays for it |
| **The Travel Desk, the country guides' cards and "Print or download"** | Affiliate partners |

**Decided (19 Dec 2026, the user):** until an advertiser has booked the gallery space, affiliate cards fill it, so it earns something from day one. A booked advertiser always comes first in the slots they paid for.

**No empty ad slots** (19 Dec 2026, widened 26 Dec 2026, the user: "showing a variety of things"; every slot since 29 Dec 2026, the user: "we need to have no empty ad slots for going live"): every gallery slot and slideshow end card that no partner offer fills shows one of our own cards, marked as ours, never "Ad". A partner offer comes first in any slot it fits.

| Who's looking | Our cards |
| --- | --- |
| The map's owner, on the free plan | The shop's products (poster, framed poster, canvas, mug, postcard) and gifts half the time; then the plans (the founding members' price while places are left, else Business; First Class), the games (the daily landmark, Vs mode, challenges), or a part of their map they haven't opened yet |
| Someone signed in, on another person's free map (or a Business owner's, not paying) | The plans, deals (paying yearly, a gift) and things to try on their own map, a third each |
| Someone signed out, on a share link | The plans, deals (paying yearly, the free trial, a gift) and what the site does, a third each; anything needing an account opens the sign-up page |
| Anyone paying | Nothing: no ad slots, so nobody on Business is shown Business's card (29 Dec 2026, the user's rule) |

The other spots (the country guides' cards, the Travel Desk, "Print or download") stay empty until partners join. How it works: `client/src/utils/plans/houseCards.js`.

## 2. What's built

Every card, an affiliate's or an advertiser's, is the same thing: an **offer**, with a picture, a title, a line of words, a link, the countries it's for (or none, for everywhere), start and end dates, a weight (how often it's picked against the others) and its **placements** (where it may show).

| Placement | Where it shows | Who sees it |
| --- | --- | --- |
| Gallery | After every 12 photos in a country's or a trip's photos | Economy maps, and anyone viewing them. On a Business owner's map, only viewers who don't pay, every 24 photos. Never on First Class maps, and never to anyone who pays |
| Slideshow | The slideshow's end card | The same as the gallery |
| Country page | Two cards on each country guide | Everyone |
| Travel Desk | The trip page, a country's ticket and the guides, when someone opens it | Everyone, every plan |
| Print | Under "Print or download" and the poster's download | Whoever opens them (a map's editors) |

- **Each card says "Ad"** and is our own card: no partner's script, banner, pixel or cookie.
- **A click goes through our own address,** which counts it (offer, day and placement, nothing about the person) and sends them on. On a planned trip the link carries the trip's first stop and dates, so the partner's page opens on the right search. (Kept on 26 Dec 2026, the user's choice.)
- **The admin's offers page** (`/admin/offers`) adds, changes and turns off offers, imports and exports them as a file, and shows 30 days of clicks for each.
- **Not built:** counting how often each card is **seen** (section 4).

The kinds of offer: hotels, tours, flights, eSIMs, insurance, luggage, car hire, prints and other.

## 3. Affiliate partners

### When to apply

Once the site is live on myplanetview.me, with the published country guides and the privacy policy up. Partners and networks look at the site before saying yes, and the site, your contact details and your application must match, so never apply with a test address. Few ask for traffic numbers; the strictest brands do, so they come later.

### Who, in order

The terms below were found on 19 Dec 2026 and change often: check each one when you apply.

| Kind | Partner | How to join | What we found |
| --- | --- | --- | --- |
| Many at once | **Travelpayouts** | One account for many travel brands, one payout | Since April 2026 they review each site; some brands (Booking.com, Viator and a few others) ask about your traffic first, so a new site may be refused for those until it has visitors |
| Tours | **GetYourGuide** | Its own partner programme | Reviews every application; no stated minimum |
| Tours | **Viator** | Through Awin | A 30-day cookie; 4% on Awin's listing, 8% on Viator's own page; paid once the tour has happened; no discount codes |
| eSIMs | **Airalo** | Through Impact | Up to 10% |
| Insurance | **SafetyWing** | Its Ambassador programme | 10% reported, recurring on renewals; paid by PayPal or Wise |
| Hotels | **Booking.com** | Its own partner programme, or through Travelpayouts | No fixed traffic minimum reported; social media traffic not allowed unless they agree; paid from €100 |
| Car hire, flights, luggage | Through Travelpayouts, or a brand's own programme | | Not checked yet |
| Prints | Not needed for now | | The site's own print shop (Printful) sells prints; a photo book partner might come later |

### Before adding a partner

Check its terms allow what our cards do:
- our own card, with our own picture rather than their banner;
- a plain link with a destination and dates filled in;
- the word "Ad" on it.

### Adding one

1. Write its offers in the offers file (the format is in [docs/API.md](../API.md), "Travel offers": a key, the partner, the kind, the words, the link with its `{destination}`, `{country}`, `{checkin}` and `{checkout}` placeholders, a picture and the placements).
2. Import it on `/admin/offers`. Give affiliates the Travel Desk, country page and print placements, and the gallery and slideshow too while no advertiser has booked them (section 1).
3. On the live site, click one card of each kind: it should land on the partner's page with the place and dates filled in, and the admin page should count the click.

## 4. Selling the gallery space

### Who might buy it

Travel brands that want to reach people who travel: luggage and travel gear, cameras, eSIMs and insurance (directly rather than through an affiliate network), tour operators, airlines, and tourism boards (a card shown only on one country's photos). Cards can already be aimed at countries.

### How to charge

| Way | How it works | When it suits |
| --- | --- | --- |
| **Per thousand views** | The advertiser pays for each 1,000 times their card is seen | Once views are counted; the usual way |
| **A flat fee per month** | One advertiser has the gallery space, or one country's, for a month | Early on, while the numbers are small; easiest to sell and to invoice |

An example of the sums, not a forecast: 100,000 card views a month at £5 per thousand is £500 a month.

### What has to be built first

1. **Counting views:** built (19 Dec 2026). A card counts once it has been half on screen for a second, by offer, day and placement, nothing about the person, the same way clicks are; robots aren't counted. The admin's **Ad Analytics** page (`/admin/offer-results`) shows views, clicks and the click rate for 7, 30 or 90 days or 12 months, per day, per placement and per offer, with spreadsheets to download.
2. **A report for each advertiser:** their card's views, clicks and click rate by month, to download from the admin's offers page.
3. **A page or a PDF for advertisers** (a "media kit"): who sees the cards, how many views a month, the prices, what's allowed.
4. **An agreement** for advertisers: what they get, the price, that we may refuse or take down a card, and that no data about the site's people is shared.

Invoicing needs no building: Stripe's dashboard sends one-off invoices.

### Rules for every ad

- It says "Ad" (the UK's advertising code), and its link is marked as sponsored.
- No scripts, pixels or cookies from the advertiser, ever: the picture is uploaded to our own storage. That's also a selling point to advertisers who care about privacy.
- Nothing about a person, their map or their photos is sent to an advertiser.
- **Teenagers have accounts** (from 13), so never advertise what the code keeps away from children: gambling, alcohol, foods high in fat, salt or sugar, vapes, and anything for adults only.
- Ads stay in their slots: never on the map itself, in the passport or in emails.
- The terms' and FAQ's disclosure is written for affiliates; check it covers ads sold directly too (part of the legal review, [docs/launch/LEGAL-REVIEW.md](../launch/LEGAL-REVIEW.md)).
- Selling ads to businesses, in the UK and abroad, is a VAT question for the accountant ([VAT.md](VAT.md)).

## 5. In order

1. **Before launch:** nothing more to build: view counting is in (section 4). Run `npx prisma migrate deploy` for `20261219120000_offer_views` with the rest.
2. **Once live on the domain:** apply to Travelpayouts, GetYourGuide, Viator, Airalo and SafetyWing; import their offers.
3. **Once there's steady traffic:** apply to the stricter brands (Booking.com, and those Travelpayouts holds back).
4. **After a month or two of view counts:** the media kit, then contact advertisers, starting with flat monthly deals.
5. **Each month:** look at the views and clicks on `/admin/offer-results`, drop cards nobody clicks, and give the best more weight.

## 6. Your decisions

- Anything else you'd never advertise, beyond section 4's list.

## Where the partner terms came from

- [Travelpayouts: why a project may not be accepted to some programmes](https://support.travelpayouts.com/hc/en-us/articles/12865117818002-Why-may-a-Project-not-be-accepted-to-some-programs)
- [Travelpayouts: traffic pre-approval for some brands](https://www.travelpayouts.com/blog/changes-to-the-subscription-terms/)
- [GetYourGuide on UpPromote's directory](https://uppromote.com/affiliate-directory/getyourguide/)
- [Viator on Awin](https://ui.awin.com/merchant-profile/11018), [Viator's Awin terms](https://ui.awin.com/merchant-profile-terms/11018) and [Viator's partner page](https://partnerresources.viator.com/)
- [Airalo's affiliate programme](https://www.airalo.com/m/resources/airalo-affiliate-program)
- [SafetyWing's Ambassador programme](https://safetywing.com/ambassador)
- [Booking.com's programme, as summarised by Affilimate](https://affilimate.io/programs/booking-com-affiliate-program/)
