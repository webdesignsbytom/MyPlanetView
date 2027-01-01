// Terms and privacy policy for My Planet View. Plain-English drafts written from
// docs/SITE-DESIGN.md: have them checked before launch, and update the version and
// date whenever the wording changes. The payment terms (16 Nov 2026) follow how billing
// works (docs/API.md "Plans and billing", FEATURE-PLAN.md "Upgrades and downgrades") and
// the user's refund choice: in full within 14 days of a first payment, none after.
import {
  CompanyEmailAddress,
  CompanyName,
  LocationCountry,
  OperatorName,
  OwnerName,
  ADDRESS_LINES,
} from '../constants/constants.js';
import { CURRENCIES, CURRENCY_NAMES, FOUNDING_PLACES, PLANS, TRANSFER_GRACE_DAYS, formatPrice, planPrice } from '../constants/plans.js';
import { REFUND_DAYS } from '../plans/billing.js';
import { DEAL_PERCENT_OFF } from '../plans/dealOffers.js';
import { CREATOR_TRIAL_DAYS, FRIEND_TRIAL_DAYS } from '../plans/promoCodes.js';
import { TRIAL_DAYS } from '../plans/trials.js';
import { SHOP_CLAIMS_DAYS } from '../shop/shopRules.js';
import { MAP_BIN_DAYS } from '../map/mapBin.js';
import { DEACTIVATED_DAYS } from '../user/deactivation.js';

const PAID = `${PLANS.REGULAR.name} and ${PLANS.PREMIUM.name}`;

// "£5.99 a month or £47.99 a year": a paid plan's prices in pounds, the founding members' or the usual ones
const pricesOf = (planId, founding) =>
  `${formatPrice(planPrice(planId, 'MONTH', 'GBP', { founding }), 'GBP')} a month or ${formatPrice(planPrice(planId, 'YEAR', 'GBP', { founding }), 'GBP')} a year`;

// "pounds sterling, US dollars, euros, Canadian dollars or Australian dollars"
const CURRENCY_LIST = `${CURRENCIES.slice(0, -1).map((code) => CURRENCY_NAMES[code]).join(', ')} and ${CURRENCY_NAMES[CURRENCIES.at(-1)]}`;

// 1.16.0 (15 Dec 2026): the new prices, and the founding members' price a quarter off for the first 250
// 1.17.0 (17 Dec 2026): special offers emails, only with a yes, and the record of that answer;
// the terms' "Special offers"
// 1.18.0 (19 Dec 2026): offer cards seen are counted as clicks are, by offer, day and place
// 1.19.0 (19 Dec 2026): prices in five currencies, the account's kept once it pays (HISTORY.md job 5);
// the founding members' card among a member's own photos, and its analytics; a free trial's and a
// payment's analytics say monthly or yearly (HISTORY.md job 21)
// 1.20.0 (20 Dec 2026): friends challenges count much more from the map, show the photos people add
// as proof to the others in them, and keep each person's final place (HISTORY.md job 23)
// 1.21.0 (21 Dec 2026): your content is never used in our own marketing, said plainly (the user's
// wish, for the home page's promise; docs/business/SELLING-POINTS.md "Your photos are yours")
// 1.22.0 (25 Dec 2026): First Class videos are kept by Mux, no longer Cloudflare Stream
// 1.23.0 (25 Dec 2026): all 3 free maps are on the account's plan, none on Economy (the user's wish)
// 1.24.0 (26 Dec 2026): one free trial per card, and the scrambled code of the card kept for it (the
// user's wish; docs/API.md "Free trials")
// 1.25.0 (26 Dec 2026): run by a sole trader, trading as the site's own name, who is the data controller
// (the user: not a limited company; Byte Toast Studio is only the developer credit)
// 1.26.0 (26 Dec 2026): the page-speed reports (utils/seo/vitals.js, sent since 14 Nov) named among
// what Google Analytics counts (audit 4, L1; the user's wording)
// 1.27.0 (26 Dec 2026): our own cards among your photos while no partner offer runs, and the
// record of the parts of your map opened, kept in your browser only (utils/plans/houseCards.js)
// 1.28.0 (28 Dec 2026): "Cancel and refund" on the account page gives the first payment back in the
// 14 days, once per account and per card (the card's scrambled code kept for it); a founding place
// refunded goes back; an invite's free month comes once the friend's 14 days are over (docs/API.md "Refunds")
// 1.29.0 (29 Dec 2026): our own cards in every card's place no partner offer fills, a slideshow's
// end too, and on maps shared with you: our plans, deals and what the site can do (utils/plans/houseCards.js)
// 1.30.0 (31 Dec 2026): two-step sign-in, its authenticator app's key and backup codes kept
// encrypted (docs/API.md "Two-step sign-in")
// 1.31.0 (1 Jan 2027): a suspended account's 30 days: signed out, its links closed and its plan not
// renewing; back by signing in, else deleted as when you delete it (docs/API.md "Accounts")
// 1.32.0 (2 Jan 2027): a free trial doesn't stop a gift being used: using one ends the trial
// straight away, so it's never charged for (the user's decision, finding 54; docs/API.md "Gifts")
// The version and date themselves are in legalVersion.js (the sign-up sends the version)
export { LEGAL_VERSION } from './legalVersion';

