// What goes on a share card (drawShareCard.js): a map's, from what the map page already has.
import { countsAsVisited } from '@/utils/map/visitStatus';
import { COLLECTION_TIER_LABELS, collectionPlaces, parseCollectionKey } from '@/utils/achievements/collections';
import { badgeWords } from '@/utils/achievements/badges';
import { badgeIcon } from '@/utils/achievements/badgeIcons';
import { goalName, regionCountryCodes, regionName } from '@/utils/achievements/goals';
import { ONE_SHOT_LIST_NOUNS, oneShotProgress } from '@/utils/oneShots/oneShotWords';
import { countryName } from '@/utils/map/countries';
import { formatDay, daysBetween, daysSpanned, formatDayRange, formatMonth } from '@/utils/functions/dates';
import { iconShape } from './iconShape';
import { medalsWords, placeWords } from '@/utils/vs/vsWords';
import { bucketShareText } from '@/utils/bucketList/bucketWords';
import { challengeName, countWords, measureLabel } from '@/utils/challenges/challengeWords';
import { usesUsDates } from '@/utils/functions/usDates';
import { pluralWord } from '@/utils/functions/plural';

// ---- What a card's ticket designs (ticketCards.js; 22 Dec 2026, the user's wish: the design lab's
// tickets "put in") draw besides its words: each card's `kind`, and in `ticket` what the designs
// show over or beside the card's own words (the corner's words, the lines under the picture, a
// trip's stops, a year's trips and months). Apart, so the card's own words stay as they were.
const dayOf = (value) => (value ? String(value).slice(0, 10) : null);

/** A month of the year, 0 for January, from "YYYY-MM-DD…" (null without a day). */
export const monthOf = (value) => (dayOf(value) ? Number(dayOf(value).slice(5, 7)) - 1 : null);

/**
 * A trip's days as words: "12 – 20 April 2025", "28 April – 3 May 2025", "28 Dec 2025 – 3 Jan 2026",
 * one day, or ''; for Americans the days as numbers, "04/12/2025 – 04/20/2025".
 */
export function tripDates(startDate, endDate, { us = usesUsDates() } = {}) {
  const start = dayOf(startDate);
  const end = dayOf(endDate);
  if (us) return formatDayRange(start, end, { us });
  if (!start || !end || start === end) return formatDay(start || end, { month: 'long', us });
  if (start.slice(0, 7) === end.slice(0, 7)) return `${Number(start.slice(8))} – ${formatDay(end, { month: 'long', us })}`;
  if (start.slice(0, 4) === end.slice(0, 4)) return `${formatDay(start, { month: 'long', year: false, us })} – ${formatDay(end, { month: 'long', us })}`;
  return `${formatDay(start, { us })} – ${formatDay(end, { us })}`;
}

/**
 * A trip's stops as its route card lists them: one row per country in the order reached (stops in
 * a row in one country are one), each `{ code, name, date, day, nights, isNew }`: the day it was
 * reached ("12 APR"; '' undated), the trip's day it was (1 its first; null undated), the nights
 * there (to the next country's first day, else the trip's end; null unknown) and whether it was
 * first visited on the trip (`firstVisits`, code -> "YYYY-MM-DD").
 */
export function tripStopRows(trip, firstVisits = new Map()) {
  const start = dayOf(trip.startDate);
  const end = dayOf(trip.endDate);
  const rows = [];
  for (const stop of [...(trip.stops || [])].sort((a, b) => (a.position ?? 0) - (b.position ?? 0))) {
    const last = rows.at(-1);
    if (last && last.code === stop.countryCode) continue;
    rows.push({ code: stop.countryCode, reached: dayOf(stop.arriveOn) });
  }
  return rows.map((row, i) => {
    const next = rows.slice(i + 1).find((later) => later.reached)?.reached ?? end;
    const first = firstVisits.get(row.code);
    return {
      code: row.code,
      name: countryName(row.code),
      date: formatDay(row.reached, { year: false }).toUpperCase(),
      day: row.reached && start ? daysBetween(start, row.reached) + 1 : null,
      nights: row.reached && next && next >= row.reached ? daysBetween(row.reached, next) : null,
      isNew: Boolean(first && start && end && first >= start && first <= end),
    };
  });
}

