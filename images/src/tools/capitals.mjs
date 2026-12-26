// The capital cities checklist (10 Dec 2026, the user's idea; docs/JOBS.md job 19, docs/API.md
// "Capital cities"): every place's capital, from Wikidata (CC0), to tick "been here".
//
//   node images/src/tools/capitals.mjs --cache <folder>           (from the repo root)
//   node images/src/tools/capitals.mjs --cache <folder> --check   (fails when the outputs differ)
//
// For each country guide's Wikidata item (`facts.wikidata` in client/src/content/countries/*.json) and
// the UK nations' items it reads the capital (P36: the current ones, never one with an end
// date), each capital's English name and position (P625), and checks the position is in its
// place with the server's own lookup (as airports.mjs does), the nation too for the UK's.
// A capital that fails the check is left out and listed: fix it in OVERRIDES or LEAVE_OUT.
//
// Writes server/src/data/capitals.json and client/src/utils/map/capitals.js (generated), each
// capital `{ key (its Wikidata item), countryCode, nation, name, lat, lng, main }`: `main` the
// place's first capital (Wikidata's preferred one), `nation` a UK capital's nation, else null.
// Reads no env file.
import { readFile, writeFile, mkdir, readdir } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, resolve, join } from 'node:path';
import os from 'node:os';
import { createHash } from 'node:crypto';
import { countryAtPosition, distanceToCountry } from '../../../server/src/utils/countryLookup.js';
import { ukNationAt } from '../../../server/src/utils/ukNations.js';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const GUIDES = join(ROOT, 'client/src/content/countries');
const SERVER_OUT = join(ROOT, 'server/src/data/capitals.json');
const CLIENT_OUT = join(ROOT, 'client/src/utils/map/capitals.js');

const args = process.argv.slice(2);
const argValue = (name) => {
  const at = args.indexOf(name);
  return at >= 0 ? args[at + 1] : null;
};
const CHECK = args.includes('--check');
const cacheDir = resolve(argValue('--cache') || join(os.tmpdir(), 'mpv-capitals'));

// The UK's nations: their capitals are listed under the nation on a map that splits the UK
const NATION_ITEMS = { XE: 'Q21', XC: 'Q22', XW: 'Q25', XI: 'Q26' };

// Place code -> the capitals to use instead of Wikidata's, main first (items): the Caribbean
// Netherlands' item has none, so Bonaire's; Western Sahara's has none either, so Laayoune (26 Dec
// 2026, the user's choice, with Israel's Jerusalem and Palestine's East Jerusalem and Ramallah,
// which come from Wikidata)
const OVERRIDES = { BQ: ['Q331584'], EH: ['Q47837'] };
// Capital items never to list (found wrong in the report)
const LEAVE_OUT = new Set([]);
// Item -> the name to show instead of Wikidata's English label (Oslo's had none on 10 Dec 2026)
const NAMES = { Q585: 'Oslo', Q31026: 'Yaren' };
// Item -> the position to use instead of Wikidata's: Jerusalem's falls in the city's east, which
// the map draws as Palestine (East Jerusalem is Palestine's own capital), so Israel's is Zion Square
const POSITIONS = { Q1218: { lat: 31.7821, lng: 35.2196 } };

const UA = 'MyPlanetViewCapitals/1.0 (one-off build script)';
const WIKIDATA = 'https://www.wikidata.org/w/api.php';
const wait = (ms) => new Promise((done) => setTimeout(done, ms));

async function request(url, tries = 20) {
  for (let attempt = 1; ; attempt += 1) {
    let res;
    try {
      res = await fetch(url, { headers: { 'User-Agent': UA, Accept: 'application/json' }, signal: AbortSignal.timeout(45000) });
    } catch (err) {
      if (attempt >= tries) throw err;
      await wait(1000 + 500 * attempt);
      continue;
    }
    if (res.ok) return res.json();
    if ((res.status === 429 || res.status >= 500) && attempt < tries) {
      const after = Number(res.headers.get('retry-after'));
      await wait(after > 0 ? after * 1000 : Math.min(60000, 1500 * 2 ** attempt));
      continue;
    }
    throw new Error(`${res.status} for ${url.slice(0, 160)}`);
  }
}

// An API's answer, from the cache when it's been asked before
async function cached(url) {
  const file = join(cacheDir, `${createHash('sha1').update(url).digest('hex')}.json`);
  if (existsSync(file)) return JSON.parse(await readFile(file, 'utf8'));
  const data = await request(url);
  await writeFile(file, JSON.stringify(data));
  return data;
}

const query = (params) => `${WIKIDATA}?${new URLSearchParams({ format: 'json', formatversion: '2', ...params })}`;
const chunks = (list, size) => Array.from({ length: Math.ceil(list.length / size) }, (_, i) => list.slice(i * size, i * size + size));

const entityOf = new Map();
async function loadEntities(ids) {
  const todo = [...new Set(ids)].filter((id) => id && !entityOf.has(id));
  for (const batch of chunks(todo, 50)) {
    const data = await cached(query({ action: 'wbgetentities', ids: batch.join('|'), props: 'claims|labels', languages: 'en' }));
    for (const [id, entity] of Object.entries(data.entities || {})) entityOf.set(id, entity);
  }
}

