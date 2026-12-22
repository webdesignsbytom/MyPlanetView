// Each plan's fare class, as an airline's ticket writes it: Y economy, J business, F first (for
// the look; no plan is recommended over another, the user's word, 19 Dec 2026). The Pricing page's
// plans' tickets, "Which plan is right for you?", members' quotes (on the home page too) and the
// home page's plans print it. A file of its own, so the home page (eager) needn't load the
// Pricing page's words for it. Pure.
export const FARE_CLASSES = Object.freeze({ FREE: 'Y', REGULAR: 'J', PREMIUM: 'F' });
