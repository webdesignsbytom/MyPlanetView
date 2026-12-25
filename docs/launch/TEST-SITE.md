# The test site: what's left to set up and try

Written 19 Dec 2026. The test site is the real address, `https://myplanetview.me` (InMotion), with the API on Vercel at `https://api.myplanetview.me` (both since 26 Dec 2026), with Stripe in **test mode** on a different Stripe account: the site's own Stripe account isn't made yet (it comes at launch, `LAUNCH-CHECKLIST.md` section 3). This is what's still to set up there, then what to try with test cards, before any of it is repeated live. Only open items are here; when one is done, it comes off.

Commands are for your bash terminal, from `server/`. Each one that talks to Stripe or Printful needs the live env file, so it starts with `DOTENV_CONFIG_PATH=<live env file>`.

## 1. Set up

1. **Stripe's test prices are the new amounts.** Prices made in Stripe before 15 Dec 2026 still charge the old ones (£4.99, £49, £9.99, £99). In Stripe's dashboard (test mode), Product catalogue, check each product has these, and that each price's id is in its key on Vercel:

   | Key on Vercel | Amount |
   | --- | --- |
   | `STRIPE_PRICE_REGULAR_MONTH` | Business, £5.99 a month |
   | `STRIPE_PRICE_REGULAR_YEAR` | Business, £47.99 a year |
   | `STRIPE_PRICE_PREMIUM_MONTH` | First Class, £7.99 a month |
   | `STRIPE_PRICE_PREMIUM_YEAR` | First Class, £63.99 a year |
   | `STRIPE_PRICE_EXTRA_MAP_MONTH` | An extra map (Economy and Business owners), £3.99 a month |
   | `STRIPE_PRICE_EXTRA_MAP_YEAR` | The same, £39 a year |
   | `STRIPE_PRICE_PREMIUM_EXTRA_MAP_MONTH` | An extra map (First Class owners), £5.99 a month |
   | `STRIPE_PRICE_PREMIUM_EXTRA_MAP_YEAR` | The same, £59 a year |

2. **The four founding prices** (not set on the test site: it offers no founding price). Add them to the Business and First Class products, then set their ids on Vercel and redeploy:

   | Key on Vercel | Amount |
   | --- | --- |
   | `STRIPE_PRICE_REGULAR_FOUNDING_MONTH` | Business, £4.49 a month |
   | `STRIPE_PRICE_REGULAR_FOUNDING_YEAR` | Business, £35.99 a year |
   | `STRIPE_PRICE_PREMIUM_FOUNDING_MONTH` | First Class, £5.99 a month |
   | `STRIPE_PRICE_PREMIUM_FOUNDING_YEAR` | First Class, £47.99 a year |

   Check: the Pricing page says "Founding members' price: 250 of 250 places left".

3. **Stripe's webhook,** in the test account the site borrows (not the site's own, which isn't made yet): Stripe's dashboard (test mode), Developers, Webhooks.
   - **The address is `https://api.myplanetview.me/api/billing/webhook`.** The API's old address, `https://my-planet-view.vercel.app`, was deleted on 26 Dec 2026. If the test account has an endpoint at the old address, edit its address (the signing secret stays the same, so nothing changes on Vercel); if it has none, add one. Without it, a test payment goes through but the plan never changes.
   - It must send all six events:
     - `checkout.session.completed`
     - `customer.subscription.created`, `customer.subscription.updated` and `customer.subscription.deleted`
     - `invoice.paid` (without it, no creator's payout is ever counted)
     - `charge.refunded` (refunded gifts and cancelled payouts)

4. **Printful's prices.** Its webhook is registered at `https://api.myplanetview.me` (26 Dec 2026). Left: compare Printful's costs with our prices (orders nothing), from `server/`:

   ```
   DOTENV_CONFIG_PATH=.env.production npm run shop:check
   ```

5. **The database for counting offer card views** (built 19 Dec 2026), once it's merged to `master` and deployed. Without it, the admin's Ad Analytics page and the card counts fail:

   ```
   DOTENV_CONFIG_PATH=<live env file> npx prisma migrate deploy
   ```

   It adds `20261219120000_offer_views`. Then open a map as an Economy member with 13 photos in one country, scroll to the card, wait a few seconds, and check `/admin/offer-results` shows a view.

6. **Prices in each visitor's currency** (built 19 Dec 2026), once it's merged and deployed. The same `migrate deploy` adds `20261219180000_prices_in_currencies`; without it, billing pages fail. Then give every Stripe price its other currencies (check first, then for real):

   ```
   DOTENV_CONFIG_PATH=<live env file> npm run stripe:currencies -- --check
   DOTENV_CONFIG_PATH=<live env file> npm run stripe:currencies
   ```

   It lists each price and what it sets. A price whose pounds aren't the price list's is reported and left alone: tell Claude which.

## 2. Try each one with a test card

Stripe's test card is `4242 4242 4242 4242`, any future date, any three digits.

1. **A full round.** Pay for Business monthly, add an extra map, switch to yearly, then cancel in "Manage billing". The plan runs to the end of the period, then the extra maps lock: they can still be opened, take no new photos, and nothing is deleted.
2. **A free trial.** On a new Economy account, "Try First Class": Checkout asks for the card and shows 30 days free; the account page says how many days are left and the first payment's day. Cancel it in "Manage billing".
3. **The founding price.** After setup step 2, a new account's Checkout shows £4.49 for Business monthly, and the Pricing page's count goes down by one once it's paid.
4. **A creator's code.** Sign up from `/sign-up?code=<a creator's code>`, start Business: Checkout shows 60 days free. To see the payout counted, the subscription has to reach two paid months, which takes a Stripe test clock; Stripe only puts a customer on a test clock when it's made there, and the site makes its own customers, so ask Claude to work out the steps when you get here. Expected: `/admin/creators` shows the payout waiting, payable 14 days after the payment that earned it. Then refund a payment in another round: its payout is cancelled.
5. **"Invite a friend".** A friend signs up with your invite code and pays after their free month: your account gets a month's credit in Stripe (or a month of Business if you don't pay).
6. **A gift.** Buy a year of Business as a gift on `/gifts`, redeem the code on another account. Refund another gift in Stripe before it's redeemed: its code stops working.
7. **The print shop.** Order a poster with a test card: it reaches Printful as a draft, never printed or charged. Check the order's page and the admin's `/admin/shop`, then delete the draft in Printful.
8. **Another currency.** On the Pricing page, signed out, choose "US dollars" under "Prices in": Business shows $7.99. Sign up on that browser, start a Business Checkout: Stripe shows $7.99 (or $5.99 while founding places are left). Once paid, the Pricing page shows US dollars with no dropdown.

When everything here passes, tell Claude: this file goes, and the to-do list moves on to the live setup.
