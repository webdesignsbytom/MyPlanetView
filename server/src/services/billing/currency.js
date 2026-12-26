// Which currency an account sees prices in and pays in (docs/API.md "Prices in your currency";
// HISTORY.md job 5, 19 Dec 2026): the one it's billed in once it has paid (fixed for good: Stripe
// won't change a customer's currency), else the one it asks for (the picker's choice, or what the
// page showed it), else the one its profile keeps, else the browser's guess, else US dollars
// (utils/constants/plans.js chooseCurrency).
import { chooseCurrency, currencyOf } from '../../utils/constants/plans.js';
import { findSubscription } from '../../domain/billing.js';
import { findProfileCurrency } from '../../domain/profiles.js';

/**
 * What a request asks for: `currency` (the picker's choice, or the currency the page showed) and
 * `guess` (the browser's, from its time zone), from the body or the query; each null when it
 * isn't one of ours.
 */
export const currencyAsked = (req) => ({
  asked: currencyOf(req.body?.currency ?? req.query?.currency),
  guess: currencyOf(req.body?.currencyGuess ?? req.query?.guess),
});

/**
 * The account's currency for this request: `{ currency, fixed, saved }` (`fixed`: it's billed in
 * it, so no other may be chosen; `saved`: its profile's, upper case, or null). `subscription` is
 * the row when the caller has it already.
 */
export async function accountCurrency(userId, { asked = null, guess = null, subscription } = {}) {
  const sub = subscription === undefined ? await findSubscription(userId) : subscription;
  const billed = currencyOf(sub?.currency);
  const saved = currencyOf(await findProfileCurrency(userId));
  return { currency: chooseCurrency({ billed, asked, saved, guess }), fixed: Boolean(billed), saved };
}
