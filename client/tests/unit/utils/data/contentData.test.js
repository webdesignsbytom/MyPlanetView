import { describe, expect, it } from 'vitest';
import { helmetData } from '@/utils/data/helmetData';
import * as metaData from '@/utils/data/metaData';
import * as pricing from '@/utils/data/pricingData';
import { ANALYTICS_EVENT_WORDS, LEGAL_VERSION, PrivacySectionsArray, TermsSectionsArray } from '@/utils/data/termsData';
import { ANALYTICS_EVENTS } from '@/utils/analytics/siteActions';
import { faqCta, faqGroups, faqSchemaItems, faqsArray } from '@/utils/data/faqData';
import { aboutCta, aboutFeatures, aboutGroups, aboutPrivacy, aboutStory } from '@/utils/data/aboutData';
import { FooterLinkGroups } from '@/utils/data/footerData';
import { getNavLinkItemsArray } from '@/utils/data/navData';
import { emptyContactFormData } from '@/utils/data/formData';
import { COMMON_COUNTRIES, COUNTRIES } from '@/utils/data/countryData';
import * as icons from '@/utils/data/svgIcons';
import { socialMediaLinks } from '@/utils/data/socialMediaData';
import { CompanyName } from '@/utils/constants/constants';
import { TRIAL_DAYS } from '@/utils/plans/trials';
import * as links from '@/utils/constants/links';
import {
  CURRENCIES,
  DEFAULT_CURRENCY,
  EDITORS_PER_MAP,
  FREE_MAPS,
  INCLUDED_MAPS,
  PLANS,
  PLAN_IDS,
  TRANSFER_GRACE_DAYS,
  extraMapPrice,
  formatPrice,
  planPrice,
} from '@/utils/constants/plans';

// A plan's monthly price as the default currency writes it (the pre-rendered pages' currency)
const usualMonthly = (planId) => formatPrice(planPrice(planId, 'MONTH', DEFAULT_CURRENCY), DEFAULT_CURRENCY);
import * as routes from '@/utils/constants/routes';
import { HAS_CHECKED_COUNTRY_PAGES } from '@/utils/countries/countryPages';
import { MAP_STYLES } from '@/utils/map/mapStyles';
import { REFUND_DAYS, monthsFreeWords } from '@/utils/plans/billing';
import { INVITE_OFFER_DAYS, INVITE_OFFER_MONTHS, INVITE_OFFER_PERCENT_OFF } from '@/utils/plans/inviteOffer';
import { CREATOR_TRIAL_DAYS, FRIEND_TRIAL_DAYS } from '@/utils/plans/promoCodes';
import { MAX_DESCRIPTION, MAX_TITLE, MIN_DESCRIPTION, metaTitle } from '@/utils/seo/metaText';
import getCanonical from '@/utils/seo/getCanonical';

const GB = 1000 ** 3;
const isOwnPage = (route) => !route.includes(':') && !route.includes('#') && route !== '*';
const titleOf = (entry) => entry.title || metaTitle(entry.pageName, CompanyName);
const ROUTE_VALUES = new Set(Object.values(routes).filter((value) => typeof value === 'string'));

describe('helmetData', () => {
  const entries = Object.entries(helmetData);

  it('gives every page a title of 60 characters or fewer', () => {
    for (const [route, entry] of entries) expect(titleOf(entry).length, route).toBeLessThanOrEqual(MAX_TITLE);
  });

  it('gives every indexed page a description of 120 to 156 characters, in whole sentences, each its own', () => {
    const indexed = entries.filter(([route, entry]) => isOwnPage(route) && entry.indexing.startsWith('index'));
    expect(indexed.map(([route]) => route).sort()).toEqual([...routes.PUBLIC_STATIC_ROUTES].sort());
    for (const [route, entry] of indexed) {
      expect(entry.desc.length, route).toBeGreaterThanOrEqual(MIN_DESCRIPTION);
      expect(entry.desc.length, route).toBeLessThanOrEqual(MAX_DESCRIPTION);
      expect(entry.desc, route).toMatch(/[.!?]$/);
      expect(entry.desc, route).not.toMatch(/(\.\.\.|…)$/);
    }
    const descriptions = indexed.map(([, entry]) => entry.desc);
    expect(new Set(descriptions).size).toBe(descriptions.length);
  });

  it('keeps every other description within the limit', () => {
    for (const [route, entry] of entries) if (entry.desc) expect(entry.desc.length, route).toBeLessThanOrEqual(MAX_DESCRIPTION);
  });

  it('never indexes a browser-only page', () => {
    for (const [route, entry] of entries) {
      const clientOnly = routes.CLIENT_ONLY_ROUTE_PREFIXES.some((prefix) => route === prefix || route.startsWith(`${prefix}/`));
      if (clientOnly || route === '*') expect(entry.indexing, route).toMatch(/^noindex/);
      expect(['index,follow', 'noindex,follow', 'noindex,nofollow'], route).toContain(entry.indexing);
    }
  });

  it('is keyed by the route constants, and names every page', () => {
    for (const [route, entry] of entries) {
      expect(ROUTE_VALUES.has(route), route).toBe(true);
      expect(entry.pageName, route).toBeTruthy();
    }
  });

  it('prices the pricing page’s description from the plans, in the default currency', () => {
    const desc = helmetData[routes.PRICING_PAGE_URL].desc;
    expect(desc).toContain(usualMonthly('REGULAR'));
    expect(desc).toContain(usualMonthly('PREMIUM'));
  });
});