// What Google Analytics counts, in the privacy policy's words: every event the site sends
// (utils/analytics/siteActions.js ANALYTICS_EVENTS, compared with this list by a test, so a new
// one can't be left out), in the order the sentence names them. Not imported from there: the
// legal page would carry the analytics code with it.
export const ANALYTICS_EVENT_WORDS = [
  { events: ['sign_up'], words: 'creating an account' },
  { events: ['login'], words: 'signing in' },
  { events: ['map_set_up'], words: 'setting up a map (whether it’s for one person, a couple or a family)' },
  { events: ['mark_country'], words: 'marking countries' },
  { events: ['mark_landmark'], words: 'ticking a landmark or confirming one in a photo (never which landmark)' },
  { events: ['mark_capital'], words: 'ticking a capital city (never which one)' },
  { events: ['tick_bucket_list'], words: 'ticking something off your bucket list (how many things are on it and done, never what they are)' },
  { events: ['post_score'], words: 'adding a result to a friends challenge or ticking a thing off its list (what the challenge counts, never the photo or what it shows)' },
  { events: ['upload_photos'], words: 'uploading photos' },
  { events: ['unlock_achievement'], words: 'earning a badge (which badge; for a country’s medal, only bronze, silver or gold, never the country)' },
  { events: ['select_content'], words: 'opening a 3D landmark model’s card (never which one)' },
  { events: ['share'], words: 'sharing a map, a trip or another link (and how: copied, by email, or the app chosen, such as WhatsApp)' },
  { events: ['make_keepsake'], words: 'making a poster, a postcard, a slideshow, a video or a guessing game (which kind, never what’s in it)' },
  { events: ['join_group'], words: 'joining a challenge, a Vs comparison, or a map or trip you were invited to (which kind)' },
  { events: ['add_to_home_screen'], words: 'adding the site to your home screen' },
  { events: ['level_start', 'level_end'], words: 'playing the daily landmark (whether you got it and in how many guesses, never the landmark or your guesses)' },
  { events: ['start_trial'], words: 'starting a free trial (the plan, and whether it then pays monthly or yearly)' },
  {
    events: ['view_promotion', 'select_promotion'],
    words:
      'seeing and choosing what a bigger plan would give when you reach a plan’s limit or ask under an ad (which limit, or that it was the ads, never the place), and seeing and pressing our own cards among photos or at a slideshow’s end, such as the founding members’ price, the shop’s prints or a part of the site to try (which card)',
  },
  { events: ['begin_checkout', 'purchase'], words: 'starting and completing a payment (the plan and whether monthly or yearly, or that it was a print from the print shop, its price and currency)' },
  { events: ['redeem_gift'], words: 'redeeming a gift (the plan)' },
  { events: ['web_vital'], words: 'how quickly each page loads and responds' },
];

// "a, b, and c": the last comma too, as the items have their own "and"s
const listWords = (items) =>
  items.length < 3 ? items.join(' and ') : `${items.slice(0, -1).join(', ')}, and ${items[items.length - 1]}`;

