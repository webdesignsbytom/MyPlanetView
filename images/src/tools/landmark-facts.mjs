// What a landmark's own card says about it (15 Dec 2026, the user's wish: "can we not have a
// little infomation about the place instead of just saying read on wikipedia"): the country
// ticket's landmarks open a card (client/src/components/landmarks/LandmarkDialog.jsx), and
// most landmarks have no 3D model, so no words from model-facts.mjs. This gives every landmark
// a few sentences from the start of its own English Wikipedia article, and the same facts from
// its Wikidata item (when it was built, its height or elevation, its architects). Wikipedia's
// text is CC BY-SA 4.0, so the card names the article and links it and the licence.
//
// Run from the repo root:   node images/src/tools/landmark-facts.mjs [--cache <dir>]
//
// Reads no env file. For each landmark in server/prisma/seed/data/landmarks.js and
// landmarksUnesco.js, the article is, first match wins:
//   1. OVERRIDES below (an article picked by hand);
//   2. its Wikidata item's English Wikipedia page;
//   3. a serial World Heritage Site's (whose point is one part: the "site Q…" in
//      landmarksUnesco.js' comments) own item's;
//   4. the article named as the landmark is, then as a part of its name ("Iguazú National Park"
//      of "Iguazú National Park (Argentina)", "Ischigualasto" of "Ischigualasto / Talampaya",
//      "Rome" of "Historic Centre of Rome", "Venice" of "Venice and its Lagoon", "Alberobello" of
//      "Trulli of Alberobello"), each only when its item's position is near the landmark
//      (model-facts.mjs' MAX_KM and VARIANT_MAX_KM): many World Heritage listings have an item of
//      their own with no English article ("Kakadu National Park" the listing, not the park).
// Wikipedia and Wikidata are read by model-facts.mjs' code (the same cache folder, by default,
// so the two share their answers).
//
// It writes client/src/utils/map/landmarkFacts.js (generated) and, in the cache folder,
// landmark-report.txt: every landmark with its article, or none, to check by eye.
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { dirname, resolve, join } from 'node:path';
import {
  MAX_KM,
  VARIANT_MAX_KM,
  cacheDir,
  distanceKm,
  entityOf,
  extracts,
  factsOf,
  labelOf,
  loadEntities,
  loadLabels,
  nameVariants,
  pageOf,
  resolveTitles,
  shortText,
} from './model-facts.mjs';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const dataDir = resolve(root, 'server/prisma/seed/data');
const outPath = resolve(root, 'client/src/utils/map/landmarkFacts.js');

// Articles picked by hand (the landmark's Wikidata item -> English Wikipedia title), from
// landmark-report.txt (15 Dec 2026): a part of the name found another place, a page that lists
// several places of the name, or the item is a stand-in for the landmark's point (landmarks.js)
const OVERRIDES = {
  Q5347553: 'Kokoda Track', // the item is Efogi's airstrip, half-way along
  Q100144719: 'Panama Canal', // Miraflores Locks: "Miraflores (Panama)" is a town
  Q3991738: 'Tyre, Lebanon',
  Q2946555: 'Senegambian stone circles', // not "Senegambia", the region
  Q17208861: 'Shiretoko National Park', // "Shiretoko" lists several
};
// Articles never to use (found wrong in landmark-report.txt): their Wikidata items
const REJECT = new Set([]);

async function readLandmarks() {
  const { LANDMARKS } = await import(pathToFileURL(resolve(dataDir, 'landmarks.js')).href);
  const { UNESCO_LANDMARKS } = await import(pathToFileURL(resolve(dataDir, 'landmarksUnesco.js')).href);
  // "wikidataId: 'Q…' … // WHS 569, 2005; site Q3664670" -> the inscription's own item
  const siteOf = new Map();
  const text = await readFile(resolve(dataDir, 'landmarksUnesco.js'), 'utf8');
  for (const line of text.split('\n')) {
    const item = line.match(/wikidataId: '(Q\d+)'/);
    const site = line.match(/site (Q\d+)/);
    if (item && site) siteOf.set(item[1], site[1]);
  }
  return [...LANDMARKS, ...UNESCO_LANDMARKS].map((landmark) => ({
    name: landmark.name,
    item: landmark.wikidataId,
    site: siteOf.get(landmark.wikidataId) || null,
    latitude: landmark.latitude,
    longitude: landmark.longitude,
  }));
}

