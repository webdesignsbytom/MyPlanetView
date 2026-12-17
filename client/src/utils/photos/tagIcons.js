// The photo album's tags each with an icon down the side (17 Dec 2026, the user's redesign: a
// building by Architecture, a palm by Beaches, a paw by Wildlife). Tags are people's own words, so
// a tag is matched by its words (any capitals, a plural too); anything else is a plain tag.
// Pure: components/photos/album/TagIcon.jsx draws the icon for each key.

// Each key with the words that pick it, checked in this order (the first a tag's words match wins)
export const TAG_ICON_WORDS = Object.freeze([
  ['architecture', ['architecture', 'building', 'castle', 'palace', 'cathedral', 'church', 'temple', 'mosque', 'monument', 'ruin', 'museum']],
  ['beach', ['beach', 'coast', 'island', 'surf', 'seaside']],
  ['city', ['city', 'cities', 'town', 'street', 'skyline', 'urban']],
  ['food', ['food', 'meal', 'dinner', 'lunch', 'breakfast', 'restaurant', 'eat', 'street food', 'drink', 'coffee', 'wine']],
  ['mountain', ['mountain', 'hike', 'hiking', 'alps', 'peak', 'volcano', 'trek']],
  ['snow', ['snow', 'ski', 'winter', 'ice', 'glacier']],
  ['sunset', ['sunset', 'sunrise', 'sun', 'dawn', 'dusk', 'golden hour']],
  ['wildlife', ['wildlife', 'animal', 'safari', 'bird', 'zoo', 'dog', 'cat']],
  ['water', ['sea', 'ocean', 'lake', 'river', 'boat', 'sail', 'dive', 'diving', 'waterfall']],
  ['nature', ['nature', 'forest', 'park', 'garden', 'flower', 'tree', 'landscape', 'countryside']],
  ['people', ['family', 'friend', 'friends', 'people', 'us', 'kids', 'selfie', 'wedding']],
  ['night', ['night', 'stars', 'aurora', 'northern lights', 'moon']],
  ['road', ['road trip', 'road', 'car', 'drive', 'train', 'flight', 'plane']],
  ['party', ['festival', 'party', 'carnival', 'celebration', 'concert', 'christmas']],
]);

export const TAG_ICON_KEYS = Object.freeze([...TAG_ICON_WORDS.map(([key]) => key), 'tag']);

// "Beaches" -> "beach", "cities" -> "city": the singular of a plain English plural
function singular(word) {
  if (word.endsWith('ies') && word.length > 4) return `${word.slice(0, -3)}y`;
  if (/(ches|shes|xes|sses)$/.test(word)) return word.slice(0, -2);
  if (word.endsWith('s') && !word.endsWith('ss') && word.length > 3) return word.slice(0, -1);
  return word;
}

/** The icon's key for a tag (a TAG_ICON_KEYS one): its whole words, then each word, else 'tag'. */
export function tagIconKey(tag) {
  const text = String(tag ?? '')
    .toLowerCase()
    .replace(/[^\p{L}\p{N}\s]/gu, ' ')
    .replace(/\s+/g, ' ')
    .trim();
  if (!text) return 'tag';
  const words = text.split(' ').map(singular);
  const whole = words.join(' ');
  for (const [key, list] of TAG_ICON_WORDS) {
    if (list.includes(text) || list.includes(whole)) return key;
  }
  for (const [key, list] of TAG_ICON_WORDS) {
    if (words.some((word) => list.includes(word))) return key;
  }
  return 'tag';
}