// Terms of use
export const TermsSectionsArray = [
  {
    id: 'terms-overview',
    title: 'Overview',
    group: 'agreements',
    content: [
      `These terms cover your use of ${CompanyName}, a website for keeping a private map of your travels, your travel photos and your trip plans. ${CompanyName} is the trading name of ${OwnerName}, a sole trader in the ${LocationCountry}.`,
      'By creating an account or using the site you agree to these terms and to the privacy policy below.',
    ],
  },
  {
    id: 'eligibility-and-accounts',
    title: 'Accounts',
    group: 'agreements',
    content: [
      'You need to be 13 or older to create an account, including to be added as an editor on someone else’s map. If you are under 18, you need a parent’s or guardian’s permission. Younger children can appear on a family map as travellers, without an account of their own.',
      'Keep your password safe. You are responsible for what happens under your account, including on a login you choose to share with a partner or family member.',
      'If you think someone else is using your account, change your password and tell us straight away.',
    ],
  },
  {
    id: 'your-content',
    title: 'Your photos and content',
    group: 'agreements',
    content: [
      'You keep ownership of everything you upload: photos, captions, trips and notes.',
      `You give us permission to store your content, make the smaller copies needed to show it, and show it to you and to the people you share it with. We use it only to run ${CompanyName}: we never sell it, and never use it for advertising or in our own marketing.`,
      'Only upload photos you have the right to share. Please think before uploading pictures of other people, especially children, to anything you plan to share.',
    ],
  },
  {
    id: 'sharing',
    title: 'Sharing',
    group: 'agreements',
    content: [
      'Everything is private until you share it. You can add people as viewers or editors, or turn on a link that anyone can open without signing in.',
      'Anyone you share with can see, and could save, what you have shared with them. Turning sharing off or resetting a link stops further access, but cannot undo what someone has already saved.',
      'Editors can add, change and remove content on the map or trip you shared with them.',
    ],
  },
  {
    id: 'children-on-maps',
    title: 'Children on a map',
    group: 'agreements',
    content: [
      'Children under 13 cannot have an account. A parent or guardian can list them on a family map as travellers, with just a first name, and add photos for them.',
      'Young people aged 13 to 17 can have an account, and be editors on a family map, with a parent’s or guardian’s permission. If you add someone under 18 as an editor, you confirm that you are their parent or guardian, or that you have that person’s permission.',
      'Editors see everything on the map they edit, including where each photo was taken. Only add a child as an editor on a map you are happy for them to see in full.',
      'Think carefully before turning on link sharing for a map with photos of children: anyone with the link can see them, without signing in.',
      'If we learn that an account belongs to someone under 13, we will close it and delete what it uploaded. A parent or guardian can ask us at any time to remove a child’s account, photos or details.',
    ],
  },
  {
    id: 'acceptable-use',
    title: 'Acceptable use',
    group: 'agreements',
    content: [
      'Do not use the site to store or share anything illegal, abusive, or that infringes someone else’s rights or privacy.',
      'Do not try to access other people’s maps, get round sharing settings or rate limits, or interfere with how the site runs.',
      'We may remove content or suspend an account that breaks these rules.',
      `A suspended account is signed out, its share links stop working and a paid plan on it stops renewing. Signing in within ${DEACTIVATED_DAYS} days brings it back, and the plan renews again if its paid time hasn’t run out; otherwise we delete the account after ${DEACTIVATED_DAYS} days, as if you had deleted it yourself (see “Closing your account”).`,
    ],
  },
  {
    id: 'plans-and-prices',
    title: 'Plans and prices',
    group: 'agreements',
    content: [
      `${PLANS.FREE.name} is free. ${PAID} are paid plans, by the month or by the year, and you can add extra maps to any plan. The prices are on the Pricing page, and the price shown at checkout, including any VAT that applies, is what you pay.`,
      // Prices in each visitor's currency (docs/API.md "Prices in your currency"; HISTORY.md job 5)
      `Our prices are set in ${CURRENCY_LIST}, each its own amount rather than a conversion. We show the one that suits where you are, and you can choose another on the Pricing page. Once you pay for anything, your account keeps that currency for every later payment, as our payment provider allows one currency per customer.`,
      'A map follows its owner’s plan: everyone who edits or views it gets that plan’s limits.',
      'Payments are handled by Stripe. Your card details go straight to them: we never see or store them.',
    ],
  },
  {
    // The founding members' price (docs/API.md "Founding members' price"; job 14, 9 Dec 2026)
    id: 'founding-members',
    title: 'Founding members’ price',
    group: 'agreements',
    content: [
      `The first ${FOUNDING_PLACES} members to pay for ${PAID} get a lower price, the founding members’ price: a quarter off the usual price, in whichever currency they pay. In pounds, that’s ${PLANS.REGULAR.name} for ${pricesOf('REGULAR', true)}, and ${PLANS.PREMIUM.name} for ${pricesOf('PREMIUM', true)}, instead of ${pricesOf('REGULAR', false)} and ${pricesOf('PREMIUM', false)}. The Pricing page shows the prices in your currency and how many places are left.`,
      'You take a place when you start a payment or a free trial while places are left. A payment you don’t finish gives its place back after about an hour, and a free trial you cancel gives it back when the trial ends. A free trial started while places are left ends in the founding members’ price.',
      `You keep the price for as long as your subscription carries on without a break: at every renewal, if you switch between monthly and yearly, and if you move between ${PAID}. Extra maps are at their usual price.`,
      'If your subscription ends, for any reason, the founding members’ price ends with it, and your place isn’t given to anyone else. If you pay for a plan again later, it is at the usual price.',
    ],
  },
  {
    // Special offers for free members (HISTORY.md job 22, 17 Dec 2026)
    id: 'special-offers',
    title: 'Special offers',
    group: 'agreements',
    content: [
      `If you have a free account and said yes to special offers, we may email you an offer from time to time, such as ${DEAL_PERCENT_OFF}% off ${PAID}. The email and your account page say what it is and its last day.`,
      'You take an offer by starting a payment or a free trial before it ends. It isn’t added to the founding members’ price or another offer.',
      `An offer’s discount lasts for as long as that subscription carries on without a break: at every renewal, if you switch between monthly and yearly, and if you move between ${PAID}. Extra maps are at their usual price. If your subscription ends, the discount ends with it.`,
      'You can stop special offers emails at any time, from the link in each one or on your account page.',
    ],
  },
  {
    id: 'renewing-and-cancelling',
    title: 'Renewing and cancelling',
    group: 'agreements',
    content: [
      'A paid plan renews by itself at the end of each month or year, on the card you gave, until you cancel. We remind you by email before a yearly plan renews.',
      `You can cancel at any time with “Manage billing” on your account page. Your plan carries on until the end of the period you have paid for, then your account moves to ${PLANS.FREE.name}. Apart from the ${REFUND_DAYS} days below, we don’t refund part of a period.`,
      'If we change a price, we will tell you at least 30 days before it applies to you, so you can cancel first if you want to.',
      `If a payment fails, Stripe tries again over the following days and we ask you to update your card; your plan keeps working meanwhile. If it still can’t be paid, the plan ends and your account moves to ${PLANS.FREE.name}.`,
    ],
  },
  {
    id: 'refunds',
    title: `${REFUND_DAYS} days to change your mind`,
    group: 'agreements',
    content: [
      `When you first pay for a plan, or for extra maps, you have ${REFUND_DAYS} days to change your mind. Within ${REFUND_DAYS} days of that first payment, press “Cancel and refund” on your account page: we refund it in full straight away, with anything else charged on that plan in those days, even if you have used the plan meanwhile, and your account moves to ${PLANS.FREE.name} at once.`,
      `After a free trial or a promo code’s free months, the ${REFUND_DAYS} days start on the day of your first payment, when the free days end.`,
      `The refund goes back to the card you paid with; your bank may take a few days to show it. It is once per account and once per card. If you had a founding members’ place, it goes back to the others, and its price with it.`,
      `If the button isn’t there, or won’t refund your payment, email ${CompanyEmailAddress} or use the contact page within the ${REFUND_DAYS} days, and we will look at it. Cancelling with “Manage billing” doesn’t refund anything.`,
      'Renewals, and payments after those first days, aren’t refunded. Nothing in these terms takes away your rights under consumer law, for example if the service isn’t as described.',
    ],
  },
  {
    id: 'changing-plans',
    title: 'Changing plan, and what happens to your photos',
    group: 'agreements',
    content: [
      'A change of plan takes effect straight away. Moving up, you pay the difference for the rest of the period; moving down, the difference comes off your next payment.',
      `Nothing is deleted when you move down or a plan ends. Your photos, the originals already kept and your videos all stay. A country already over the new plan’s limit keeps its photos but takes no more; on ${PLANS.FREE.name}, new uploads keep a print-quality copy instead of the original; and videos stay viewable, but no new ones can be added.`,
      'Every account has 3 maps free, all on your plan. Each extra map you pay for puts one more map on your plan. Maps you stop paying for are never deleted either: they carry on as one of your free maps while one is spare, and otherwise stay viewable and shareable but take no new photos until they are paid for again. Your main map always stays on your plan, and you choose which of the others do.',
      `A map someone hands over to you keeps working fully for ${TRANSFER_GRACE_DAYS} days, so you have time to add an extra map for it if you need one.`,
    ],
  },
  {
    id: 'free-memberships-and-promo-codes',
    title: 'Free memberships and promo codes',
    group: 'agreements',
    content: [
      `We sometimes give a plan free for a set time, for example to people who help us spread the word. When it ends, your account moves to ${PLANS.FREE.name} unless you choose to pay. Nothing is charged and nothing is deleted.`,
      `You can try ${PAID} free for ${TRIAL_DAYS} days each, once per plan per account. You give a card at checkout. If you don’t cancel within the ${TRIAL_DAYS} days, the plan carries on as a paid plan: your card is charged the plan’s price when the trial ends, and at each renewal after that. We email you 7 days and again 1 day before the first payment. Cancel with “Manage billing” on your account page: the plan stays until the trial ends, then your account moves to ${PLANS.FREE.name}, nothing is charged and nothing is deleted. Each card has one free trial: one started with a card that has already had a free trial or a promo code’s free months on another account, even one since closed, is cancelled straight away, before anything is charged, and we email you to say so. If you already pay for ${PLANS.REGULAR.name}, trying ${PLANS.PREMIUM.name} moves your plan to ${PLANS.PREMIUM.name} straight away, free for the ${TRIAL_DAYS} days, with what’s left of your ${PLANS.REGULAR.name} payment taken off your first ${PLANS.PREMIUM.name} payment; to stay on ${PLANS.REGULAR.name}, change back before the trial ends.`,
      `A creator’s promo code gives you your first two months of ${PAID} free, once per account and once per card, in place of the ${TRIAL_DAYS}-day trial. You give a card at checkout. If you don’t cancel within the ${CREATOR_TRIAL_DAYS} days, the plan carries on as a paid plan: your card is charged when the free months end, and at each renewal after that. We email you 7 days and again 1 day before the first payment.`,
      `If you create your account from an invite to someone’s ${PAID} map, you can have that plan, or a lower paid one, at half price for your first 3 monthly payments, or the same amount off your first yearly payment, if you choose it within 7 days of creating your account. It is once per account, and not with a promo code: an account gets one introductory offer. After the offer, the plan carries on at its usual price unless you cancel.`,
    ],
  },
  {
    id: 'gifts',
    title: 'Gifts',
    group: 'agreements',
    content: [
      `You can buy a year of ${PAID} as a gift, paid once at the plan’s yearly price. We send you a code, and the gift has its own page; whoever has the code can redeem it, so give it only to the person it’s for. Redeeming it needs an account with a verified email address.`,
      'The year starts the day the gift is redeemed, not the day it’s bought, and the gift doesn’t run out before then. If the person already has a year of the same plan from a gift, the new year starts when that one ends. It can’t be redeemed by an account that already pays for the same plan or a better one, so it stays free for someone else. A free trial doesn’t count: using a gift ends the trial straight away, so you’re never charged for it.',
      `A gift that hasn’t been redeemed can be refunded in full within ${REFUND_DAYS} days of buying it: email ${CompanyEmailAddress}. A refunded gift can’t be redeemed. Once redeemed, it isn’t refunded. A gift can’t be exchanged for cash.`,
      `When the year ends, the account moves to ${PLANS.FREE.name} unless they choose to pay, as with a free membership: nothing is charged and nothing is deleted.`,
    ],
  },
  {
    // The print shop (HISTORY.md job 20, 11 Dec 2026; docs/API.md "The print shop")
    id: 'print-shop',
    title: 'The print shop',
    group: 'agreements',
    content: [
      'The print shop prints your own photos as posters, framed posters, canvases, mugs and postcards. They are made and posted for us by our print partner, Printful, to the address you give, anywhere they deliver. Ordering needs an account with a verified email address.',
      'The price for your order, with its postage and any VAT or tax, is shown before you pay, and that is what you pay. Payments are handled by Stripe, as for plans.',
      `Each one is made to order from your photo, so it can’t be returned or refunded because you’ve changed your mind: the ${REFUND_DAYS} days to change your mind are for plans, not prints. Your rights under consumer law still apply.`,
      `If it arrives damaged or misprinted, or doesn’t arrive, tell us within ${SHOP_CLAIMS_DAYS} days of it being posted, with a photo where you can, and we will reprint it or refund you in full.`,
      'Only order prints of photos that are yours to print: ones you took, or ones you have the right to use. Printful may refuse to print something that breaks the law or someone else’s rights; if it does, we refund you in full.',
      'We tell you when a photo may look soft at a size, and don’t offer the sizes it has too few pixels for. The preview is a guide: colours on paper, canvas and mugs can look a little different from your screen.',
    ],
  },
  {
    id: 'invite-a-friend',
    title: 'Invite a friend',
    group: 'agreements',
    content: [
      `Your account page gives you an invite link with your own code. A friend who creates an account with it gets their first month of ${PAID} free (${FRIEND_TRIAL_DAYS} days, with a card at checkout, charged when the free month ends unless they cancel first). It shows them your first name, so they know who invited them.`,
      `When a friend you invited first pays for a plan, after their free month, you get a free month too, once their ${REFUND_DAYS} days to change their mind are over (none if they took their refund): a month of your plan’s monthly price off your next bill if you pay by card, or otherwise a free month of ${PLANS.REGULAR.name} (or of the paid plan a free membership gives you), which starts when any free month you already have ends. It’s once per friend, up to 12 months in any year, and it can’t be exchanged for cash.`,
      'Invite only people you know, who want to hear from you. Links shared as spam, or accounts made to earn months, are against these terms: we may take back months earned that way and turn the code off.',
    ],
  },
  {
    id: 'changes-to-the-service',
    title: 'Changes to the service',
    group: 'agreements',
    content: [
      'We may add, change or remove features. We will give notice before removing anything you rely on. If a change takes away something your paid plan includes, you can cancel and we will refund the part of the period you hadn’t used.',
    ],
  },
  {
    id: 'travel-offers',
    title: 'Travel offers',
    group: 'agreements',
    content: [
      `${CompanyName} shows travel offers from partners such as hotel, tour and flight booking sites: cards marked “Ad” in photo galleries and at the end of slideshows (not on First Class maps, and never to Business or First Class members), two on each country guide, and the Travel Desk, which opens only when you ask.`,
      'They are affiliate links. If you book through one, the partner may pay us a commission. It costs you nothing extra, and it helps keep Economy free.',
      'A booking is between you and the partner, on their terms. We choose partners with care, but we are not responsible for their prices, availability or service.',
    ],
  },
  {
    id: 'availability',
    title: 'Availability and your own copies',
    group: 'agreements',
    content: [
      'We work to keep the site running and your photos safe, but we cannot promise it will always be available or free of errors.',
      'Keep your own copies of photos that matter to you. You can download your originals at any time.',
    ],
  },
  {
    id: 'ending',
    title: 'Closing your account',
    group: 'agreements',
    content: [
      'You can delete your account at any time from your account page. That deletes your maps, trips and the photos you uploaded.',
      `Deleting your account cancels any subscription straight away, so nothing more is charged. Within ${REFUND_DAYS} days of your first payment you can still ask for your refund; otherwise the rest of the period isn’t refunded.`,
      'If you own a map that other people edit, it is handed to one of those editors first, so their photos are not lost with your account.',
      'We may close an account that seriously or repeatedly breaks these terms, and will tell you why where we can.',
    ],
  },
  {
    id: 'liability',
    title: 'Our responsibility to you',
    group: 'agreements',
    content: [
      'The site is provided as it is. Nothing in these terms limits liability that cannot be limited by law, such as for death or personal injury caused by negligence.',
      'Otherwise, we are not responsible for losses that were not foreseeable, or for losses caused by events outside our reasonable control.',
    ],
  },
  {
    id: 'changes-to-terms',
    title: 'Changes to these terms',
    group: 'agreements',
    content: [
      'We may update these terms. If a change matters, we will tell you by email or on the site before it takes effect.',
    ],
  },
  {
    id: 'governing-law',
    title: 'Governing law',
    group: 'agreements',
    content: [
      'These terms are governed by the law of England and Wales, and disputes are dealt with by its courts. If you live elsewhere in the UK or the EU you keep the protection of your local consumer law.',
    ],
  },
  {
    id: 'contact',
    title: 'Contact',
    group: 'other',
    content: [`Questions about these terms: ${CompanyEmailAddress}, or the contact page.`],
  },
  {
    id: 'imprint',
    title: 'Who runs the site',
    group: 'other',
    content: [ADDRESS_LINES.join(', ')],
  },
];

