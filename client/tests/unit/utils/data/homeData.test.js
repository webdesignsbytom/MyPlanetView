// @vitest-environment node
import { describe, expect, it } from 'vitest';
import {
  HOME_NUMBERS,
  homeAudience,
  homeCollect,
  homeCta,
  homeFeatures,
  homeFree,
  homeHero,
  homeHeroTickets,
  homeIntroduction,
  homeKeepsakes,
  homeMembers,
  homePlans,
  homeQuestions,
} from '@/utils/data/homeData';
import { LANDMARKS } from '../../seedLandmarks.js';
import { ONE_SHOTS } from '@/utils/oneShots/oneShotItems';
import { GROUP_TYPES } from '@/utils/map/saveMapSetup';
import { CUSTOM_CM_MAX } from '@/utils/poster/posterSizes';
import { FREE_MAPS, PLANS } from '@/utils/constants/plans';
import { TRIAL_DAYS } from '@/utils/plans/trials';
import { CompanyName, CompanyTagLine } from '@/utils/constants/constants';
import { HOME_SHOT_KEYS } from '@/utils/home/homeShots';
import { POINT_ICONS } from '@/utils/home/homeIcons';

// The home page's words (21 Dec 2026, the user's message: docs/business/SELLING-POINTS.md "The
// home page"). The rows of words beside pictures: the four features and the keepsakes
const rows = [...homeFeatures, homeKeepsakes];

// Every word the page shows, for the copy rules
const allWords = [
  ...Object.values(homeHero),
  ...homeHeroTickets.flatMap((ticket) => [ticket.stub, ticket.line, ticket.small]),
  homeIntroduction.kicker,
  homeIntroduction.title,
  ...homeIntroduction.paragraphs,
  homeAudience.title,
  ...homeAudience.cards.flatMap((card) => [card.title, card.text]),
  ...rows.flatMap((row) => [row.kicker, row.title, ...row.paragraphs, ...row.points.map((point) => point.text), ...row.shots.map((shot) => shot.alt)]),
  homeFeatures.find((row) => row.id === 'plan').guidesLink,
  homeCollect.kicker,
  homeCollect.title,
  ...homeCollect.paragraphs,
  ...homeCollect.shots.flatMap((shot) => [shot.caption, shot.alt]),
  homeCollect.dailyLink,
  ...Object.values(homeFree),
  ...Object.values(homePlans),
  homeMembers.title,
  homeQuestions.title,
  homeQuestions.intro,
  ...homeQuestions.items.flatMap((item) => [item.question, item.answer]),
  homeQuestions.more,
  ...Object.values(homeCta),
];

