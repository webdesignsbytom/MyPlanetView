# Income

Written 17 Dec 2026: rough sums of what the site could bring in a year, from the paid plans and from the ads. These are guesses, as the site has no live users yet. Every figure is a year's income in pounds, before any costs and taxes; section 3 (added 25 Dec 2026) takes the running costs off, for the profit. In VS Code, press Ctrl+Shift+V to see the tables drawn.

The prices are those decided on 15 Dec 2026 ([PRICES-AND-OFFERS.md](PRICES-AND-OFFERS.md)); change these tables when they change.

## 1. From paying members

| Plan        | Usual monthly | Usual yearly | Founding monthly | Founding yearly |
| ----------- | ------------- | ------------ | ---------------- | --------------- |
| Business    | £5.99         | £47.99       | £4.49            | £35.99          |
| First Class | £7.99         | £63.99       | £5.99            | £47.99          |

Every table here counts the first 250 members at the founding price, and half of all members on Business and half on First Class. "Half and half" in the billing column means half pay monthly and half yearly.

### 1,000 members

| How they pay  | A year  |
| ------------- | ------- |
| All monthly   | £78,630 |
| Half and half | £65,560 |
| All yearly    | £52,490 |

### Members needed for £100,000 a year

| How they pay  | Members |
| ------------- | ------- |
| All monthly   | 1,255   |
| Half and half | 1,493   |
| All yearly    | 1,849   |

### 2,000 members

| How they pay  | A year   |
| ------------- | -------- |
| All monthly   | £162,510 |
| Half and half | £135,495 |
| All yearly    | £108,480 |

## 2. From ads

The ads are affiliate links (hotels, tours, insurance): they earn only when someone clicks through and books, and cost nothing to run, so what they earn is profit.

### Ad cards on free accounts' maps

Economy maps show a card after every 12 photos in a country, and one at the end of a slideshow; paying members see none.

| Free accounts | Low  | Middle | High    |
| ------------- | ---- | ------ | ------- |
| 20,000        | £50  | £750   | £5,400  |
| 33,000        | £80  | £1,240 | £8,910  |
| 50,000        | £125 | £1,875 | £13,500 |

The guesses behind them:

| Guess                                                                      | Low | Middle | High |
| -------------------------------------------------------------------------- | --- | ------ | ---- |
| Cards seen per free account a year (with friends opening their shared map) | 10  | 25     | 60   |
| Clicks per 100 cards                                                       | 0.5 | 1      | 1.5  |
| Earned per click                                                           | 5p  | 15p    | 30p  |

20,000, 33,000 and 50,000 free accounts are what sit behind 1,000 paying members if 5%, 3% or 2% of free accounts pay.

### Ad cards on the country guides

Every guide shows two cards to everyone who visits.

| Guide visits a month | Low  | Middle | High   |
| -------------------- | ---- | ------ | ------ |
| 10,000               | £120 | £480   | £1,920 |
| 50,000               | £600 | £2,400 | £9,600 |

## 3. Costs and profit

Added 25 Dec 2026, after videos moved to Mux. Section 1's income from members, with a year's running costs taken off. Still before VAT, corporation tax and any merchant-of-record fee (below). The ads in section 2 add to these, as they cost nothing to run.

### Profit with 1,000 members

| How they pay  | Income  | Costs  | Profit  |
| ------------- | ------- | ------ | ------- |
| All monthly   | £78,630 | £6,492 | £72,138 |
| Half and half | £65,560 | £4,974 | £60,586 |
| All yearly    | £52,490 | £3,456 | £49,034 |

### Members needed for £100,000 profit a year

| How they pay  | Members |
| ------------- | ------- |
| All monthly   | 1,359   |
| Half and half | 1,605   |
| All yearly    | 1,965   |

### Profit with 2,000 members

| How they pay  | Income   | Costs   | Profit   |
| ------------- | -------- | ------- | -------- |
| All monthly   | £162,510 | £12,752 | £149,758 |
| Half and half | £135,495 | £9,688  | £125,807 |
| All yearly    | £108,480 | £6,623  | £101,857 |

