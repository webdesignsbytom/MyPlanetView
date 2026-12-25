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

| Cost                                   | A year | The guess behind it                                                                                                                                                                                                  |
| -------------------------------------- | ------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Card and billing fees (Stripe)         | £3,398 | 3.2% + 20p a payment: a mix of UK cards (1.5% + 20p) and cards from abroad (2.5% to 3.15% + 20p), plus Stripe Billing's 0.7% (check Stripe's UK Billing page). Monthly payers pay 12 times a year, so they cost most |
| Photo storage (Cloudflare R2)          | £960   | 5 GB per paying member (their originals are kept) and 50 MB per free account (33,000 of them, if 3% pay), at $0.015 a GB a month                                                                                    |
| Videos (Mux)                           | £216   | 500 First Class members with 15 minutes of video each, at about $0.003 a minute a month. Watching is free up to 100,000 minutes a month, and this is about 22,500. Cloudflare Stream would have cost about £576      |
| The server, email and the domain       | £400   | Vercel Pro and Resend Pro at about $20 a month each, and the domain. The website's hosting and the database are on servers already paid for                                                                         |
| **Total**                              | £4,974 |                                                                                                                                                                                                                      |

Not taken off yet:

- **VAT** ([VAT.md](VAT.md)): the company isn't VAT-registered, but VAT on EU customers is due from the first sale, and UK VAT once UK sales pass £90,000 a year.
- **A merchant of record**, if chosen to handle that tax: Stripe's Managed Payments is about 3.5% more, so about £2,300 a year at 1,000 members, half and half.
- Corporation tax, refunds, and your own time. The print shop is left out: it makes its own profit ([PRINT-SHOP.md](PRINT-SHOP.md)).