// Each place's first visit on the map, "YYYY-MM-DD"
const firstVisitsOf = (map) => new Map((map?.visits || []).filter((visit) => visit.firstVisitedOn).map((visit) => [visit.countryCode, dayOf(visit.firstVisitedOn)]));

/** Up to three big numbers: countries, continents, then landmarks stamped (or photos, or trips). */
export function mapCardStats(stats) {
  if (!stats) return [];
  const out = [
    { value: stats.countries ?? 0, label: pluralWord(stats.countries, 'country', 'countries') },
    { value: stats.continents ?? 0, label: pluralWord(stats.continents, 'continent', 'continents') },
  ];
  if (stats.landmarks) out.push({ value: stats.landmarks, label: pluralWord(stats.landmarks, 'landmark', 'landmarks') });
  else if (stats.photos) out.push({ value: stats.photos, label: pluralWord(stats.photos, 'photo', 'photos') });
  else if (stats.trips) out.push({ value: stats.trips, label: pluralWord(stats.trips, 'trip', 'trips') });
  return out;
}

/**
 * The card of a whole map: the places visited or lived in, coloured in (in `design`'s colours:
 * the design the map is shown in, or null). `whose` (utils/map/mapOwnerWords.js mapWhose): a
 * visitor's card is the owner's, "Riley’s travel map" (2 Jan 2027, the browser test run's finding
 * 38), or "Travel map" when the map has no owner's name; null, the map's own people's, "My travel map".
 */
export function mapCardOptions(map, design = null, { whose = null } = {}) {
  const kicker = whose ? `${whose}’s travel map` : whose === '' ? 'Travel map' : 'My travel map';
  return {
    kind: 'map',
    kicker,
    title: map.name,
    highlight: (map.visits || []).filter((visit) => countsAsVisited(visit.status)).map((visit) => visit.countryCode),
    stats: mapCardStats(map.stats),
    splitUk: Boolean(map.splitUk),
    colours: design?.countries ?? null,
    fileName: 'my-planet-view-map.png',
    shareText: `${kicker}: ${map.stats?.countries ?? 0} ${pluralWord(map.stats?.countries, 'country', 'countries')} so far.`,
  };
}

/** Days from a trip's first to its last ("YYYY-MM-DD"), both counted, or null without both. */
export function tripDayCount(startDate, endDate) {
  if (!startDate || !endDate) return null;
  const days = daysSpanned(startDate, endDate);
  return days >= 1 ? days : null;
}

/**
 * The card of one trip (the "Welcome home" tag, 23 Nov 2026, utils/trips/tripHome.js): its
 * countries coloured in (the map's own trips list carries them), its title, and how many
 * countries, days and photos. `map` gives the UK's split, `design` the shown design's colours.
 */
export function tripCardOptions(trip, map, design = null) {
  const codes = trip.countryCodes || [];
  const days = tripDayCount(trip.startDate, trip.endDate);
  const stats = [];
  if (codes.length) stats.push({ value: codes.length, label: pluralWord(codes.length, 'country', 'countries') });
  if (days) stats.push({ value: days, label: pluralWord(days, 'day', 'days') });
  if (trip.photoCount) stats.push({ value: trip.photoCount, label: pluralWord(trip.photoCount, 'photo', 'photos') });
  const counted = [
    codes.length > 1 ? `${codes.length} countries` : '',
    days ? `${days} ${pluralWord(days, 'day', 'days')}` : '',
  ].filter(Boolean);
  const stops = tripStopRows(trip, firstVisitsOf(map));
  return {
    kind: 'trip',
    kicker: 'My trip',
    title: trip.title,
    highlight: codes,
    stats,
    ticket: {
      tagline: tripDates(trip.startDate, trip.endDate),
      started: formatMonth(dayOf(trip.startDate), { month: 'short' }),
      days,
      stops: stops.length ? stops : codes.map((code) => ({ code, name: countryName(code), date: '', day: null, nights: null, isNew: false })),
    },
    splitUk: Boolean(map?.splitUk),
    colours: design?.countries ?? null,
    // Close up (24 Nov 2026, the user's wish): a one-country trip on that country's own map
    // with its regions, neighbours on the world cropped round them (drawShareCard's `mapView`)
    mapView: 'fit',
    fileName: 'my-planet-view-trip.png',
    shareText: counted.length ? `Just back from ${trip.title}: ${counted.join(' in ')}.` : `Just back from ${trip.title}.`,
    dialogTitle: 'Share a picture of your trip',
    dialogIntro: 'Your trip’s countries and counts for Instagram, WhatsApp or anywhere. Never your photos.',
  };
}