### Where the costs go

For 1,000 members, half and half. Costs in dollars are counted at 80p a dollar.

| Cost                             | A year | The guess behind it                                                                                                                                                                                                  |
| -------------------------------- | ------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Card and billing fees (Stripe)   | £3,398 | 3.2% + 20p a payment: a mix of UK cards (1.5% + 20p) and cards from abroad (2.5% to 3.15% + 20p), plus Stripe Billing's 0.7% (check Stripe's UK Billing page). Monthly payers pay 12 times a year, so they cost most |
| Photo storage (Cloudflare R2)    | £960   | 5 GB per paying member (their originals are kept) and 50 MB per free account (33,000 of them, if 3% pay), at $0.015 a GB a month                                                                                     |
| Videos (Mux)                     | £216   | 500 First Class members with 15 minutes of video each, at about $0.003 a minute a month. Watching is free up to 100,000 minutes a month, and this is about 22,500. Cloudflare Stream would have cost about £576      |
| The server, email and the domain | £400   | Vercel Pro and Resend Pro at about $20 a month each, and the domain. The website's hosting and the database are on servers already paid for                                                                          |
| **Total**                        | £4,974 |                                                                                                                                                                                                                      |

Not taken off yet:

- **VAT** ([VAT.md](VAT.md)): the company isn't VAT-registered, but VAT on EU customers is due from the first sale, and UK VAT once UK sales pass £90,000 a year.
- **A merchant of record**, if chosen to handle that tax: Stripe's Managed Payments is about 3.5% more, so about £2,300 a year at 1,000 members, half and half.
- Corporation tax, refunds, and your own time. The print shop is left out: it makes its own profit ([PRINT-SHOP.md](PRINT-SHOP.md)).

## 4. Every way a member can pay

Added 28 Dec 2026: what each kind of member pays, from the site's own rules (`server/src/utils/constants/plans.js` and docs/design/API.md). Pounds, before Stripe's fees (section 3). Which offers can be used together is in [PRICES-AND-OFFERS.md](PRICES-AND-OFFERS.md), section 7.

How to read the next two tables:

- **Monthly** columns: what they pay in their first 12 months, free months included. For example, a free month and then 11 payments.
- **Yearly** columns: their first payment and when it's taken.
- **Founding** columns: the first 250 paying members, who keep that price while they keep paying. The **usual** columns are for everyone after them.

### Business

| How they start | Free | Founding, monthly | Founding, yearly | Usual, monthly | Usual, yearly |
| --- | --- | --- | --- | --- | --- |
| Pays straight away | None | 12 × £4.49 = £53.88 | £35.99 today | 12 × £5.99 = £71.88 | £47.99 today |
| A free trial, or a friend's invite code | 1 month | 11 × £4.49 = £49.39 | £35.99 after 30 days | 11 × £5.99 = £65.89 | £47.99 after 30 days |
| A creator's code | 2 months | 10 × £4.49 = £44.90 | £35.99 after 60 days | 10 × £5.99 = £59.90 | £47.99 after 60 days |
| The invite offer (invited to a paid map, buys within 7 days) | None | 3 × £2.25 + 9 × £4.49 = £47.16 | £27.00 today, then £35.99 a year | 3 × £3.00 + 9 × £5.99 = £62.91 | £39.00 today, then £47.99 a year |
| A special offer by email (only once the 250 founding places are gone) | None | – | – | 12 × £4.49 = £53.88 | £35.99 today, and every year |
| A gift | 12 months | £0: the buyer paid £47.99 once | | | |
| A code for life, or a free membership from an admin | For ever | £0 | | | |

### First Class

