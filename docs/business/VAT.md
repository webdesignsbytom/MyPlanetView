# VAT: what to do before launch

Written 29 Nov 2026 for My Planet View's paid plans, gifts and extra maps, sold online to people (not businesses) all over the world through Stripe. This isn't tax advice: it's what to do and what to ask, so a short session with an accountant can settle it. The figures were right in mid-2026; check them when you act.

## Where things stand

- **The company is in the UK and isn't VAT-registered.** Decided 29 Nov 2026: no UK registration until turnover reaches the threshold (below).
- **Nothing is sold yet,** and there's nothing to register or pay until the first paid sale.
- **Stripe takes the payments.** Today's Checkout charges every country the same price and adds no tax. The terms already say "the price shown at checkout, including any VAT that applies, is what you pay" (`termsData.js`).

## The rules in short

### The UK

- **The threshold is £90,000** of UK taxable turnover over any rolling 12 months.
- **When you go over,** tell HMRC within 30 days of the end of that month. You're registered from the first day of the month after. If you expect to go over within the next 30 days alone, register at once.
- **Once registered:**
  - UK customers' prices include 20% VAT, so you keep £39.99 of a £47.99 yearly plan;
  - returns are quarterly, filed through Making Tax Digital software.
- **Two things to have the accountant confirm about what counts:**
  - sales to customers abroad are taxed where the customer lives, so they shouldn't count towards the £90,000;
  - services the company buys from abroad (Vercel, Cloudflare, Resend, Google) may count towards it, under the "reverse charge" rule. While those bills are small this doesn't matter, but it's worth knowing.

### The EU

- **EU VAT is due from the very first sale** to someone in the EU. The EU's €10,000 threshold only covers businesses based in the EU, not a UK sole trader.
- **You charge the rate of the customer's country,** never the rate of the country you register in. For example, France is 20%, Ireland 23% and Germany 19%. The lowest is Luxembourg at 17%, the highest Hungary at 27%.
- **The non-Union OSS scheme** saves registering in 27 countries:
  - you register once, in any EU country you choose;
  - you file one quarterly return listing your sales by country, and make one payment in euros;
  - that country passes each one its share.

### Elsewhere

More and more countries tax online services bought from abroad. Most have a threshold you won't reach early on:

| Country | Registration from (check the current figure) |
| --- | --- |
| Norway | NOK 50,000 of sales to Norway (its VOEC scheme) |
| Switzerland | CHF 100,000 of turnover worldwide |
| Australia | AUD 75,000 of sales to Australia |
| New Zealand | NZD 60,000 |
| Canada | CAD 30,000 (Quebec counts separately) |
| Singapore | SGD 100,000 there and SGD 1 million worldwide |
| Japan | ¥10 million of sales in Japan |
| The US | No VAT. Some states tax digital subscriptions, usually from $100,000 of sales into the state. |

**Some countries want registration from the first sale.** Among them are India, South Korea, Turkey, Saudi Arabia, Mexico and Kenya. For those, choose one of three things before you take payments:
- register once sales there start;
- block cards from those countries with a Stripe Radar rule until you do;
- or use a merchant of record (next section), which covers them all.

## The big choice: who handles it