/**
 * The card of a country collection's medal (24 Nov 2026, the user's wish: "gives us more
 * chances to have them share it"): the medal drawn big where a map card's map goes (a small
 * country is lost on a world map), the place's name, and how many of its landmarks are
 * stamped. `collection` is a collectionPlaces entry (utils/achievements/collections.js).
 */
export function collectionCardOptions(collection, { person = null } = {}) {
  const medal = COLLECTION_TIER_LABELS[collection.best] || '';
  return {
    kind: 'medal',
    ticket: { corner: `${collection.have} OF ${collection.total}`, person },
    kicker: `${medal} medal`,
    title: collection.name,
    medal: collection.best,
    highlight: [],
    stats: [
      { value: collection.have, label: `${pluralWord(collection.have, 'landmark', 'landmarks')} stamped` },
      { value: collection.total, label: `${pluralWord(collection.total, 'landmark', 'landmarks')} in ${collection.name}` },
    ],
    fileName: `my-planet-view-${collection.place.toLowerCase()}-${collection.best}.png`,
    shareText:
      collection.best !== 'gold'
        ? `${medal} for ${collection.name}: ${collection.have} of its ${collection.total} landmarks stamped in my travel passport.`
        : collection.total === 1
          ? `Gold for ${collection.name}: its landmark, stamped in my travel passport.`
          : `Every one of ${collection.name}’s ${collection.total} landmarks, stamped in my travel passport.`,
    dialogTitle: 'Share your medal',
    dialogIntro: 'Share your travel medal on Instagram, WhatsApp or anywhere.',
  };
}

// A One Shot's list counted on its card: what's ticked of it, and how many it has
const ONE_SHOT_DONE_WORDS = Object.freeze({
  WILDLIFE: ['animal seen', 'animals seen'],
  WONDERS: ['wonder seen', 'wonders seen'],
  JOURNEYS: ['journey done', 'journeys done'],
});
const ONE_SHOT_SAID = Object.freeze({ WILDLIFE: 'Seen it', WONDERS: 'Seen it', JOURNEYS: 'Done it' });

/**
 * The card of one of Life's One Shots ticked (19 Dec 2026, the user's wish: the panel's Share
 * showed the world, so it moved onto each item and shares that one): "Life’s One Shots" over its
 * name, a photo as a print (the tick's own first photo, else the item's Commons photo, `photo`
 * (oneShotPhotoInfo), with its credit under it, as its licence asks; the place close up when
 * neither can be fetched), and how far its list is. `ticks` are useOneShots' `oneShots`.
 */