describe('the home page’s words', () => {
  // The SEO playbook's C8: the site's claims about itself match what it does
  it('counts the landmarks and World Heritage Sites the site has', () => {
    expect(LANDMARKS).toHaveLength(HOME_NUMBERS.landmarks);
    expect(LANDMARKS.filter((landmark) => landmark.isUnesco)).toHaveLength(HOME_NUMBERS.heritageSites);
    expect(homeCollect.paragraphs[0]).toContain('1,366 of them, every World Heritage Site among them');
  });

  it('counts Life’s One Shots list by list', () => {
    const inList = (list) => ONE_SHOTS.filter((shot) => shot.list === list).length;
    expect(inList('WILDLIFE')).toBe(HOME_NUMBERS.wildlife);
    expect(inList('WONDERS')).toBe(HOME_NUMBERS.wonders);
    expect(inList('JOURNEYS')).toBe(HOME_NUMBERS.journeys);
    expect(homeFeatures.find((row) => row.id === 'moments').paragraphs[0]).toContain('129 animals, 50 of nature’s wonders and 58 journeys');
  });

  it('gives the most people a family map takes, and the poster’s biggest size', () => {
    expect(GROUP_TYPES.find((type) => type.value === 'FAMILY').maxTravellers).toBe(HOME_NUMBERS.familyMax);
    expect(homeQuestions.items.find((item) => item.id === 'family').answer).toContain('a family map for up to 20');
    expect(CUSTOM_CM_MAX).toBe(HOME_NUMBERS.posterMaxCm);
    expect(homeKeepsakes.points[0].text).toContain('up to 150 cm');
  });

  // The kinds of map in the introduction (21 Dec 2026, the user's wish)
  it('says who each kind of map is for, and how many maps are free', () => {
    const most = (value) => GROUP_TYPES.find((type) => type.value === value).maxTravellers;
    expect([most('SOLO'), most('COUPLE')]).toEqual([1, 2]);
    expect(FREE_MAPS).toBe(HOME_NUMBERS.freeMaps);
    expect(homeIntroduction.paragraphs[1]).toBe(
      'Make a map just for you, one for the two of you, or a family map for up to 20 people. Each adult has their own login, children don’t need an account, and everyone on the map shares one passport. You can keep three maps free, so your solo adventures and your family holidays each have a map of their own.',
    );
  });

  // Who it's for, after "What it is" (1 Jan 2027, the user's wish: "a little section on the home
  // page saying we do accounts for solo, couples and families")
  it('gives a card for each kind of map, with the most a family map takes', () => {
    const kinds = GROUP_TYPES.map((type) => type.value);
    expect(kinds).toEqual(expect.arrayContaining(['SOLO', 'COUPLE', 'FAMILY']));
    expect(homeAudience.title).toBe('However you travel');
    expect(homeAudience.cards.map((card) => [card.id, card.title])).toEqual([
      ['solo', 'Just you'],
      ['couple', 'The two of you'],
      ['family', 'Your family'],
    ]);
    for (const card of homeAudience.cards) expect(POINT_ICONS[card.icon], card.icon).toBeTruthy();
    expect(homeAudience.cards[1].text).toContain('each with your own login');
    expect(homeAudience.cards[2].text).toBe(
      'Up to 20 people on one map. Each adult has their own login, children don’t need an account, and everyone shares one passport.',
    );
  });

  it('gives the free plan’s photos and the free trial’s days as the plans have them', () => {
    expect(homeQuestions.items.find((item) => item.id === 'free').answer).toContain(`add ${PLANS.FREE.limits.photosPerCountry} photos of each one`);
    expect(homeQuestions.items.find((item) => item.id === 'free').answer).toContain(`try either free for ${TRIAL_DAYS} days`);
    expect(homePlans.intro).toContain(`try either free for ${TRIAL_DAYS} days`);
    for (const plan of Object.values(PLANS)) expect(homePlans.intro).toContain(plan.name);
  });

  // The h1 says what the site is, for search (the user's agreement, 21 Dec 2026)
  it('says what the site is in its h1, and stresses the free map on the hero’s button', () => {
    const h1 = `${homeHero.titleTop} ${homeHero.titleMain} ${homeHero.titleBottom}`;
    expect(h1).toBe('Your travel photo album on your own world map');
    // In one style of capitals, as search engines read it (the screen sets its capitals; the SEO
    // review of 26 Dec 2026, section 5)
    expect(h1).toBe(h1[0] + h1.slice(1).toLowerCase());
    expect(homeHero.cta).toBe('Start Your Free Map');
    expect(homeIntroduction.paragraphs[0]).toContain(CompanyName);
  });

  // 24 Dec 2026, the user's pick from the hero lab: the site's tag line under the h1,
  // and what it does on three tickets, each a claim the page makes again below
  it('gives the tag line, and the three tickets claims the page backs up', () => {
    expect(homeHero.tagline).toBe(CompanyTagLine);
    expect(homeHeroTickets.map((ticket) => ticket.stub)).toEqual(['Sort', 'Share', 'Free']);
    const rest = allWords.filter((words) => !homeHeroTickets.some((ticket) => [ticket.line, ticket.small].includes(words))).join('\n');
    expect(homeFeatures.find((row) => row.id === 'album').points.map((point) => point.text)).toContain('Search by place, landmark or tag');
    expect(rest).toContain('Invite people by email, or send a link');
    expect(rest).toContain('free for as long as you like');
    expect(rest).toContain('No card, nothing to install');
  });

  // The user's wish: "we need to stress that all these images are private. we dont use them in
  // marketing or own them like facebook do"
  it('says the photos stay private and are the person’s own', () => {
    const share = homeFeatures.find((row) => row.id === 'share');
    expect(share.paragraphs[0]).toContain('Your photos stay private until you share them.');
    expect(share.paragraphs[0]).toContain('we never own them, sell them or use them for advertising');
    expect(homeQuestions.items.find((item) => item.id === 'private').answer).toContain('Only you, until you share them.');
  });

  // docs/business/SELLING-POINTS.md "What we never say"
  it('keeps the copy rules: no dashes, never an app, never every photo on the free plan, no rival', () => {
    const words = allWords.join('\n');
    expect(words).not.toMatch(/[–—]/);
    // "app" only to say there's none, or that it opens like one from the home screen
    for (const match of words.matchAll(/\bapps?\b/gi)) {
      const before = words.slice(Math.max(0, match.index - 12), match.index);
      expect(before, `“…${before}${match[0]}”`).toMatch(/(like an |no )$/i);
    }
    expect(words).not.toMatch(/all your photos/i);
    expect(words).not.toMatch(/Polarsteps|Facebook|Instagram|Google Photos/);
    // The site's words push to an account, never "without signing up"
    expect(words).not.toMatch(/without signing up/i);
  });

  it('gives every row its own id, an icon for each point and a picture for each shot', () => {
    const ids = [...rows.map((row) => row.id), homeCollect.id];
    expect(new Set(ids).size).toBe(ids.length);
    for (const row of rows) {
      expect(row.points.length).toBeGreaterThanOrEqual(3);
      for (const point of row.points) expect(POINT_ICONS[point.icon], point.icon).toBeTruthy();
      expect(row.shots).toHaveLength(2);
    }
    for (const shot of [...rows.flatMap((row) => row.shots), ...homeCollect.shots]) {
      expect(HOME_SHOT_KEYS, shot.key).toContain(shot.key);
      expect(shot.alt.length).toBeGreaterThan(10);
    }
    // No picture shown twice on the page (the hero shows the world map, the free banner Thailand's
    // celebration)
    const shown = [...rows.flatMap((row) => row.shots), ...homeCollect.shots].map((shot) => shot.key);
    expect(new Set([...shown, 'world', 'celebrate']).size).toBe(shown.length + 2);
  });

  // 24 Dec 2026, the user's wish: "that section cant have 2 red stamps make 1 green"
  it('never gives a row two stamps of one colour', () => {
    // The postmarks' inks (styles/prints.css postmark-<ink>) and the country stamps' (CountryStamp)
    // by colour: the deep ink is a red
    const colourOf = { red: 'red', deep: 'red', brown: 'brown', blue: 'blue', green: 'green', orange: 'orange', cream: 'cream', yellow: 'yellow' };
    for (const row of rows) {
      const inks = [row.postmark, row.stamp, ...(row.extras || [])].filter(Boolean).map((mark) => mark.ink);
      for (const ink of inks) expect(colourOf[ink], `${row.id} ${ink}`).toBeTruthy();
      expect(new Set(inks.map((ink) => colourOf[ink])).size, row.id).toBe(inks.length);
    }
    expect(homeFeatures.find((row) => row.id === 'album').stamp).toEqual({ code: 'FR', ink: 'green' });
  });

  // 24 Dec 2026, the user's wishes: the share row's postmark yellow with New York's stamp in green;
  // the plans' postmark a city stamp, Marrakesh's in orange, with Havana's in red; the keepsakes'
  // Rome in green and an orange postmark
  it('gives the rows the city stamps and postmarks the user placed', () => {
    const row = (id) => rows.find((item) => item.id === id);
    const marks = (id) => (row(id).extras || []).map((mark) => [mark.city ? mark.city.place : mark.top, mark.ink]);
    expect(row('share').postmark.ink).toBe('yellow');
    expect(marks('share')).toEqual([['NEW YORK', 'green']]);
    expect(row('plan').postmark).toBeUndefined();
    expect(marks('plan')).toEqual([['MARRAKESH', 'orange'], ['LA HABANA', 'deep']]);
    expect(marks('keepsakes')).toEqual([['ROME', 'green'], ['PAR AVION', 'orange']]);
    // Each where the user marked it: a place and a width of its own
    for (const mark of rows.flatMap((item) => item.extras || [])) expect(mark.place).toMatch(/(^| )w-\[[\d.]+%\]/);
    // New York's a quarter bigger than first drawn, Marrakesh's and Havana's twice (the same day)
    expect(row('share').extras[0].place).toContain('w-[32.5%]');
    expect(row('plan').extras.map((mark) => mark.place.match(/w-\[(\d+)%\]/)[1])).toEqual(['44', '48']);
    // and Rome's 75% bigger
    expect(row('keepsakes').extras[0].place).toContain('w-[42%]');
  });

  // 24 Dec 2026, the user's pick: Japan's card in place of France's, and its words say so
  it('shows Japan’s postcard among the keepsakes', () => {
    const postcard = rows.find((row) => row.id === 'keepsakes').shots.find((shot) => shot.key === 'postcard');
    expect(postcard.alt).toMatch(/^A postcard from Japan/);
    expect(postcard.alt).not.toMatch(/France/);
  });

  it('asks five questions, each with its own id', () => {
    expect(homeQuestions.items.map((item) => item.id)).toEqual(['free', 'private', 'install', 'family', 'stop-paying']);
    expect(homeQuestions.items.find((item) => item.id === 'install').answer).toContain('is a website');
  });
});
