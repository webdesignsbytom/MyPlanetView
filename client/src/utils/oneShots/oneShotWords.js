// Life's One Shots' words (24 Nov 2026, the user's wish and name): the lists, their groups,
// how far along each list is, and a tick's when and where.
import { ONE_SHOTS, ONE_SHOT_GROUPS, ONE_SHOT_LISTS } from './oneShotItems';
import { formatMomentDate } from '@/utils/moments/momentDates';
import { countryName } from '@/utils/map/countries';
import { countryOf } from '@/utils/map/ukNations';

export const ONE_SHOTS_NAME = 'Life’s One Shots';

export const ONE_SHOT_LIST_LABELS = Object.freeze({ WILDLIFE: 'Wildlife', WONDERS: 'Nature’s wonders', JOURNEYS: 'Journeys and feats' });

// A tick's word ("Seen", "Done"), and the form's "who" legend, by list
export const ONE_SHOT_TICK_WORDS = Object.freeze({ WILDLIFE: 'Seen', WONDERS: 'Seen', JOURNEYS: 'Done' });
export const ONE_SHOT_WHO_LEGENDS = Object.freeze({ WILDLIFE: 'Who saw it', WONDERS: 'Who saw it', JOURNEYS: 'Who did it' });
// One not ticked yet, over its photo in its dialog (18 Dec 2026, the user's wish: "not ticked yet
// should say not yet seen")
export const ONE_SHOT_NOT_YET_WORDS = Object.freeze({ WILDLIFE: 'Not yet seen', WONDERS: 'Not yet seen', JOURNEYS: 'Not yet done' });

// The photos of you with it (26 Nov 2026, the user's wish: "a photo/multiple photos of you with" it),
// one heading for every list (17 Dec 2026, the user's wish: "Photos of you with it" read badly)
export const ONE_SHOT_PHOTO_LEGEND = 'Your photos';

// "12 of 80 animals"
export const ONE_SHOT_LIST_NOUNS = Object.freeze({ WILDLIFE: ['animal', 'animals'], WONDERS: ['wonder', 'wonders'], JOURNEYS: ['journey or feat', 'journeys and feats'] });

// Each group's heading, by list (the journeys' "water" isn't the wonders')
const GROUP_LABELS = Object.freeze({
  'WILDLIFE:safari': 'On safari',
  'WILDLIFE:asia': 'Asia',
  'WILDLIFE:americas': 'The Americas',
  'WILDLIFE:oceania': 'Australia and New Zealand',
  'WILDLIFE:cold': 'The cold north and south',
  'WILDLIFE:ocean': 'In the ocean',
  'WILDLIFE:nudibranchs': 'Nudibranchs',
  'WILDLIFE:birds': 'Birds',
  'WONDERS:sky': 'In the sky',
  'WONDERS:volcanoes': 'Volcanoes',
  'WONDERS:water': 'Water and ice',
  'WONDERS:land': 'Land and life',
  'JOURNEYS:rail': 'By rail',
  'JOURNEYS:foot': 'On foot',
  'JOURNEYS:road': 'On the road',
  'JOURNEYS:water': 'On the water',
  'JOURNEYS:lines': 'Lines on the globe',
  'JOURNEYS:thrills': 'Thrills',
});

export const oneShotGroupLabel = (list, group) => GROUP_LABELS[`${list}:${group}`] || group;

/** A list's items in its groups, in order: `[{ group, label, items }]`. */
export function oneShotGroups(list) {
  return ONE_SHOT_GROUPS[list].map((group) => ({
    group,
    label: oneShotGroupLabel(list, group),
    items: ONE_SHOTS.filter((shot) => shot.list === list && shot.group === group),
  }));
}

/** How far along each list is, from the ticks: `{ WILDLIFE: { have, total }, … }`. */
export function oneShotProgress(ticks = []) {
  const ticked = new Set(ticks.map((tick) => tick.itemKey));
  return Object.fromEntries(
    ONE_SHOT_LISTS.map((list) => {
      const items = ONE_SHOTS.filter((shot) => shot.list === list);
      return [list, { have: items.filter((shot) => ticked.has(shot.key)).length, total: items.length }];
    }),
  );
}

/** A list in its picker: "Wildlife 28/80" (17 Dec 2026, the user's redesign) */
export const listChoiceWords = (list, { have, total }) => `${ONE_SHOT_LIST_LABELS[list]} ${have}/${total}`;

/** "12 of 80 animals" */
export function progressWords(list, { have, total }) {
  const [one, many] = ONE_SHOT_LIST_NOUNS[list];
  return `${have} of ${total} ${total === 1 ? one : many}`;
}

/**
 * A tick's when and where: "March 2024, in Kenya", "In Kenya", "12 Mar 2024", or ''. `short`:
 * the year and the place alone, "2024, Kenya", "Kenya", "2024" (a card under its photo, 17 Dec
 * 2026, the user's redesign).
 */
export function seenWords(tick, { yearOnly = false, short = false } = {}) {
  if (!tick) return '';
  // `yearOnly`: the year alone, for a card under its photo (9 Dec 2026, the user's wish)
  const when = !tick.seenOn ? '' : yearOnly || short ? String(tick.seenOn).slice(0, 4) : formatMomentDate({ happenedOn: tick.seenOn, datePrecision: tick.datePrecision });
  const where = tick.countryCode ? countryName(tick.countryCode) : '';
  if (short) return [when, where].filter(Boolean).join(', ');
  if (when && where) return `${when}, in ${where}`;
  if (where) return `In ${where}`;
  return when;
}

/**
 * The celebration's line for a first tick (20 Dec 2026, the user's wish: its card "doesnt look
 * great"): when and where, "Seen 14 Feb 2023, in Norway.", "Done in Peru.", "Seen March 2024.",
 * else "Ticked in Life's One Shots.".
 */
export function tickedWords(list, tick) {
  const seen = seenWords(tick);
  if (!seen) return `Ticked in ${ONE_SHOTS_NAME}.`;
  const verb = ONE_SHOT_TICK_WORDS[list] || ONE_SHOT_TICK_WORDS.WILDLIFE;
  return `${verb} ${seen.startsWith('In ') ? `in ${seen.slice(3)}` : seen}.`;
}

/**
 * A place's Life's One Shots (its country's: a UK nation's are the UK's, a region's its
 * country's): `seen`, the ticks made there (`[{ item, tick }]`, in the ticks' order), and
 * `toSee`, the items usually seen there that the map hasn't ticked anywhere yet (an item
 * ticked somewhere else is neither: it's been seen). -> `{ seen, toSee }`
 */
export function oneShotsInPlace(code, ticks = []) {
  const country = countryOf(code);
  const ticked = new Set(ticks.map((tick) => tick.itemKey));
  const byKey = new Map(ONE_SHOTS.map((shot) => [shot.key, shot]));
  return {
    seen: ticks
      .filter((tick) => tick.countryCode && countryOf(tick.countryCode) === country && byKey.has(tick.itemKey))
      .map((tick) => ({ item: byKey.get(tick.itemKey), tick })),
    toSee: ONE_SHOTS.filter((shot) => (shot.countries.includes(country) || shot.countries.includes(code)) && !ticked.has(shot.key)),
  };
}