export function oneShotCardOptions(item, tick, { photo = null, ticks = [], map = null } = {}) {
  const own = (tick?.photos?.length ? tick.photos : tick?.photo ? [tick.photo] : []).find((p) => p.kind !== 'VIDEO' && (p.displayUrl || p.thumbUrl)) || null;
  const commons = !own && photo?.webp ? photo : null;
  const { have, total } = oneShotProgress(ticks)[item.list];
  const [one, many] = ONE_SHOT_DONE_WORDS[item.list];
  const [noun, nouns] = ONE_SHOT_LIST_NOUNS[item.list];
  const where = tick?.countryCode ? countryName(tick.countryCode) : '';
  const credit = commons ? `Photo: ${commons.author}${commons.licence ? `, ${commons.licence}` : ''}` : '';
  return {
    kind: 'oneShot',
    ticket: {
      corner: ONE_SHOT_SAID[item.list].toUpperCase(),
      captions: [where ? { style: 'place', text: where } : null, credit ? { style: 'credit', text: credit } : null].filter(Boolean),
    },
    kicker: 'Life’s One Shots',
    title: item.name,
    highlight: tick?.countryCode ? [tick.countryCode] : [],
    stats: [
      { value: have, label: pluralWord(have, one, many) },
      { value: total, label: 'on the list' },
    ],
    splitUk: Boolean(map?.splitUk),
    colours: null,
    mapView: 'fit',
    photo: own ? own.displayUrl || own.thumbUrl : commons ? commons.webp : null,
    photoCredit: credit,
    fileName: `my-planet-view-one-shot-${item.key}.png`,
    shareText: `${ONE_SHOT_SAID[item.list]}: ${item.name}${where ? `, in ${where}` : ''}! ${have} of ${total} ${pluralWord(total, noun, nouns)} on my Life’s One Shots.`,
    dialogTitle: 'Share your One Shot',
    dialogIntro: 'Share it on Instagram, WhatsApp or anywhere.',
  };
}

/**
 * The card of a bucket list item ticked off (10 Dec 2026, the user's wish: "a special share
 * option for i completed a item"): "Ticked off my bucket list" over the item, its first photo
 * as a print (the tick's display copy; its place close up when it has none, or the photo
 * can't be fetched), the place named under it, and how far the list is. `item` is a bucket
 * list item with its `moment`; `progress` the list's `{ items, done }`.
 */
export function bucketCardOptions(item, progress = null, map = null) {
  const moment = item.moment || {};
  const photo = (moment.photos || []).find((p) => p.kind !== 'VIDEO' && (p.displayUrl || p.thumbUrl)) || null;
  const code = moment.countryCode || item.countryCode || null;
  const stats = progress?.items
    ? [
        { value: progress.done, label: 'done' },
        { value: progress.items, label: 'on my list' },
      ]
    : [];
  return {
    kind: 'bucket',
    ticket: {
      corner: progress?.items ? `${progress.done} OF ${progress.items}` : '',
      captions: code ? [{ style: 'place', text: countryName(code) }] : [],
    },
    kicker: 'Ticked off my bucket list',
    title: item.title,
    highlight: code ? [code] : [],
    stats,
    splitUk: Boolean(map?.splitUk),
    colours: null,
    mapView: 'fit',
    photo: photo ? photo.displayUrl || photo.thumbUrl : null,
    fileName: 'my-planet-view-bucket-list.png',
    shareText: bucketShareText(item, progress || {}),
    dialogTitle: 'Share what you ticked off',
    dialogIntro: 'Share it on Instagram, WhatsApp or anywhere.',
  };
}

/** A badge's first sentence: what it's for, without the small print ("Antarctica and the poles count apart."). */
const firstSentence = (text) => /^.*?[.!?](?=\s|$)/.exec(String(text || '').trim())?.[0] ?? String(text || '').trim();

// The most little badges a country badge's card draws
const BADGE_COUNTRIES_SHOWN = 10;

/**
 * A country badge's countries for its card (22 Dec 2026, the user's wish: "little badge circles
 * with the country outlines in them"): the map's countries visited or lived in, the first visited
 * first (undated ones after), up to the one that earned it (`countries-10`: the tenth), the last
 * BADGE_COUNTRIES_SHOWN of them; null for a badge about anything else (its icon is drawn).
 */
export function badgeCountriesOf(badge, map) {
  const need = /^countries-(\d+)$/.exec(String(badge.key))?.[1];
  const visits = (map?.visits || []).filter((visit) => countsAsVisited(visit.status) && countryName(visit.countryCode));
  if (!need || !visits.length) return null;
  const order = visits
    .map((visit, i) => ({ code: visit.countryCode, on: dayOf(visit.firstVisitedOn) ?? '9999', i }))
    .sort((a, b) => a.on.localeCompare(b.on) || a.i - b.i)
    .map((row) => row.code);
  return [...new Set(order)].slice(0, Number(need)).slice(-BADGE_COUNTRIES_SHOWN);
}