// A World Heritage listing's words before its place ("Historic Centre of Rome")
const LISTING_WORDS =
  /^(?:Historic(?:al)? (?:Centre|Center|City|Quarter|Inner City|Walled Town|Monuments|Town)|(?:Ancient |Walled |Episcopal |Old )?(?:City|Town|Quarter)s?|Medinas?|Old) of (?:the )?/i;

// Its name's parts worth trying as titles, most particular first: model-facts' (the words in
// brackets, before a comma, with or without "The"), then the part before " – " or " / "
// ("Samarkand – Crossroad of Cultures", "Ischigualasto / Talampaya"), the place a listing names
// ("Historic Centre of Rome"), the part before " and " ("Venice and its Lagoon"), and the place
// after its last " of " or " at " ("Trulli of Alberobello", "Temple of Apollo at Bassae")
const partsOf = (name) => {
  const bare = name.replace(/\s*\([^()]*\)/g, '').trim();
  const firsts = [' – ', ' / '].filter((mark) => bare.includes(mark)).map((mark) => bare.split(mark)[0].trim());
  const place = bare.replace(LISTING_WORDS, '').trim();
  const before = (text, mark) => (text.includes(mark) ? [text.split(mark)[0].trim()] : []);
  const after = (text, mark) => (text.includes(mark) ? [text.slice(text.lastIndexOf(mark) + mark.length).trim()] : []);
  return [
    ...new Set([
      ...nameVariants(name),
      ...firsts,
      place,
      ...before(place, ' and '),
      ...before(bare, ' and '),
      ...after(before(place, ' and ')[0] || place, ' of '),
      ...after(place, ' at '),
    ]),
  ].filter((part) => part && part !== name && part.length > 2);
};

// A coordinates template's decimal copy, left in the text after the degrees ("63.303°N 20.605°W
// / 63.303; -20.605"): the degrees stay
const withoutCoordinateCopy = (text) => text.replace(/\uFEFF?\s*\/\s*\uFEFF?-?\d+(?:\.\d+)?;\s*-?\d+(?:\.\d+)?/g, '').replace(/\uFEFF/g, '');