| How they start | Free | Founding, monthly | Founding, yearly | Usual, monthly | Usual, yearly |
| --- | --- | --- | --- | --- | --- |
| Pays straight away | None | 12 × £5.99 = £71.88 | £47.99 today | 12 × £7.99 = £95.88 | £63.99 today |
| A free trial, or a friend's invite code | 1 month | 11 × £5.99 = £65.89 | £47.99 after 30 days | 11 × £7.99 = £87.89 | £63.99 after 30 days |
| A creator's code | 2 months | 10 × £5.99 = £59.90 | £47.99 after 60 days | 10 × £7.99 = £79.90 | £63.99 after 60 days |
| The invite offer (invited to a paid map, buys within 7 days) | None | 3 × £3.00 + 9 × £5.99 = £62.91 | £36.00 today, then £47.99 a year | 3 × £4.00 + 9 × £7.99 = £83.91 | £52.00 today, then £63.99 a year |
| A special offer by email (only once the 250 founding places are gone) | None | – | – | 12 × £5.99 = £71.88 | £47.99 today, and every year |
| A gift | 12 months | £0: the buyer paid £63.99 once | | | |
| A code for life, or a free membership from an admin | For ever | £0 | | | |

- **The invite offer, monthly:** half price for the first 3 months. Half of £4.49 is 224½p and Stripe rounds the half penny, so the 3-month figures are to a few pence.
- **The invite offer, yearly:** one amount off the first year, £8.99 on Business and £11.99 on First Class. That's what half price for 3 months saves at the usual monthly price.
- **A special offer** is 25% off for as long as they keep the plan, so it's the founding price for people who missed it. Someone who takes a free trial or a code's free months while an offer runs pays the offer's price after their free days.
- **A free trial** is once per plan, per account and per card. A code's free days take the free trial's place, they don't add to it. The invite offer never comes with free days.

### Extra maps

| Extra map on | Monthly | Yearly | Monthly, over a year |
| --- | --- | --- | --- |
| Economy or Business | £2.99 | £29.00 | £35.88 |
| First Class | £3.99 | £39.00 | £47.88 |

Never at a founding or offer price, and never with free days. One added part-way through a month or year is charged today for the time left.

### Gifts

| Gift | The buyer pays | The friend gets |
| --- | --- | --- |
| Business | £47.99, once | 12 months of Business |
| First Class | £63.99, once | 12 months of First Class |

Always the usual yearly price. Nothing renews: after the year, the friend chooses whether to pay. A gift refunded before it's used stops working.

### Give a month, get a month: what it costs us

When a friend who joined with a member's invite link makes their first payment, the member gets:

| The member | They get | Cost to us |
| --- | --- | --- |
| Pays by card for Business | £5.99 off their next bill | £5.99 |
| Pays by card for First Class | £7.99 off their next bill | £7.99 |
| Doesn't pay by card | A month of Business free | No money: a month's storage |
| Has a plan for life | Nothing | – |

The credit is always the usual monthly price, even for a founding member, and in the currency they pay in. A member gets 12 at most a year. It comes once the friend's 14 days to change their mind are over, so a friend who takes their refund earns the member nothing. The friend's own free month is in the tables above.

### Creator payouts: what they cost us

| The follower pays for | The creator gets | In pounds (80p a dollar) | What's left of the follower's first payments |
| --- | --- | --- | --- |
| Business, monthly | $5 | £4 | 2 × £4.49 = £8.98, less £4 = £4.98 |
| Business, yearly | $5 | £4 | £35.99, less £4 = £31.99 |
| First Class, monthly | $10 | £8 | 2 × £5.99 = £11.98, less £8 = £3.98 |
| First Class, yearly | $10 | £8 | £47.99, less £8 = £39.99 |

At founding prices, after the code's two free months. A creator earns it once the follower has made 2 monthly payments or 1 yearly one, and is paid 14 days later, in dollars. A refund before then cancels it.

### Changing plan part-way

Since 28 Dec 2026 every change is charged at once. A founding member keeps the founding price on the new plan.