/**
 * The card of a badge just earned (25 Nov 2026, the user's wish: share it from the award
 * pop-up): its sticker drawn big where a map card's map goes, its name, what it's for, the
 * day it was earned and the map's numbers. `badge` is the badges reply's (`key`, `group`,
 * `earnedAt`), or `{ key }` alone.
 */
export function badgeCardOptions(badge, map = null) {
  const words = badgeWords(badge.key);
  const countries = map?.stats?.countries ?? 0;
  const note = firstSentence(words.description);
  return {
    kind: 'badge',
    ticket: {
      kicker: 'New badge',
      corner: badge.earnedAt ? formatDay(badge.earnedAt).toUpperCase() : '',
      captions: note ? [{ style: 'note', text: note }] : [],
      badgeCountries: badgeCountriesOf(badge, map),
    },
    kicker: badge.earnedAt ? `Badge earned ${formatDay(badge.earnedAt)}` : 'New badge',
    title: words.name,
    badge: { icon: iconShape(badgeIcon(badge)), short: words.short || '' },
    note,
    highlight: [],
    stats: mapCardStats(map?.stats),
    fileName: `my-planet-view-badge-${String(badge.key).toLowerCase().replace(/[^a-z0-9]+/g, '-')}.png`,
    shareText: `New badge on my travel map: ${words.name}! ${countries} ${pluralWord(countries, 'country', 'countries')} so far.`,
    dialogTitle: 'Share your badge',
    dialogIntro: 'Share your new badge on Instagram, WhatsApp or anywhere.',
  };
}

/**
 * The card of a goal just reached (25 Nov 2026): its places coloured in (a list's places, a
 * region's countries been to, else every place visited or lived in), close up for a list or a
 * region, its name, the day and its numbers. `map` gives the visits, numbers and the UK's
 * split, `design` the shown design's colours.
 */
export function goalCardOptions(goal, map = null, design = null) {
  const { have = 0, need = 0 } = goal.progress || {};
  const splitUk = Boolean(map?.splitUk);
  const visited = (map?.visits || []).filter((visit) => countsAsVisited(visit.status)).map((visit) => visit.countryCode);
  const [countries, continents] = mapCardStats(map?.stats);
  const counts = [countries, continents].filter(Boolean);
  let highlight = visited;
  let stats = mapCardStats(map?.stats);
  if (goal.kind === 'COUNTRY_LIST') {
    highlight = goal.countryCodes || [];
    stats = [{ value: need, label: pluralWord(need, 'place on the list', 'places on the list') }, ...counts];
  } else if (goal.kind === 'REGION') {
    const been = new Set(visited);
    highlight = goal.progress?.done || regionCountryCodes(goal.region, splitUk).filter((code) => been.has(code));
    stats = [{ value: need, label: `${pluralWord(need, 'country', 'countries')} in ${regionName(goal.region).replace(/^The /, 'the ')}` }, ...counts];
  } else if (goal.kind === 'LANDMARK_COUNT') {
    stats = [{ value: have, label: pluralWord(have, 'landmark stamped', 'landmarks stamped') }, ...counts];
  }
  const name = goalName(goal);
  const listed = goal.kind === 'COUNTRY_LIST' || goal.kind === 'REGION';
  const names = listed ? [...new Set(highlight)].map((code) => countryName(code)).filter(Boolean).sort((a, b) => a.localeCompare(b)) : [];
  return {
    kind: 'goal',
    ticket: {
      kicker: 'Goal reached',
      corner: goal.achievedAt ? formatDay(goal.achievedAt).toUpperCase() : '',
      captions: names.length ? [{ style: 'place', text: names.join(', ') }] : [],
    },
    kicker: goal.achievedAt ? `Goal reached ${formatDay(goal.achievedAt)}` : 'Goal reached',
    title: name,
    highlight,
    stats,
    splitUk,
    colours: design?.countries ?? null,
    // A list's or a region's places close up; a count is the whole world's
    mapView: goal.kind === 'COUNTRY_LIST' || goal.kind === 'REGION' ? 'fit' : 'world',
    fileName: 'my-planet-view-goal.png',
    shareText: `Goal reached on my travel map: ${name}!`,
    dialogTitle: 'Share your goal',
    dialogIntro: 'Share your goal on Instagram, WhatsApp or anywhere.',
  };
}