describe('metaData', () => {
  const pages = [
    ['about', routes.ABOUT_PAGE_URL, 'AboutPage'],
    ['faq', routes.FAQ_PAGE_URL, 'WebPage'],
    ['contact', routes.CONTACT_PAGE_URL, 'ContactPage'],
    ['pricing', routes.PRICING_PAGE_URL, 'WebPage'],
    ['termsAndPolicies', routes.LEGAL_AGREEMENTS_PAGE_URL, 'WebPage'],
  ];

  it('describes each public page from its helmetData entry, at its canonical address', () => {
    for (const [name, route, type] of pages) {
      const data = metaData[`${name === 'termsAndPolicies' ? name : `${name}Page`}StructuredData`];
      expect(data['@type'], name).toBe(type);
      expect(data.url, name).toBe(getCanonical(route));
      expect(data.description, name).toBe(helmetData[route].desc);
    }
    expect(metaData.homePageStructuredData['@type']).toBe('Organization');
    expect(metaData.websiteStructuredData['@type']).toBe('WebSite');
  });

  it('gives every page the same share image for og and twitter', () => {
    const extras = Object.entries(metaData).filter(([name]) => name.endsWith('AdditionalMeta'));
    expect(extras.length).toBeGreaterThan(10);
    for (const [name, meta] of extras) {
      const [og, twitter] = meta;
      expect(og, name).toMatchObject({ property: 'og:image' });
      expect(twitter, name).toMatchObject({ name: 'twitter:image', content: og.content });
      expect(og.content, name).toMatch(/^https:\/\/myplanetview\.me\//);
    }
  });

  it('marks up nothing on the noindex pages', () => {
    for (const name of ['forgottenPassword', 'resetPassword', 'login', 'register', 'verifyEmail', 'maintenance', 'error']) {
      expect(metaData[`${name}PageStructuredData`], name).toBeNull();
    }
  });
});

describe('pricingData', () => {
  const allText = JSON.stringify(pricing);
  const count = (n) => n.toLocaleString('en-GB');

  it('has a ticket per plan, each with its photos per country from the constants, and nothing marked “soon”', () => {
    expect(pricing.planTickets.map((ticket) => ticket.id)).toEqual([...PLAN_IDS]);
    for (const ticket of pricing.planTickets) {
      expect(ticket.features.map((f) => f.text)).toContain(`${count(PLANS[ticket.id].limits.photosPerCountry)} photos of each country, on each map`);
      // Saved slideshows: 2, 25 and 100 a map (27 Nov 2026; 29 Nov 2026)
      expect(ticket.features.map((f) => f.text)).toContain(`${count(PLANS[ticket.id].limits.photoShows)} saved slideshows of your photos on each map, each with a link to share`);
      expect(ticket.features.some((f) => f.soon)).toBe(false);
    }
  });

  // 29 Nov 2026, the user's wish: "Ad free" at the top of each paid plan's list
  it('opens each paid ticket with “Ad free”, never Economy’s', () => {
    const texts = (id) => pricing.planTickets.find((ticket) => ticket.id === id).features.map((f) => f.text);
    expect(texts('REGULAR')[0]).toBe('Ad free');
    expect(texts('PREMIUM')[0]).toBe('Ad free');
    expect(texts('FREE')).not.toContain('Ad free');
  });

  // Every plan picks its passport's leather (26 Nov 2026): the paid plans sell what stays theirs,
  // the lettering, frame and edges, never a colour (the audit, 26 Nov 2026)
  it('sells the passport’s lettering and frame on the paid plans, never a cover colour', () => {
    const features = (id) => pricing.planTickets.find((ticket) => ticket.id === id).features.map((f) => f.text).join(' ');
    expect(features('REGULAR')).toContain('Silver lettering and a pressed frame');
    expect(features('PREMIUM')).toContain('gold foil frame and gilt page edges');
    expect(allText).not.toMatch(/navy Business Class passport cover|black and gold First Class passport cover/);
    expect(pricing.everyPlanFeatures.map((f) => f.text).join(' ')).toContain('its cover in the colour you choose');
  });

  // The Pricing page's prices, in the currency it's pre-rendered in (docs/API.md "Prices in your currency")
  const usual = (planId, interval, currency = DEFAULT_CURRENCY) => formatPrice(planPrice(planId, interval, currency), currency);
  const extraMap = (planId, interval, currency = DEFAULT_CURRENCY) => formatPrice(extraMapPrice(planId, interval, currency), currency);

  it('takes the extra maps’ prices and the free maps from the constants', () => {
    expect(pricing.extraMaps.prices).toEqual([
      expect.objectContaining({ month: extraMap('REGULAR', 'MONTH'), year: extraMap('REGULAR', 'YEAR') }),
      expect.objectContaining({ month: extraMap('PREMIUM', 'MONTH'), year: extraMap('PREMIUM', 'YEAR') }),
    ]);
    expect(pricing.extraMapsFor('GBP').prices[0].month).toBe(extraMap('REGULAR', 'MONTH', 'GBP'));
    expect(pricing.extraMaps.intro).toContain(`Every account has ${FREE_MAPS} maps free`);
    // All on your plan (25 Dec 2026), none on Economy
    expect(pricing.extraMaps.intro).toContain(`Every account has ${FREE_MAPS} maps free, all on your plan`);
    expect(pricing.extraMaps.intro).not.toContain('Economy');
    expect(INCLUDED_MAPS).toBe(FREE_MAPS);
  });

  it('takes the yearly prices, the storage limits, the editors and the refund days from the constants', () => {
    expect(pricing.gifts.intro).toContain(usual('REGULAR', 'YEAR'));
    expect(pricing.gifts.intro).toContain(usual('PREMIUM', 'YEAR'));
    expect(pricing.giftsFor('EUR').intro).toContain(usual('PREMIUM', 'YEAR', 'EUR'));
    const notes = pricing.pricingNotes.map((note) => note.text).join(' ');
    expect(notes).toContain(`${Math.round(PLANS.REGULAR.limits.storageCapBytes / GB)} GB`);
    expect(notes).toContain(`${Math.round(PLANS.PREMIUM.limits.storageCapBytes / GB)} GB`);
    expect(notes).toContain(`Within ${REFUND_DAYS} days of your first payment, “Cancel and refund” on your account page gives it all back.`);
    expect(allText).toContain(`up to ${EDITORS_PER_MAP} editors on each map`);
  });

  // 15 Dec 2026, the user: a year four months free (£47.99 and £63.99, 3.99 months each); in every
  // currency the note says what the site works out from that currency's prices
  it('tells the truth about yearly plans: about four months free', () => {
    for (const id of ['REGULAR', 'PREMIUM']) {
      const month = planPrice(id, 'MONTH', 'GBP');
      const monthsFree = (month * 12 - planPrice(id, 'YEAR', 'GBP')) / month;
      expect(monthsFree, id).toBeGreaterThan(3.75);
      expect(monthsFree, id).toBeLessThan(4.5);
    }
    for (const currency of CURRENCIES) {
      const yearly = monthsFreeWords({ MONTH: planPrice('REGULAR', 'MONTH', currency), YEAR: planPrice('REGULAR', 'YEAR', currency) });
      const note = pricing.pricingNotesFor(currency).find((n) => n.text.startsWith('Paying yearly'));
      expect(note.text, currency).toBe(
        `Paying yearly gets you ${yearly}: ${usual('REGULAR', 'YEAR', currency)} a year for Business, ${usual('PREMIUM', 'YEAR', currency)} for First Class.`,
      );
    }
    expect(pricing.pricingNotesFor('GBP')[0].text).toBe('Paying yearly gets you about four months free: £47.99 a year for Business, £63.99 for First Class.');
    expect(pricing.pricingNotes).toEqual(pricing.pricingNotesFor(DEFAULT_CURRENCY));
  });

  it('states the invite offer as the offer’s own constants have it', () => {
    const note = pricing.pricingNotes.find((n) => n.text.startsWith('Invited to'));
    expect(note.text).toContain(`within ${INVITE_OFFER_DAYS} days`);
    expect(note.text).toContain(`first ${INVITE_OFFER_MONTHS} months`);
    expect(INVITE_OFFER_PERCENT_OFF).toBe(50);
    expect(note.text).toContain('half price');
  });

  // 19 Dec 2026, the user's design and wish: the plans compared, who each suits and their questions
  // answered, every number from the plans, in the site's words (no dashes)
  it('compares and explains the plans from the constants', () => {
    const row = (id) => pricing.compareRows.find((r) => r.id === id).values;
    expect(pricing.compareRows.every((r) => r.values.length === PLAN_IDS.length)).toBe(true);
    expect(row('photos')).toEqual(PLAN_IDS.map((id) => count(PLANS[id].limits.photosPerCountry)));
    expect(row('slideshows')).toEqual(PLAN_IDS.map((id) => count(PLANS[id].limits.photoShows)));
    expect(row('videos')).toEqual([false, false, `${PLANS.PREMIUM.limits.videosPerCountry} of each country`]);
    expect(row('kept')).toEqual(['Print copies, good up to A4', 'Full-size originals', 'Full-size originals']);
    expect(row('trial')).toEqual(['Always free', `${TRIAL_DAYS} days`, `${TRIAL_DAYS} days`]);
    expect(pricing.choosePlan.items.map((item) => item.id)).toEqual([...PLAN_IDS]);
    const answers = pricing.pricingQuestions.items.map((item) => item.answer).join(' ');
    const byTheMonth = (id) => formatPrice(planPrice(id, 'MONTH', DEFAULT_CURRENCY) * 12, DEFAULT_CURRENCY);
    expect(answers).toContain(`${usual('REGULAR', 'YEAR')} instead of ${byTheMonth('REGULAR')}`);
    expect(answers).toContain(`${usual('PREMIUM', 'YEAR')} instead of ${byTheMonth('PREMIUM')}`);
    expect(answers).toContain(`free for ${TRIAL_DAYS} days`);
    expect(answers).toContain(`within ${REFUND_DAYS} days`);
    expect(answers).toContain(`Every account has ${FREE_MAPS} maps free`);
    const more = planPrice('PREMIUM', 'MONTH', DEFAULT_CURRENCY) - planPrice('REGULAR', 'MONTH', DEFAULT_CURRENCY);
    expect(answers).toContain(`It’s ${formatPrice(more, DEFAULT_CURRENCY)} a month more.`);
    expect(pricing.compareRows).toEqual(pricing.compareRowsFor(DEFAULT_CURRENCY));
    expect(pricing.pricingQuestions).toEqual(pricing.pricingQuestionsFor(DEFAULT_CURRENCY));
    // Every currency's words have its own prices and no other's
    for (const currency of CURRENCIES) {
      const words = JSON.stringify([pricing.compareRowsFor(currency), pricing.pricingQuestionsFor(currency), pricing.extraMapsFor(currency), pricing.giftsFor(currency)]);
      expect(words, currency).toContain(extraMap('REGULAR', 'MONTH', currency));
      expect(words, currency).toContain(usual('PREMIUM', 'YEAR', currency));
    }
    expect(allText).not.toMatch(/[—–]/);
  });

  it('counts the map’s looks as the styles there are', () => {
    const words = ['One', 'Two', 'Three', 'Four', 'Five', 'Six'];
    expect(allText).toContain(`${words[MAP_STYLES.length - 1]} looks for the map`);
  });
});

describe('termsData', () => {
  const sections = [...TermsSectionsArray, ...PrivacySectionsArray];
  const text = (id) => sections.find((section) => section.id === id).content.join(' ');

  it('has its version and the day it changed', () => {
    expect(LEGAL_VERSION.version).toMatch(/^\d+\.\d+\.\d+$/);
    expect(LEGAL_VERSION.version).toBe('1.32.0');
    expect(LEGAL_VERSION.lastUpdated).toMatch(/^\d{4}-\d{2}-\d{2}$/);
    expect(Number.isNaN(Date.parse(LEGAL_VERSION.lastUpdated))).toBe(false);
  });

  // 1.25.0 (26 Dec 2026): a sole trader, trading as the site's own name; Byte Toast Studio is only
  // the developer credit, never who runs the site
  it('names the sole trader who runs the site, as the data controller and in the address', () => {
    expect(text('terms-overview')).toContain('My Planet View is the trading name of Tom Brockington, a sole trader in the United Kingdom.');
    expect(text('imprint')).toBe('Tom Brockington, trading as My Planet View, 70 Monksmead, Tavistock, Devon, PL19 8ER, United Kingdom');
    expect(text('data-controller')).toMatch(/^The data controller is Tom Brockington, trading as My Planet View\. Contact: hello@myplanetview\.me, or by post to Tom Brockington/);
    expect(sections.map((section) => section.content.join(' ')).join(' ')).not.toContain('Byte Toast');
  });

  // 1.22.0 (25 Dec 2026): First Class videos moved from Cloudflare Stream to Mux
  it('names Mux as the videos’ provider, and Cloudflare for photo storage only', () => {
    const sharing = text('data-sharing');
    expect(sharing).toContain('Cloudflare (photo storage, R2), Mux (First Class videos)');
    expect(sharing).not.toContain('Stream');
  });

  // 1.21.0 (21 Dec 2026): the home page promises people's photos are never in our marketing, so the terms say it
  it('says content stays the person’s, and is never sold, advertised with or used in our marketing', () => {
    const content = text('your-content');
    expect(content).toContain('You keep ownership of everything you upload');
    expect(content).toContain('we never sell it, and never use it for advertising or in our own marketing');
  });

  // 1.18.0 (19 Dec 2026): the offer cards seen are counted as the clicks are, nothing about the person
  it('says the offer cards seen are counted, and how little is sent', () => {
    const offers = text('travel-offers-privacy');
    expect(offers).toContain('adds one to a count of how often it was seen, for that offer, that day and where it was');
    expect(offers).toContain('nothing about you, your map or the page, and no cookie');
  });

  // 1.27.0 (26 Dec 2026): our own cards among the photos while no partner offer runs, and the
  // parts opened remembered in the browser only (utils/plans/houseCards.js, triedParts.js)
  // 1.29.0 (29 Dec 2026): in every place no partner offer fills, and on maps shared with you
  it('says what our own cards among the photos show, and that the parts opened stay in the browser', () => {
    const offers = text('travel-offers-privacy');
    expect(offers).toContain('Where no partner offer fills a card’s place among photos or at the end of a slideshow, one of our own shows instead, marked as ours rather than “Ad”');
    expect(offers).toContain('On your own map on the free plan: the shop’s prints, our plans, gifts, games, or a part of your map you haven’t opened yet');
    expect(offers).toContain('On a map someone has shared with you: our plans, deals such as paying yearly or a free trial, and what the site can do');
    expect(offers).toContain('remembered in your browser only and never sent to us');
  });

  // 1.32.0 (2 Jan 2027): a free trial doesn't stop a gift being used (finding 54, the user's decision)
  it('says a free trial doesn’t stop a gift being used, and that using one ends the trial', () => {
    expect(text('gifts')).toContain(
      'It can’t be redeemed by an account that already pays for the same plan or a better one, so it stays free for someone else. A free trial doesn’t count: using a gift ends the trial straight away, so you’re never charged for it.',
    );
  });

  // 1.31.0 (1 Jan 2027): a suspended account's 30 days (docs/API.md "Accounts", deactivated accounts)
  it('says what happens to a suspended account, and how to bring it back', () => {
    expect(text('acceptable-use')).toContain(
      'A suspended account is signed out, its share links stop working and a paid plan on it stops renewing. Signing in within 30 days brings it back, and the plan renews again if its paid time hasn’t run out; otherwise we delete the account after 30 days, as if you had deleted it yourself (see “Closing your account”).',
    );
  });

  // 1.30.0 (31 Dec 2026): two-step sign-in's key and backup codes (docs/API.md "Two-step sign-in")
  it('says what two-step sign-in keeps, and that it is kept encrypted', () => {
    expect(text('data-we-collect')).toContain('if you turn on two-step sign-in, the key your authenticator app shares with us and your backup codes, both stored encrypted');
  });

  // The newer kinds of data (the audit, 26 Nov 2026): flights, the passport's photos and
  // signatures, imports, games, slideshows, comparisons; and what analytics counts
  it('says what the newer features keep, and what analytics counts', () => {
    const stored = text('data-we-collect');
    // 11 Dec 2026: a passport photo uploaded for it alone, and each traveller's home
    expect(stored).toContain('one you upload for the passport or one you choose from your map’s photos');
    expect(stored).toContain('never added to your map’s photos');
    expect(stored).toContain('a birth country, home, favourite country');
    expect(stored).toContain('never the pass itself or the name on it');
    expect(stored).toContain('a signature drawn with a finger or mouse');
    expect(stored).toContain('Polarsteps');
    expect(stored).toContain('plays never given a name are deleted after 7 days');
    expect(stored).toContain('never your map, photos or places');
    // The print shop (11 Dec 2026): what an order keeps, who gets it and for how long
    expect(stored).toContain('Printful receives the address, phone number, gift note and print file to make and post it.');
    expect(stored).toContain('deleted 60 days after the order is posted, refunded or cancelled');
    expect(text('data-sharing')).toContain('Printful (making and posting print shop orders)');
    // Postcards (26 Nov 2026)
    expect(stored).toContain('Postcards you send');
    expect(stored).toContain('a copy someone downloaded stays theirs');
    const others = text('data-sharing');
    // Sharing says how (29 Nov 2026: the share dialog's ways to send), never what was shared
    expect(others).toContain(
      'so we can see where people get stuck: creating an account, signing in, setting up a map (whether it’s for one person, a couple or a family), marking countries,',
    );
    expect(others).toContain('sharing a map, a trip or another link (and how: copied, by email, or the app chosen, such as WhatsApp), ');
    // Job 4 (9 Dec 2026): what people make, join and collect, never which or where
    expect(others).toContain('earning a badge (which badge; for a country’s medal, only bronze, silver or gold, never the country)');
    // Job 8 (10 Dec 2026): a travel video is one kind more
    expect(others).toContain('making a poster, a postcard, a slideshow, a video or a guessing game (which kind, never what’s in it)');
    // The print shop (11 Dec 2026): a print's payment too, never what was printed; the page-speed
    // reports (utils/seo/vitals.js) last, named since 1.26.0 (audit 4, L1, 26 Dec 2026)
    expect(others).toContain('starting and completing a payment (the plan and whether monthly or yearly, or that it was a print from the print shop, its price and currency), redeeming a gift (the plan), and how quickly each page loads and responds.');
    // A free trial says monthly or yearly too (HISTORY.md job 21)
    expect(others).toContain('starting a free trial (the plan, and whether it then pays monthly or yearly)');
    expect(others).toContain('such as a creator’s link on TikTok, that place');
    expect(others).toContain('Never your name, email address, map, photos, places, or any link or code.');
  });

  // Job 4 (9 Dec 2026): every event the site sends is in the policy's words, once, so a new one
  // can't be left out of it
  it('names every analytics event in the privacy policy, once', () => {
    const named = ANALYTICS_EVENT_WORDS.flatMap((item) => item.events);
    expect(new Set(named).size).toBe(named.length);
    expect([...named].sort()).toEqual(Object.values(ANALYTICS_EVENTS).sort());
    for (const item of ANALYTICS_EVENT_WORDS) expect(text('data-sharing')).toContain(item.words);
  });

  // Feedback from the map (25 Nov 2026): what it keeps, and who sees it
  it('says what feedback keeps', () => {
    expect(text('data-we-collect')).toContain('feedback you send from the map: your words, any screenshot you add, the page you were on, your browser and the size of your screen');
  });

  it('gives every section its own id, a title and paragraphs', () => {
    const ids = sections.map((section) => section.id);
    expect(new Set(ids).size).toBe(ids.length);
    for (const section of sections) {
      expect(section.title, section.id).toBeTruthy();
      expect(section.content.length, section.id).toBeGreaterThan(0);
      for (const paragraph of section.content) expect(typeof paragraph === 'string' ? paragraph.trim() : paragraph, section.id).toBeTruthy();
    }
  });

  it('states the plans’ numbers as the constants have them', () => {
    expect(TermsSectionsArray.find((s) => s.id === 'refunds').title).toBe(`${REFUND_DAYS} days to change your mind`);
    // A creator's code (9 Dec 2026): two months, in place of the trial; a friend's invite: a month
    expect(text('free-memberships-and-promo-codes')).toContain(`your first two months of Business and First Class free, once per account and once per card, in place of the ${TRIAL_DAYS}-day trial`);
    // One free trial per card (26 Dec 2026): said where trials are, and the code kept for it
    expect(text('free-memberships-and-promo-codes')).toMatch(/Each card has one free trial: .* is cancelled straight away, before anything is charged, and we email you to say so\./);
    expect(text('retention')).toContain('The scrambled code of a card that started a free trial, or had a first payment refunded, is kept after you close your account');
    // "Cancel and refund" (28 Dec 2026): the button, once per account and card; the invite's month after the friend's 14 days
    expect(text('refunds')).toContain(`Within ${REFUND_DAYS} days of that first payment, press “Cancel and refund” on your account page`);
    expect(text('refunds')).toContain('It is once per account and once per card.');
    expect(text('invite-a-friend')).toContain(`once their ${REFUND_DAYS} days to change their mind are over (none if they took their refund)`);
    expect(text('free-memberships-and-promo-codes')).toContain(`within the ${CREATOR_TRIAL_DAYS} days`);
    expect(text('invite-a-friend')).toContain(`their first month of Business and First Class free (${FRIEND_TRIAL_DAYS} days, with a card at checkout`);
    // Free trials (7 Dec 2026): once per plan, with a card, charged when they end unless cancelled
    expect(text('free-memberships-and-promo-codes')).toContain(`free for ${TRIAL_DAYS} days each, once per plan per account. You give a card at checkout.`);
    expect(text('free-memberships-and-promo-codes')).toContain('charged the plan’s price when the trial ends');
    expect(text('free-memberships-and-promo-codes')).toContain('We email you 7 days and again 1 day before the first payment.');
    expect(text('free-memberships-and-promo-codes')).not.toMatch(/no card/);
    expect(text('refunds')).toContain('After a free trial or a promo code’s free months');
    expect(text('free-memberships-and-promo-codes')).toContain(`your first ${INVITE_OFFER_MONTHS} monthly payments`);
    expect(text('free-memberships-and-promo-codes')).toContain(`within ${INVITE_OFFER_DAYS} days of creating your account`);
    expect(text('changing-plans')).toContain(`Every account has ${FREE_MAPS} maps free, all on your plan.`);
    expect(text('changing-plans')).not.toContain('two more on Economy');
    expect(text('changing-plans')).toContain(`for ${TRANSFER_GRACE_DAYS} days`);
  });

  // Prices in each visitor's currency (job 5, 19 Dec 2026): which, and that a paying account keeps its own
  it('says the prices are set in five currencies, and the one paid in stays', () => {
    const prices = text('plans-and-prices');
    expect(prices).toContain('Our prices are set in pounds sterling, US dollars, euros, Canadian dollars and Australian dollars');
    expect(prices).toContain('you can choose another on the Pricing page');
    expect(prices).toContain('Once you pay for anything, your account keeps that currency for every later payment');
  });

  // The founding members' price (job 14, 9 Dec 2026): what it is, who gets it, when it's lost
  it('says what the founding members’ price is, who gets it and when it’s lost', () => {
    const founding = text('founding-members');
    expect(founding).toContain(
      'The first 250 members to pay for Business and First Class get a lower price, the founding members’ price: a quarter off the usual price, in whichever currency they pay. In pounds, that’s Business for £4.49 a month or £35.99 a year, and First Class for £5.99 a month or £47.99 a year, instead of £5.99 a month or £47.99 a year and £7.99 a month or £63.99 a year.',
    );
    expect(founding).toContain('A free trial started while places are left ends in the founding members’ price.');
    expect(founding).toContain('a free trial you cancel gives it back when the trial ends');
    expect(founding).toContain('You keep the price for as long as your subscription carries on without a break');
    expect(founding).toContain('If your subscription ends, for any reason, the founding members’ price ends with it');
    expect(founding).toContain('If you pay for a plan again later, it is at the usual price.');
    // Just after the plans and their prices
    const ids = TermsSectionsArray.map((section) => section.id);
    expect(ids.indexOf('founding-members')).toBe(ids.indexOf('plans-and-prices') + 1);
  });
});

describe('the page copy', () => {
  it('has the FAQ’s questions once each, and its markup from the same questions', () => {
    const questions = faqsArray.map((faq) => faq.question);
    expect(new Set(questions).size).toBe(questions.length);
    expect(faqSchemaItems).toEqual(faqsArray.map(({ question, answer }) => ({ q: question, a: answer })));
    const cost = faqsArray.find((faq) => faq.question.endsWith('cost?')).answer;
    expect(cost).toContain(`${FREE_MAPS} maps, ${PLANS.FREE.limits.photosPerCountry} photos of each country`);
    expect(cost).toContain(`${usualMonthly('REGULAR')} a month`);
    expect(cost).toContain(usualMonthly('PREMIUM'));
    expect(cost).toContain('pounds, euros, Canadian and Australian dollars');
  });

  it('groups the FAQ under titles, every group and question with its own `faq-` id', () => {
    expect(faqsArray).toEqual(faqGroups.flatMap((group) => group.faqs));
    const ids = [...faqGroups.map((group) => group.id), ...faqsArray.map((faq) => faq.id)];
    expect(new Set(ids).size).toBe(ids.length);
    // An ad blocker's page rules can hide an element by the start of its id: never `ad`, `ads`, `banner`…
    for (const id of ids) expect(id).toMatch(/^faq-[a-z]+(-[a-z]+)*$/);
    for (const group of faqGroups) {
      expect(group.title).toBeTruthy();
      expect(group.faqs.length).toBeGreaterThan(0);
    }
  });

  it('puts the FAQ’s links beside its answers, to the site’s own pages', () => {
    const withLinks = faqsArray.filter((faq) => faq.links);
    expect(withLinks.map((faq) => faq.id)).toEqual(['faq-polarsteps', 'faq-friends-challenges', 'faq-cost', 'faq-gifts', 'faq-download', 'faq-delete-account']);
    for (const { links: faqLinks } of withLinks) {
      for (const link of faqLinks) {
        expect(ROUTE_VALUES.has(link.to)).toBe(true);
        expect(link.label).toBeTruthy();
      }
    }
    // The markup has the answers' words alone
    for (const item of faqSchemaItems) expect(Object.keys(item)).toEqual(['q', 'a']);
  });

  // 13 Dec 2026, the user's wish: the map's keyboard shortcuts, with their table, under "Your map"
  it('answers the keyboard shortcuts question under “Your map”, its table under the answer, naming its keys', () => {
    const yourMap = faqGroups.find((group) => group.id === 'faq-your-map');
    const faq = yourMap.faqs.find((one) => one.id === 'faq-keyboard-shortcuts');
    expect(faq.question).toBe('Are there keyboard shortcuts?');
    expect(faqsArray.filter((one) => one.shortcuts).map((one) => one.id)).toEqual(['faq-keyboard-shortcuts']);
    for (const key of ['G opens your photo album', '/ takes you to a country', '? shows this list', 'under Help']) expect(faq.answer).toContain(key);
    expect(faqSchemaItems.find((item) => item.q === faq.question).a).toBe(faq.answer);
  });

  it('answers the newer questions with the plans’ own names and numbers', () => {
    const answer = (id) => faqsArray.find((faq) => faq.id === id).answer;
    expect(answer('faq-stop-paying')).toMatch(/^Nothing is deleted\./);
    expect(answer('faq-stop-paying')).toContain(`Your ${FREE_MAPS} free maps carry on`);
    expect(answer('faq-gifts')).toContain(`a year of ${PLANS.REGULAR.name} or ${PLANS.PREMIUM.name}`);
    expect(answer('faq-app')).toContain('Add to Home Screen');
    expect(answer('faq-download')).toContain('“Your data”');
    expect(faqCta.text).toContain(`${FREE_MAPS} maps and ${PLANS.FREE.limits.photosPerCountry} photos of each country`);
    expect(faqCta.signedInText).toContain(PLANS.PREMIUM.name);
  });

  // The About page's own checks are tests/unit/utils/data/aboutData.test.js
  it('gives the about sections their ids and words', () => {
    expect(aboutFeatures.intro).toBeTruthy();
    for (const list of [aboutFeatures.items, aboutGroups.items]) {
      const ids = list.map((item) => item.id);
      expect(new Set(ids).size).toBe(ids.length);
      for (const item of list) expect(item.title).toBeTruthy();
    }
    expect(aboutGroups.items.map((g) => g.id)).toEqual(['solo', 'couple', 'family']);
    expect(aboutPrivacy.points.length).toBeGreaterThan(3);
    expect(aboutCta.title).toBe('Start your map');
    expect(aboutStory.paragraphs[0]).toContain(CompanyName);
  });

  // 23 Nov 2026, the user's wish: say loudly that a shared map needs no app and no account
  it('says a share link needs no app and no account, wherever sharing is explained', () => {
    const share = aboutFeatures.items.find((item) => item.id === 'share');
    expect(share.text).toContain('no app to download and no account to make');
    expect(aboutPrivacy.points.some((point) => point.includes('with no app and no account'))).toBe(true);
    const faq = faqsArray.find((f) => f.question === 'Do people need an account to see something I have shared?');
    expect(faq.answer).toMatch(/^Not if you send them the link\./);
    expect(faq.answer).toContain('no app to download, no account and no signing in');
    // People added by email do sign in (an invite becomes a membership): the answer says so
    expect(faq.answer).toContain('People you add by email sign in with their own account');
  });

  it('starts the contact form empty, with the server’s fields', () => {
    expect(emptyContactFormData).toEqual({ name: '', email: '', message: '' });
  });
});

describe('footerData', () => {
  it('links only to real routes, and offers the cookie choice again', () => {
    const all = FooterLinkGroups.flatMap((group) => [...group.links, ...(group.signedInLinks || [])]);
    for (const link of all) {
      if (link.action) expect(link.action).toBe('cookie-settings');
      else expect(ROUTE_VALUES.has(link.route), link.route).toBe(true);
    }
    expect(all.filter((link) => link.action)).toEqual([{ name: 'Cookie settings', action: 'cookie-settings' }]);
  });

  it('links the country guides once one is checked', () => {
    const explore = FooterLinkGroups.find((group) => group.id === 'footer-explore').links.map((link) => link.route);
    expect(explore.includes(routes.TRAVEL_PAGE_URL)).toBe(HAS_CHECKED_COUNTRY_PAGES);
  });
});

describe('navData', () => {
  const paths = (items) => items.map((item) => item.path ?? item.label);

  it('offers a signed-out visitor the pages, then log in and sign up', () => {
    const items = getNavLinkItemsArray(null);
    expect(paths(items)).toEqual([
      '/',
      '/about',
      ...(HAS_CHECKED_COUNTRY_PAGES ? ['/travel'] : []),
      '/faq',
      '/pricing',
      '/contact',
      '/login',
      '/sign-up',
    ]);
  });

  it('puts Home first, then a signed-in person’s map, and their account last, with no admin menu', () => {
    const items = getNavLinkItemsArray({ role: 'USER' });
    // The bucket list's navy copy went on 17 Dec 2026, when it became dark mode
    // About straight after My map (20 Dec 2026, the user's wish)
    expect(paths(items).slice(0, 5)).toEqual(['/', '/map', '/about', '/bucket-list', '/challenges']);
    expect(paths(items)).not.toContain('/bucket-list-navy');
    expect(items.find((item) => item.path === '/bucket-list').label).toBe('Bucket List');
    expect(paths(items).at(-1)).toBe('/account');
    expect(paths(items)).not.toContain('Admin');
  });

  // 3 Dec 2026, the user's wish: "when logged in i dont need to see the pricing page in the nav
  // bar make it passport"
  it('gives a signed-in person their passport where Pricing is for a visitor', () => {
    const signedOut = getNavLinkItemsArray(null);
    const signedIn = getNavLinkItemsArray({ role: 'USER' });
    const after = (items, path) => paths(items)[paths(items).indexOf(path) + 1];
    expect(paths(signedIn)).not.toContain('/pricing');
    expect(signedIn.find((item) => item.path === '/passport').label).toBe('Passport');
    expect(after(signedIn, '/faq')).toBe('/passport');
    // Then the scrapbook (24 Dec 2026, the user's wish), never for a visitor
    expect(after(signedIn, '/passport')).toBe('/scrapbook');
    expect(signedIn.find((item) => item.path === '/scrapbook').label).toBe('Scrapbook');
    expect(paths(signedOut)).not.toContain('/scrapbook');
    expect(after(signedOut, '/faq')).toBe('/pricing');
    expect(paths(signedOut)).not.toContain('/passport');
  });

  it('gives an admin the admin pages, and only a developer the audit log', () => {
    const adminMenu = (role) => getNavLinkItemsArray({ role }).find((item) => item.label === 'Admin').subpages.map((page) => page.path);
    expect(adminMenu('ADMIN')).toEqual(['/admin', '/admin/contact-forms', '/admin/users', '/admin/promo-codes', '/admin/offers', '/admin/offer-results', '/admin/feedback']);
    expect(adminMenu('DEVELOPER')).toEqual([...adminMenu('ADMIN'), '/admin/events']);
  });
});

describe('countryData', () => {
  it('lists each country once, A to Z, the most chosen ones in their own group', () => {
    expect(new Set(COUNTRIES).size).toBe(COUNTRIES.length);
    const sorted = [...COUNTRIES].sort((a, b) => a.localeCompare(b, 'en'));
    expect(COUNTRIES).toEqual(sorted);
    for (const name of COMMON_COUNTRIES) expect(COUNTRIES).not.toContain(name);
    expect(COMMON_COUNTRIES).toEqual(['United Kingdom', 'United States']);
  });
});

describe('svgIcons and socialMediaData', () => {
  it('draws each icon from a viewBox and its paths, fixed', () => {
    const all = Object.entries(icons);
    // Every page's six, the FAQ page's ten (17 Dec 2026), the site bar's menu's twelve (19 Dec 2026)
    // and its button's burger and cross (20 Dec 2026), the postmarks' ship and train (20 Dec 2026),
    // the home page's eleven for its features' points and the founders' price tag (21 Dec 2026),
    // and the site bar menu's open book for the scrapbook (25 Dec 2026)
    expect(all.length).toBe(45);
    for (const [name, icon] of all) {
      expect(icon.viewBox, name).toMatch(/^0 0 \d+ \d+$/);
      expect(icon.paths.length, name).toBeGreaterThan(0);
      for (const d of icon.paths) expect(d, name).toMatch(/^M[\d.]/);
      expect(Object.isFrozen(icon), name).toBe(true);
    }
  });

  it('shows only the social links that have an address (none yet)', () => {
    const anySet = [links.FACEBOOK_URL, links.INSTAGRAM_URL, links.TIKTOK_URL, links.X_URL, links.GOOGLE_BUSINESS_URL].some(Boolean);
    expect(socialMediaLinks.length > 0).toBe(anySet);
    for (const link of socialMediaLinks) expect(link.url).toMatch(/^https:\/\//);
  });
});