// A place's current capitals, best rank first: never deprecated, never one with an end date
function capitalsOf(entity) {
  const claims = (entity?.claims?.P36 || []).filter(
    (claim) => claim.rank !== 'deprecated' && claim.mainsnak?.datavalue?.value?.id && !claim.qualifiers?.P582
  );
  const order = { preferred: 0, normal: 1 };
  return [...claims].sort((a, b) => order[a.rank] - order[b.rank]).map((claim) => claim.mainsnak.datavalue.value.id);
}

function positionOf(entity) {
  const claims = (entity?.claims?.P625 || []).filter((claim) => claim.rank !== 'deprecated' && claim.mainsnak?.datavalue?.value);
  const best = claims.find((claim) => claim.rank === 'preferred') ?? claims[0];
  const value = best?.mainsnak.datavalue.value;
  return value ? { lat: value.latitude, lng: value.longitude } : null;
}

const round = (n) => Math.round(n * 10000) / 10000;

// Is a position in its place? Inside it, or within a map unit (about 20 km) of its coast
function inPlace(countryCode, nation, lat, lng) {
  const found = countryAtPosition(lat, lng);
  const near = found === countryCode || (found == null && (distanceToCountry(countryCode, lat, lng) ?? Infinity) <= 1);
  if (!near) return false;
  return !nation || ukNationAt(lat, lng) === nation;
}

async function build() {
  const places = [];
  for (const file of (await readdir(GUIDES)).filter((name) => name.endsWith('.json')).sort()) {
    const guide = JSON.parse(await readFile(join(GUIDES, file), 'utf8'));
    const item = guide.facts?.wikidata;
    if (!item) continue;
    places.push({ code: guide.code, item, nation: null });
  }
  for (const [nation, item] of Object.entries(NATION_ITEMS)) places.push({ code: 'GB', item, nation });

  await loadEntities(places.map((place) => place.item));
  const wanted = places.map((place) => ({ ...place, capitals: OVERRIDES[place.nation ?? place.code] ?? capitalsOf(entityOf.get(place.item)) }));
  await loadEntities(wanted.flatMap((place) => place.capitals));

  const byKey = new Map();
  const problems = [];
  const none = [];
  for (const place of wanted) {
    const capitals = place.capitals.filter((key) => !LEAVE_OUT.has(key));
    if (!capitals.length) none.push(place.nation ?? place.code);
    capitals.forEach((key, index) => {
      if (byKey.has(key)) return; // London: the UK's (listed first) and England's
      const entity = entityOf.get(key);
      const name = NAMES[key] ?? entity?.labels?.en?.value;
      const position = POSITIONS[key] ?? positionOf(entity);
      if (!name || !position) {
        problems.push(`${place.nation ?? place.code} ${key}: no ${name ? 'position' : 'name'}`);
        return;
      }
      const nation = place.code === 'GB' ? (place.nation ?? ukNationAt(position.lat, position.lng)) : null;
      if (!inPlace(place.code, nation, position.lat, position.lng)) {
        problems.push(`${place.nation ?? place.code} ${key} ${name} (${position.lat}, ${position.lng}): in ${countryAtPosition(position.lat, position.lng) ?? 'no place'}`);
        return;
      }
      byKey.set(key, {
        key,
        countryCode: place.code,
        nation,
        name,
        lat: round(position.lat),
        lng: round(position.lng),
        main: index === 0 && !place.nation,
      });
    });
  }
  const capitals = [...byKey.values()].sort(
    (a, b) => a.countryCode.localeCompare(b.countryCode) || Number(b.main) - Number(a.main) || a.name.localeCompare(b.name)
  );
  return { capitals, problems, none };
}

await mkdir(cacheDir, { recursive: true });
const { capitals, problems, none } = await build();
// One capital a line
const listText = `[\n${capitals.map((capital) => JSON.stringify(capital)).join(',\n')}\n]`;
const serverText = `${listText}\n`;
const clientText =
  `// GENERATED by images/src/tools/capitals.mjs from Wikidata (CC0): don't edit by hand.\n` +
  `// Every place's capital to tick (docs/API.md "Capital cities"): its Wikidata item, place, the\n` +
  `// UK nation for the UK's, name, position and whether it's the place's main one. The server's\n` +
  `// copy is server/src/data/capitals.json.\n` +
  `export const CAPITALS = ${listText};\n`;

if (CHECK) {
  const same =
    existsSync(SERVER_OUT) && (await readFile(SERVER_OUT, 'utf8')) === serverText && existsSync(CLIENT_OUT) && (await readFile(CLIENT_OUT, 'utf8')) === clientText;
  console.log(same ? 'Capitals up to date.' : 'Capitals differ: run the tool again.');
  process.exit(same ? 0 : 1);
}
await writeFile(SERVER_OUT, serverText);
await writeFile(CLIENT_OUT, clientText);
console.log(`${capitals.length} capitals written (${capitals.filter((c) => c.main).length} main).`);
if (none.length) console.log(`No capital: ${none.join(', ')}`);
if (problems.length) console.log(`Left out:\n  ${problems.join('\n  ')}`);
