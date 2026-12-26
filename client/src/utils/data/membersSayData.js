// What members say (docs/history/HISTORY.md job 15; the user, 7 Dec 2026: "yes great idea about quotes and
// reviews on the pricing page"; 9 Dec 2026: "when we have reviews we will also post reviews").
// The Pricing page shows them under the plans, and the home page one quote. Until there's one,
// nothing shows: the lists start empty.
//
// Only real words from real members, as they wrote them: never made up, reworded or "tidied".
// tests/unit/utils/data/membersSayData.test.js checks every entry
// (utils/members/membersSay.js `memberWordsProblems`), so a missing field fails the tests.
//
// A quote, sent to us (an email, the beta group, a message), shown only with the person's yes in
// writing to show it here:
//   {
//     words: 'I finally have every trip in one place.',   // up to QUOTE_MAX_CHARS, their words
//     name: 'Sam',                                        // a first name only
//     from: 'Manchester',                                 // a town or a country
//     plan: 'PREMIUM',                                    // 'FREE', 'REGULAR' or 'PREMIUM'
//     agreed: '2027-01-12, by email',                     // the day and the way they said yes (never shown)
//     home: true,                                         // optional: the one on the home page (else the first)
//   }
//
// A review, posted by a member on a review site (Trustpilot, Google…), shown as written there,
// with a link to it:
//   {
//     rating: 5,                                          // their stars, 1 to 5
//     words: 'The passport is my favourite thing.',       // up to REVIEW_MAX_CHARS, as posted
//     name: 'Jo',                                         // the name it's posted under
//     date: '2027-02-03',                                 // the day it was posted
//     site: 'Trustpilot',                                 // where
//     url: 'https://…',                                   // the review itself
//   }
//
// The review site, once there is one, with its rating as it stands (looked up by hand; the page
// says the month it was checked):
//   { name: 'Trustpilot', url: 'https://…', rating: 4.8, count: 120, checked: '2027-03-01' }
//
// Neither is marked up for search: Google gives nothing for reviews of a business on its own
// site, and a rating we picked or copied from elsewhere is a manual-action risk
// (docs/seo/SEO-PLAYBOOK.md M4, 6.4).

export const MEMBER_QUOTES = [];

export const MEMBER_REVIEWS = [];

export const REVIEW_SITE = null;
