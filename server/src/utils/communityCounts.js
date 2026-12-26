// What members have done on the site, said on its public pages (docs/API.md "Community counts";
// docs/history/HISTORY.md job 15, the user: "yes great idea about quotes and reviews on the pricing page"):
// "48,210 countries coloured in on My Planet View", on the home and Pricing pages. Counted by
// the server, kept an hour (services/community.js).
//
// A small number says the site is empty, not that it's lived in, so nothing is shown until the
// count reaches COMMUNITY_COUNT_MIN. The client shows whatever isn't null; mock mode copies
// this rule (client/src/dev/mock/community.js), compared by a test.

export const COMMUNITY_COUNT_MIN = 1000;

// How long a count is kept before it's counted again
export const COMMUNITY_KEPT_MINUTES = 60;

/** A count as the pages may show it: COMMUNITY_COUNT_MIN or more, else null. */
export const shownCount = (count) => (Number.isInteger(count) && count >= COMMUNITY_COUNT_MIN ? count : null);