| | A merchant of record | Stripe Tax and OSS yourself |
| --- | --- | --- |
| **What it is** | They're legally the seller. They charge, file and pay the tax everywhere. | Stripe works out and adds each customer's VAT at checkout. You register for OSS and file the returns. |
| **Who** | Stripe's own Managed Payments, or Paddle or Lemon Squeezy | Stripe, as now, with Stripe Tax switched on |
| **Roughly what it costs** | Managed Payments: about 3.5% on top of Stripe's usual fees. Paddle: 5% + 50¢ a sale, card fees included. | Stripe Tax: about 0.5% a sale, on top of Stripe's card and billing fees |
| **Your work** | None, beyond their review when you apply | An OSS registration, a return every quarter (even with no sales), the records, and watching other countries' thresholds |
| **The site's code** | Managed Payments may need only small changes, if it's open to a UK sole trader selling subscriptions. Paddle means redoing the billing: Checkout, the webhook, gifts, extra maps, the free month and the referral credits (which use Stripe's customer balance). | A small change (below) |

**Suggested:** about two months before the first paid sale, ask Stripe whether Managed Payments is open to the company. If it is, it's the least work for a one-person company: no returns anywhere, and the billing already built stays. If not, Stripe Tax and OSS is cheaper than Paddle, and far less work than rewriting the billing for it.

## The checklist

### Now

- [ ] Nothing to register or pay.
- [ ] Note an accountant to see about two months before the first paid sale, and take the questions at the end of this doc.

### About two months before the first paid sale

- [ ] Choose the route: a merchant of record, or Stripe Tax and OSS.
- [ ] **If a merchant of record:** apply. Their review can take days or weeks. Then tell Claude, who changes the billing to suit.

### Before the first paid sale, if you handle it yourself

- [ ] **Register for non-Union OSS** in one EU country, through that country's tax website. Ireland is the usual choice for a UK business, as its forms are in English; Malta's are too.
  - Register before the quarter you start selling in.
  - If you sell before you've registered, register by the 10th of the month after that first EU sale, and it counts from that sale.
- [ ] **In Stripe's dashboard:**
  - turn on Stripe Tax and add the OSS registration;
  - give the products a tax code for electronically supplied services (Stripe's list has a general one);
  - set every price as **tax-inclusive**, so £47.99 stays £47.99 and the VAT comes out of it.
- [ ] **In the code** (Claude does this):
  - switch Stripe Tax on in every Checkout (`automatic_tax`), the gift Checkout's price included (its `tax_behavior` set to inclusive);
  - ask for the billing country, and keep an existing customer's address up to date;
  - check that receipts and the account page show the VAT.
- [ ] **Keep two pieces of proof of each customer's country** that agree: the EU wants them from a seller outside the EU. The billing country and the card's country, both of which Stripe has, are the usual pair. Ask the accountant what to do when they disagree.
- [ ] **On the site:**
  - the Pricing page says "Prices include VAT where it applies";
  - the privacy policy keeps payment records for **ten** years, not six, as OSS requires for EU sales (`termsData.js`, "Records of payments").
- [ ] **For the countries taxed from the first sale** (above): decide whether to register, block their cards for now, or wait for a merchant of record. Stripe Tax's threshold monitoring shows where you're getting close in the others.

### Every quarter, if you handle it yourself

- [ ] **File the OSS return** by the end of the month after the quarter: 30 April, 31 July, 31 October and 31 January.
  - Take the sales per country from Stripe Tax's report.
  - Convert to euros at the European Central Bank's rate on the quarter's last day.
  - Pay the total by the same date.
  - File a nil return even in a quarter with no EU sales.
- [ ] **Refunds:** correct the quarter they belong to in a later return, within three years.
- [ ] **Keep the records for ten years,** ready to send if the tax office asks: each sale's country, date, amount and VAT, and the proof of country.

### Whichever route

- [ ] **Each month, check UK turnover over the last 12 months against £90,000.** Register within 30 days of the end of the month it goes over.
- [ ] **Business customers:** someone buying with an EU VAT number pays no VAT, under the reverse charge. It isn't needed at launch, as the plans are for people.

## Questions for the accountant

1. Merchant of record or OSS, for a UK sole trader selling subscriptions worldwide, starting small?
2. Which EU country to register in for OSS? Ireland?
3. Do sales to customers abroad stay out of the £90,000? Do the services the company buys from abroad (Vercel, Cloudflare) count towards it?
4. **Gift codes.** A year of Business is bought as a gift and redeemed later, possibly by someone in another country. Is the VAT due when it's bought, at the buyer's country's rate, or when it's redeemed, at the redeemer's (the voucher rules)? Stripe Tax charges it at the buyer's checkout.
5. **The proof of a customer's country:** what to do when the billing country and the card's country disagree.
6. **The countries taxed from the first sale** (India, South Korea, Turkey and the rest): register, or block their cards until sales justify it?
7. **Registering for UK VAT early, voluntarily:** worth it? It would let the company reclaim VAT on its costs, but UK customers would then pay 20% out of the same price.
8. **Printed products** (an idea of 29 Nov 2026: mugs, posters and prints through Printful, posted from its own print centres, some in the EU). Goods have their own VAT rules, different from the subscriptions'. How is a sale to a UK customer treated, and one to an EU customer posted from Printful's EU centre? Do they count towards the £90,000?

## Where this is recorded

- docs/HISTORY.md, "Payments", and docs/feature-plan.md, "Open decisions"
- docs/WAITING-ON-YOU.md, section 3
- docs/launch/LAUNCH-CHECKLIST.md, "Payments"