// Privacy policy
export const PrivacySectionsArray = [
  {
    id: 'privacy-overview',
    title: 'Overview',
    group: 'policies',
    content: [
      `This policy explains what ${CompanyName} stores about you, why, where it is kept and how to control it. The short version: your map is private unless you share it, and we never sell your data.`,
    ],
  },
  {
    id: 'data-controller',
    title: 'Who is responsible',
    group: 'policies',
    content: [
      `The data controller is ${OperatorName}. Contact: ${CompanyEmailAddress}, or by post to ${ADDRESS_LINES.join(', ')}.`,
    ],
  },
  {
    id: 'data-we-collect',
    title: 'What we store',
    group: 'policies',
    content: [
      'Your account: your name, email address and a securely hashed password, and, if you turn on two-step sign-in, the key your authenticator app shares with us and your backup codes, both stored encrypted.',
      'Your maps: the countries you mark, your trips and their stops, and the travellers on each map (names, and optionally a birth country, home, favourite country and date of birth). A date of birth is seen only by the map’s owner and its editors, never through a share link, and is used only to show how much of that person’s life they have spent travelling.',
      'Your photos: the files you upload, their captions, the date each was taken and, where your phone saved it, the place it was taken.',
      'Flights you log: the two airports, the day, the airline and the flight number. A boarding pass’s barcode is read in your own browser and only those details are sent to us, never the pass itself or the name on it.',
      'Your passport’s travellers page: a photo of each traveller, one you upload for the passport or one you choose from your map’s photos, how it is cropped, and a signature drawn with a finger or mouse. A photo you upload for the passport is kept for it alone, never added to your map’s photos, and is deleted when you replace it, take it off, or delete the traveller or the map. Everyone who can open the map’s passport sees them, people with its share link included.',
      'What you bring from Polarsteps: your browser reads the download you choose and sends us only the trips, photos and stories you pick from it.',
      'Games, slideshows and comparisons you make: a “Guess where I was” game or a shared slideshow shows the photos you chose to anyone with its link until you delete it. A player’s name stays on a game’s leaderboard; plays never given a name are deleted after 7 days. In a friends challenge, the others in it see your name, your score from the map you chose (and how much of it has a photo), and the photos you add to it as proof with your few words, never where they were taken, your map or your places; when it finishes, your place in it is kept for your map’s badges, even if the challenge is later deleted. In a Vs comparison, the others in it see your name, the counts from the map you chose and your badges’ names, never your map, photos or places. A map you put on your own website shows what its share link shows.',
      `Your plan, if you pay: which plan and how often you pay, any extra maps, the promo code you signed up with, and the references Stripe gives your customer record and subscription. Your card details go straight to Stripe; we never see or store them. If you start a free trial or a promo code’s free months, we keep a scrambled code made from Stripe’s reference for the card, never the card itself, so each card has one free trial. If you take the refund of your first payment, we keep the same kind of code, so each card has one such refund. Both are kept after you close your account, as they show only that the card has had one.`,
      'Gifts you buy: the plan, who it’s for and your message, if you write them. Anyone with the gift’s code sees those on its page, with your name as who it’s from.',
      `Print shop orders: what you ordered and paid, the name, address and (if you give it) phone number it goes to, yours or someone else’s, a gift note, and the print file made from your photo. Printful receives the address, phone number, gift note and print file to make and post it. The address, note and print file are deleted ${SHOP_CLAIMS_DAYS} days after the order is posted, refunded or cancelled, in case something goes wrong with it; what was ordered and paid stays with the payment records.`,
      'Postcards you send: the place, the picture on the front (a photo of your own is kept for the card, apart from your map), the style, your message and the names you write on it. Anyone with its link sees the card and can download it, until you delete it or your account; a copy someone downloaded stays theirs.',
      'Your invite code, if you ask for one: the friends who create accounts with it and the free months they bring you. Anyone with the code sees your first name. Unless you switch it off in your map’s settings, someone who isn’t signed in and opens a link to one of your maps or trips is invited to make their own, with your first name and a free month from your code, which we make for you then if you have none.',
      'How you found us: when you create an account, the kind of page your visit started on (such as a shared map, a slideshow or a creator’s link) or the name of the site that sent you, such as Google. Never the link itself, its code or the page’s address. We use it only to count which ways of finding us lead to accounts.',
      'Messages you send through the contact form, and feedback you send from the map: your words, any screenshot you add, the page you were on, your browser and the size of your screen. Only our team sees it, and it goes when you delete your account.',
      'Security records: sign-in sessions, the device and IP address they came from, and a log of important actions, used to protect accounts and investigate problems.',
    ],
  },
  {
    id: 'location-data',
    title: 'Location data in your photos',
    group: 'policies',
    content: [
      'Phones usually save the place a photo was taken inside the file. We read it to put the photo in the right country and to suggest landmarks.',
      'We keep it only in your original file and in your map’s records. The thumbnail and screen-sized copies that other people see have it removed.',
      'Only you and the editors of your map can see a photo’s exact location or download the original.',
      'A moment can be pinned to its exact spot on the map. Only you and your map’s editors see the pin, unless you tick “Show the exact spot to everyone the map is shared with” on that pin.',
    ],
  },
  {
    id: 'how-we-use-data',
    title: 'How we use it',
    group: 'policies',
    content: [
      `To run ${CompanyName}: show your map, place and match your photos, and share what you choose with the people you choose.`,
      'To send the emails the service needs: confirming your address, resetting your password and telling you when someone shares something with you.',
      'Now and then, at most once a week, an “On this day” email with one of your own photos from that day in an earlier year. It’s on to start with; switch it off on your account page, or with the link in any of them.',
      'Special offers, such as a discount on a paid plan, a few times a year, only if you say yes: the box when you sign up, or “Special offers” on your account page. We keep when and where you last said yes or no, to show you agreed. Switch them off on your account page at any time.',
      'To keep the site secure and working, to answer you when you contact us, and to fix what you tell us about in your feedback.',
    ],
  },
  {
    id: 'lawful-bases',
    title: 'Our legal reasons',
    group: 'compliance',
    content: [
      'Running the service you signed up for (contract) covers your account, maps, photos and payments.',
      'Keeping records of payments is a legal obligation (tax law).',
      'Our legitimate interest in keeping the site secure covers security records and rate limits.',
      'Your consent covers analytics cookies and special offers emails, and you can withdraw it at any time.',
    ],
  },
  {
    id: 'data-sharing',
    title: 'Who else handles it',
    group: 'policies',
    content: [
      'We use a small number of providers to run the site, each bound to use your data only on our instructions: Cloudflare (photo storage, R2), Mux (First Class videos), Vercel (the server), InMotion Hosting (the website), Stripe (payments), Printful (making and posting print shop orders), our database host and our email provider.',
      `Google Analytics runs only if you accept analytics cookies. Besides the pages viewed (and, when you arrive from a link marked with where it was posted, such as a creator’s link on TikTok, that place), it then counts a few things done on the site, so we can see where people get stuck: ${listWords(ANALYTICS_EVENT_WORDS.map((item) => item.words))}. Never your name, email address, map, photos, places, or any link or code.`,
      'We never sell your data or share it with advertisers. We would only disclose it if the law required us to.',
      'Some providers may process data outside the UK. Where they do, they use approved safeguards such as standard contractual clauses.',
    ],
  },
  {
    id: 'travel-offers-privacy',
    title: 'Travel offers and affiliate links',
    group: 'policies',
    content: [
      'The offer cards marked “Ad” and the Travel Desk are partner offers. If you book through one, we may earn a commission, at no cost to you.',
      'They are our own cards with plain links: no advertiser’s or partner’s scripts, tracking pixels or cookies run on our pages. Nothing about you, your map or your photos is sent to choose them: your browser picks each card from the same list everyone gets, by the country you are looking at or a trip you are planning.',
      'Opening an offer goes through our server, which adds one to a count for that offer, that day and where the card was (a photo gallery, a slideshow, a country guide or the Travel Desk). We record nothing about who clicked: no account, map, share link or time of day.',
      'In the same way, a card that has been on your screen for a second adds one to a count of how often it was seen, for that offer, that day and where it was. Your browser sends only the offer and where it showed: nothing about you, your map or the page, and no cookie.',
      'The partner sees the place and, for a trip you are planning, the dates in the link, so their search starts there, but not the page you came from. What happens on their site is covered by their own privacy policy.',
      'Where no partner offer fills a card’s place among photos or at the end of a slideshow, one of our own shows instead, marked as ours rather than “Ad”. On your own map on the free plan: the shop’s prints, our plans, gifts, games, or a part of your map you haven’t opened yet. On a map someone has shared with you: our plans, deals such as paying yearly or a free trial, and what the site can do. Which parts you have opened is remembered in your browser only and never sent to us.',
    ],
  },
  {
    id: 'storage-and-security',
    title: 'Where your photos are kept',
    group: 'policies',
    content: [
      'Photos are kept in private cloud storage with Cloudflare R2. They are shown through links that expire after a short time, so when you stop sharing with someone, their access to the files ends too.',
      'Connections to the site are encrypted, passwords are stored hashed, and access to our systems is limited to the people who run the site.',
    ],
  },
  {
    id: 'retention',
    title: 'How long we keep it',
    group: 'policies',
    content: [
      'We keep your account and content until you delete them or close your account.',
      `Deleting a photo deletes all its files. Deleting a map puts it in a bin for ${MAP_BIN_DAYS} days, out of sight of everyone it was shared with, so it can be restored; its co-owners are told by email, and one of them can keep it. After the ${MAP_BIN_DAYS} days the map, its trips and its photos are deleted for good.`,
      `Closing your account deletes your maps, trips and uploads, apart from shared maps that are handed to another editor first, and maps you share with a co-owner: those go to them, in the bin for ${MAP_BIN_DAYS} days.`,
      'Contact messages are kept while we deal with them, and security records for as long as they are needed to protect the site.',
      `A print shop order’s address, gift note and print file are deleted ${SHOP_CLAIMS_DAYS} days after it is posted, refunded or cancelled, even if you close your account before then (an order on its way is still delivered). An order never paid for is deleted after 2 days.`,
      'Records of payments (invoices and receipts, kept in our Stripe account, and what was bought from the print shop) are kept for six years, as UK tax law requires, even after you close your account. Your customer record at Stripe (your email and any saved card) is deleted when you close your account.',
      'The scrambled code of a card that started a free trial, or had a first payment refunded, is kept after you close your account, so the card has one free trial and one refund however many accounts it is used on. It shows only that, never the card or who you are.',
    ],
  },
  {
    id: 'your-rights',
    title: 'Your rights',
    group: 'compliance',
    content: [
      'You can download a copy of your data at any time (“Download my data” on your account page), ask us to correct or delete it, object to how we use it, and download your original photos at any time.',
      `Email ${CompanyEmailAddress} to use any of these rights. If you are unhappy with how we handle your data, you can complain to the Information Commissioner’s Office (ico.org.uk).`,
    ],
  },
  {
    id: 'cookies-policy',
    title: 'Cookies',
    group: 'policies',
    content: [
      'An essential cookie keeps you signed in. It is needed for the site to work, so it is not optional.',
      'Analytics cookies (Google Analytics) are set only if you accept them in the cookie banner. Your choice is saved in your browser.',
      'You can change it at any time with “Cookie settings” at the foot of this page. Saying no there deletes the analytics cookies, and nothing more is sent to Google Analytics.',
    ],
  },
  {
    id: 'children',
    title: 'Children',
    group: 'policies',
    content: [
      'Accounts are for people aged 13 and over, and those aged 13 to 17 need a parent’s or guardian’s permission.',
      'A parent can add younger children as travellers on a family map. A first name is all that is needed, and we keep only what the parent enters (a date of birth is optional, and seen only by the map’s owner and editors).',
      'Teenagers’ accounts get the same protections as everyone’s: everything is private until it is shared, the place a photo was taken is shown only to a map’s editors, and nothing is used for advertising or profiling.',
      `A parent or guardian can ask to see, correct or delete a child’s information: email ${CompanyEmailAddress}.`,
    ],
  },
  {
    id: 'changes-to-policy',
    title: 'Changes to this policy',
    group: 'policies',
    content: [
      'We will update this policy when what we do changes, and tell you about important changes before they take effect.',
    ],
  },
  {
    id: 'contact-privacy',
    title: 'Contact',
    group: 'policies',
    content: [`Privacy questions: ${CompanyEmailAddress}.`],
  },
];