/**
 * The card of one item of the award pop-up's news (useAchievements: `{ type: 'badge', key }`
 * or `{ type: 'goal', goal }`): a goal's, a country collection's medal (from the place's
 * tiers in `badges`, the badges reply), else the badge's sticker.
 */
export function awardCardOptions(item, { badges = [], map = null, design = null, person = null } = {}) {
  if (item.type === 'goal') return goalCardOptions(item.goal, map, design);
  const collection = parseCollectionKey(item.key);
  if (collection) {
    const place = collectionPlaces(badges).find((entry) => entry.place === collection.place);
    if (place) return collectionCardOptions({ ...place, best: collection.tier }, { person });
  }
  return badgeCardOptions((badges || []).find((badge) => badge.key === item.key) || { key: item.key }, map);
}

/**
 * The card of your medals in a Vs mode comparison (26 Nov 2026): your best medal drawn big, the
 * comparison's title, how many golds, silvers and bronzes, and your place. `group` as the page has
 * it (the caller's row is `isYou`). Only offered once you have a medal.
 */
/**
 * A finished friends challenge's result as a picture (docs/history/HISTORY.md job 23): its medal on its
 * ribbon, its title, the place and the score ("1st of 6", "12 landmarks"). Null with no medal.
 */
export function challengeCardOptions(challenge, { unit = 'km', person = null } = {}) {
  const result = challenge.result;
  const medal = result?.medal ? result.medal.toLowerCase() : null;
  if (!medal) return null;
  const name = challengeName(challenge.title);
  const place = placeWords(result.rank);
  const note = `${measureLabel(challenge)}: ${countWords(challenge, result.count, { unit })}.`;
  return {
    kind: 'challenge',
    ticket: {
      corner: place && result.memberCount ? `${place} OF ${result.memberCount}`.toUpperCase() : '',
      captions: [person ? { style: 'awarded', text: person } : null, { style: 'note', text: note }].filter(Boolean),
    },
    kicker: medal === 'gold' ? 'Challenge won' : 'Friends challenge',
    title: name,
    medal,
    highlight: [],
    stats: [
      { value: result.rank, label: place ? `${place} place` : 'place' },
      { value: result.memberCount, label: pluralWord(result.memberCount, 'person in it', 'people in it') },
    ],
    note,
    fileName: 'my-planet-view-challenge.png',
    shareText:
      medal === 'gold'
        ? `I won “${name}” on My Planet View: ${countWords(challenge, result.count, { unit })}. Challenge me next time!`
        : `${place ?? 'A medal'} in “${name}” on My Planet View: ${countWords(challenge, result.count, { unit })}.`,
    dialogTitle: 'Share your medal',
    dialogIntro: 'Share your medal on Instagram, WhatsApp or anywhere.',
  };
}

export function vsCardOptions(group) {
  const me = group.members.find((m) => m.isYou) || { gold: 0, silver: 0, bronze: 0, place: null };
  const counted = group.members.filter((m) => m.counting).length;
  const best = me.gold ? 'gold' : me.silver ? 'silver' : 'bronze';
  const ordinal = placeWords(me.place);
  const note = ordinal ? `${ordinal} of ${counted} in the medal table, comparing our travels.` : '';
  return {
    kind: 'vs',
    ticket: { corner: ordinal ? `${ordinal} OF ${counted}`.toUpperCase() : '', captions: note ? [{ style: 'note', text: note }] : [] },
    kicker: 'Vs mode',
    title: group.title,
    medal: best,
    highlight: [],
    stats: [
      { value: me.gold, label: 'gold' },
      { value: me.silver, label: 'silver' },
      { value: me.bronze, label: 'bronze' },
    ],
    note,
    fileName: 'my-planet-view-vs.png',
    shareText: `${ordinal ? `${ordinal} place` : 'Medals'} in “${group.title}”: ${medalsWords(me)}. Compare your travels with mine on My Planet View.`,
    dialogTitle: 'Share your medals',
    dialogIntro: 'Share your medals on Instagram, WhatsApp or anywhere.',
  };
}