// Whole sentences only: an intro that leads into a list ("the monuments include:", "It consists of:
// the Jewish Quarter …") loses the sentences from there on, and so does a last "sentence" that's
// really an abbreviation's full stop ("… and the St.") or leaves a bracket open
const SENTENCE_END = /[.!?…"”)]$/;
const ABBREVIATION = /\b(?:St|Ste|Mt|No|Nos|Dr|Mr|Mrs|Ft|Rev|Jr|Sr|vs|etc|c|ca|[A-Z])\.$/;
const unfinished = (sentence) =>
  !SENTENCE_END.test(sentence) || ABBREVIATION.test(sentence) || (sentence.match(/\(/g) || []).length !== (sentence.match(/\)/g) || []).length;
function wholeSentences(text) {
  const sentences = text.split(/(?<=[.!?])\s+(?=[A-Z“"‘'(])/);
  while (sentences.length && unfinished(sentences.at(-1))) sentences.pop();
  return sentences.join(' ');
}

const articleOf = (item) => (item && !REJECT.has(item) ? entityOf.get(item)?.sitelinks?.enwiki?.title || null : null);

async function main() {
  await mkdir(cacheDir, { recursive: true });
  const landmarks = await readLandmarks();
  console.log(`${landmarks.length} landmarks; cache ${cacheDir}`);

  await loadEntities(landmarks.flatMap((landmark) => [landmark.item, landmark.site]).filter(Boolean));
  // landmark item -> { title, item: the item the article is of, how }
  const chosen = new Map();
  for (const landmark of landmarks) {
    if (OVERRIDES[landmark.item]) continue;
    const own = articleOf(landmark.item);
    if (own) chosen.set(landmark.item, { title: own, item: landmark.item, how: 'item' });
    else if (articleOf(landmark.site)) chosen.set(landmark.item, { title: articleOf(landmark.site), item: landmark.site, how: 'site' });
  }
  // An item's link may be a redirect ("Taroko Gorge" to "Taroko National Park"), which has no
  // text of its own: the page it ends on
  await resolveTitles([...chosen.values()].map((page) => page.title));
  for (const [item, page] of chosen) {
    const end = pageOf.get(page.title);
    if (end && end.title !== page.title) chosen.set(item, { ...page, title: end.title });
  }
  // Hand picks
  const picks = landmarks.filter((landmark) => OVERRIDES[landmark.item]);
  await resolveTitles(picks.map((landmark) => OVERRIDES[landmark.item]));
  for (const landmark of picks) {
    const page = pageOf.get(OVERRIDES[landmark.item]);
    if (page) chosen.set(landmark.item, { ...page, how: 'hand' });
    else console.warn(`OVERRIDES: “${OVERRIDES[landmark.item]}” for ${landmark.item} isn’t an article`);
  }

  // The rest: the article named as the landmark, then as a part of its name, near its point
  const rest = landmarks.filter((landmark) => !chosen.has(landmark.item));
  const tries = new Map(rest.map((landmark) => [landmark.item, partsOf(landmark.name)]));
  await resolveTitles(rest.flatMap((landmark) => [landmark.name, ...tries.get(landmark.item)]));
  await loadEntities(rest.flatMap((landmark) => [landmark.name, ...tries.get(landmark.item)]).map((title) => pageOf.get(title)?.item));
  const near = (page, landmark, km) => page && !REJECT.has(page.item) && distanceKm(entityOf.get(page.item), landmark) <= km;
  for (const landmark of rest) {
    const named = pageOf.get(landmark.name);
    if (near(named, landmark, MAX_KM)) {
      chosen.set(landmark.item, { ...named, how: 'name' });
      continue;
    }
    const part = tries.get(landmark.item).map((title) => pageOf.get(title)).find((page) => near(page, landmark, VARIANT_MAX_KM));
    if (part) chosen.set(landmark.item, { ...part, how: 'part' });
  }

  const texts = await extracts([...chosen.values()].map((page) => page.title));
  const facts = new Map([...chosen].map(([item, page]) => [item, factsOf(entityOf.get(page.item))]));
  await loadLabels([...facts.values()].flatMap((fact) => fact.architects));

  const entries = [];
  const report = [];
  for (const landmark of landmarks) {
    const page = chosen.get(landmark.item);
    const text = page && texts.get(page.title) ? wholeSentences(shortText(withoutCoordinateCopy(texts.get(page.title)))) : '';
    if (!page || !text) {
      report.push(`NONE  ${landmark.item}  (${landmark.name})`);
      continue;
    }
    const fact = facts.get(landmark.item);
    const entry = { article: page.title, text };
    if (fact.built) entry.built = fact.built;
    if (fact.height) entry.height = fact.height;
    else if (fact.elevation) entry.elevation = fact.elevation;
    const architects = fact.architects.map((id) => labelOf.get(id)).filter(Boolean);
    if (architects.length) entry.architects = architects;
    entries.push([landmark.item, entry]);
    report.push(`${page.how.padEnd(5)} ${landmark.item}  (${landmark.name})  ->  ${page.title}`);
  }

  entries.sort(([a], [b]) => Number(a.slice(1)) - Number(b.slice(1)));
  const lines = entries.map(([item, entry]) => `  ${item}: ${JSON.stringify(entry)},`);
  const file = `// Generated by images/src/tools/landmark-facts.mjs from English Wikipedia and Wikidata. Don't
// edit by hand: change the tool's REJECT, then run it again.
//
// What each landmark's own card says (components/landmarks/LandmarkDialog.jsx), by the
// landmark's Wikidata item: \`article\`, its English Wikipedia article (its title); \`text\`, whole
// sentences from its start (CC BY-SA 4.0: the card credits the article and the licence); and
// from its Wikidata item, when known, \`built\` (its inception, often when building began; the
// card says "Dates from"), \`height\` or \`elevation\` in metres, and \`architects\`. Its own chunk,
// loaded when a landmark's card first opens (hooks/useLandmarkFacts.js).
export const TEXT_LICENCE = ['CC BY-SA 4.0', 'https://creativecommons.org/licenses/by-sa/4.0/'];

export const LANDMARK_FACTS = {
${lines.join('\n')}
};
`;
  await writeFile(outPath, file);
  await writeFile(join(cacheDir, 'landmark-report.txt'), `${report.join('\n')}\n`);
  const count = (how) => report.filter((line) => line.startsWith(how)).length;
  console.log(
    `Wrote ${entries.length} of ${landmarks.length}: ${count('item')} the landmark's own article, ${count('site')} its World Heritage Site's, ${count('name')} by its name, ${count('part')} by part of it, ${count('hand')} by hand, ${count('NONE')} none.`,
  );
  console.log(`Check ${join(cacheDir, 'landmark-report.txt')}`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