| Change | What happens | Example (usual prices) |
| --- | --- | --- |
| Move up | The difference is charged today, for the time left | Halfway through a £5.99 month, to First Class: about £1.00 today |
| Move down | A credit comes off the next payment | Halfway through a £7.99 month, to Business: about £1.00 off the next one |
| Monthly to yearly | The year is charged today, less what's left of the month | Halfway through a £5.99 month: about £45.00 today |
| Yearly to monthly | What's left of the year becomes a credit for the next payments | Halfway through a £47.99 year: about £24.00 of credit, about 4 monthly payments |
| Add an extra map | Charged today for the time left | Halfway through a month: about £1.50 |
| Any change during free days | Nothing until the free days end | – |

### When payments stop or go back

| What happens | The money | The plan |
| --- | --- | --- |
| They cancel | Nothing more is charged; nothing is refunded | Kept to the end of the time paid for, then Economy |
| A payment fails | Stripe tries again | Kept while Stripe tries; Economy if Stripe gives up |
| They press "Cancel and refund" within 14 days of their first payment for a plan or extra maps | Refunded in full straight away, with anything else charged on that plan in those days. Nobody has to approve it | Cancelled at once: Economy from then. A founding place goes back to the 250 |
| The same card had a refund on another account, or this account had one before | The button refuses it; they can email you | Carries on as before |
| They ask by email within the 14 days (the button refused, or they deleted their account) | You decide; if you refund, do it in Stripe's dashboard | **Carries on until you cancel it too**: in Stripe, cancel the subscription immediately |
| They ask after those 14 days, or about a renewal | Not refunded (the terms), unless consumer law says otherwise | Runs to the end of the time paid for, if they cancel |
| A gift, within 14 days of buying it and not yet redeemed | You refund it in full, by hand in Stripe | The code stops working at once. A redeemed gift isn't refunded |
| They delete their account | The subscription is cancelled at once; nothing is refunded | Gone with the account |
| A founding member leaves | – | Their place stays counted; if they come back, they pay the usual price |

The refund rules are in the terms ("14 days to change your mind"). The button is on the account page's plan card for the 14 days after an account's first payment, once per account and once per card. Cancelling on Stripe's billing page doesn't refund anything. Stripe keeps its fee on a refunded payment. An invite's free month waits until the friend's 14 days are over, and a creator's payout already waited.

Pausing gets turned off in the live Stripe account (GO-LIVE.md, step 32), so members can't pause. If a plan ever is paused, it counts as Economy until it's resumed.

### Other currencies

Each currency has prices of its own, not conversions.

| Currency | Business, month / year | First Class, month / year | Founding Business | Founding First Class | Extra map (Economy, Business) | Extra map (First Class) | Invite offer off a year (Business / First Class) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Pounds | £5.99 / £47.99 | £7.99 / £63.99 | £4.49 / £35.99 | £5.99 / £47.99 | £2.99 / £29.00 | £3.99 / £39.00 | £8.99 / £11.99 |
| US dollars | $7.99 / $59.99 | $9.99 / $79.99 | $5.99 / $44.99 | $7.49 / $59.99 | $3.99 / $39.00 | $4.99 / $49.00 | $11.99 / $14.99 |
| Euros | €6.99 / €54.99 | €8.99 / €74.99 | €5.24 / €41.24 | €6.74 / €56.24 | €3.99 / €39.00 | €4.99 / €49.00 | €10.49 / €13.49 |
| Canadian dollars | $9.99 / $79.99 | $13.99 / $109.99 | $7.49 / $59.99 | $10.49 / $82.49 | $5.99 / $59.00 | $6.99 / $69.00 | $14.99 / $20.99 |
| Australian dollars | $11.99 / $89.99 | $15.99 / $119.99 | $8.99 / $67.49 | $11.99 / $89.99 | $6.99 / $69.00 | $7.99 / $79.00 | $17.99 / $23.99 |

- **Gifts** cost the usual yearly price in the buyer's currency.
- **A friend's month of credit** is the usual monthly price in the member's currency.
- **Creators** are always paid in US dollars.
- **Anyone elsewhere** (Indonesia, say) can pay in their own money on Stripe's checkout. They pay Stripe's conversion fee, about 4%, and you get the price in one of the five currencies.
